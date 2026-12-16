"""T03–T08 real PostgreSQL 18/Flyway tests, never skip a missing daemon.

All fixtures use unique labelled disposable volumes. T03 fixtures stop at V001;
T04–T08 exercise real V002–V006 on fresh and upgrade paths.
"""

import asyncio
import concurrent.futures
import contextlib
import hashlib
import json
import os
import secrets
import select
import shutil
import subprocess
import sys
import threading
import time
import uuid
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

import httpx
import pytest
import pytest_asyncio
from sqlalchemy import URL, text
from sqlalchemy.ext.asyncio import create_async_engine

from mimir_backend.archive_operations import IdempotencyConflict, OperationExpired
from mimir_backend.auth import (
    AccountAlreadyExists,
    AuthenticationRejected,
    AuthService,
    AuthStorageError,
    ClientType,
    PasswordService,
    ProvisioningService,
    Session,
    SessionTokens,
    SystemClock,
)
from mimir_backend.auth_http import create_app
from mimir_backend.auth_postgres import (
    AuthDatabase,
    PostgresAuthRepository,
    PostgresProvisioningRepository,
)
from mimir_backend.canonical_text import CanonicalTextTooLarge, InvalidCanonicalText
from mimir_backend.conversation_postgres import ArchiveDatabase, ArchiveSQL
from mimir_backend.conversations import (
    ArchiveNotFound,
    ArchiveStorageError,
    BranchCreate,
    ConversationCreate,
    ConversationPatch,
    ConversationService,
    ConversationVersionConflict,
    InvalidBranchPoint,
    ListingBoundary,
    ProjectCreate,
    ProjectPatch,
    ProjectService,
    UUID7IDs,
)
from mimir_backend.inference import (
    Cancelled,
    Capability,
    Completed,
    Failed,
    FailureCode,
    InferenceService,
    Interrupted,
    ModelConfiguration,
    ModelRegistry,
    ProviderConfiguration,
    TextDelta,
    Usage,
)
from mimir_backend.message_submit import (
    ConfiguredSubmissionModels,
    InvalidSubmissionModel,
)
from mimir_backend.provision import MaintenanceCommand
from mimir_backend.run_executor import (
    RunExecutor,
    RunLeaseLost,
    RunSettled,
    RunStorageError,
    RunTarget,
    RunUnavailable,
)
from mimir_backend.run_postgres import PostgresRunStore
from mimir_backend.run_snapshots import PostgresRunSnapshots
from mimir_backend.standalone_postgres import (
    PostgresStandaloneCleanup,
    PostgresStandaloneRuns,
)
from mimir_backend.standalone_runs import (
    InvalidStandaloneKey,
    MemoryIsolationError,
    MemoryUnavailable,
    StandaloneQuotaExceeded,
    StandaloneSubmission,
)
from mimir_backend.working_context import (
    ContextPolicy,
    CountMode,
    MemoryResult,
    TokenCount,
    WorkingContextAssembler,
)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "deployment"))
from migrate import ROLES, MigrationPolicy, MigrationRunner  # noqa: E402

RUNTIME = ("api", "worker", "auth", "maintenance")


class DatabaseStack:
    def __init__(self, directory: Path, through_version: int = 1) -> None:
        self.directory = directory
        directory.chmod(0o700)
        self.token = uuid.uuid4().hex
        self.project = f"mimir-t03-{self.token[:12]}"
        self.env = os.environ.copy()
        self.env["COMPOSE_PROJECT_NAME"] = self.project
        self.passwords = {}
        self.extra_passwords = []
        self.calls = []
        for role in ("postgres_bootstrap", *[f"mimir_{role}" for role in ROLES]):
            path = directory / f"{role}_password"
            path.write_text(secrets.token_urlsafe(48))
            path.chmod(0o600)
            variable = (
                "MIMIR_POSTGRES_PASSWORD_FILE"
                if role == "postgres_bootstrap"
                else f"MIMIR_{role.removeprefix('mimir_').upper()}_PASSWORD_FILE"
            )
            self.env[variable] = str(path)
            self.passwords[role] = path
        key = directory / "qdrant_api_key"
        key.write_text(secrets.token_urlsafe(48))
        key.chmod(0o600)
        self.env["MIMIR_QDRANT_API_KEY_FILE"] = str(key)
        model = json.loads(
            self.docker(
                "compose",
                *MigrationRunner().command[2:],
                "--profile",
                "backend",
                "--profile",
                "migrations",
                "config",
                "--format",
                "json",
            ).stdout
        )
        MigrationPolicy().validate(model)
        MigrationPolicy().validate_files(model)
        # Keep only PostgreSQL/migration jobs; never start the API or providers.
        model["services"] = {
            name: item
            for name, item in model["services"].items()
            if name in {"postgres", "role-bootstrap", "flyway", "role-credentials"}
        }
        model["networks"].pop("api")
        self.volume = model["volumes"]["postgres_data"]["name"]
        model["volumes"] = {"postgres_data": model["volumes"]["postgres_data"]}
        self.migrations = directory / "migrations"
        self.migrations.mkdir()
        for source in (ROOT / "backend/migrations").iterdir():
            if source.suffix == ".sql" and int(source.name[1:4]) > through_version:
                continue
            shutil.copy2(source, self.migrations / source.name)
        for service in model["services"].values():
            service.pop("profiles", None)
            service["labels"] = {"mimir.t03_test": self.token}
        for mount in model["services"]["flyway"]["volumes"]:
            if mount["target"] == "/flyway/sql":
                mount["source"] = str(self.migrations)
        self.file = directory / "test-stack.json"
        self.file.write_text(json.dumps(model))
        self.owns = False

    def docker(
        self, *args: str, input: str | None = None, check: bool = True
    ) -> subprocess.CompletedProcess:
        __tracebackhide__ = True  # stdin may contain disposable DB credentials.
        result = subprocess.run(
            ["docker", *args],
            env=self.env,
            cwd=ROOT,
            input=input,
            capture_output=True,
            text=True,
            timeout=300,
        )
        # Never include credential material from service output in test failures.
        if check and result.returncode:
            raise AssertionError(self.redact(result.stdout + result.stderr))
        return result

    def redact(self, output: str) -> str:
        for path in [*self.passwords.values(), *self.extra_passwords]:
            output = output.replace(path.read_text().strip(), "[REDACTED]")
        return output

    def compose(self, *args: str, **kwargs) -> subprocess.CompletedProcess:
        __tracebackhide__ = True  # kwargs can carry disposable credentials on stdin.
        return self.docker("compose", "-f", str(self.file), *args, **kwargs)

    def sql(
        self,
        statement: str,
        role: str = "postgres",
        check: bool = True,
        database: str = "mimir",
        password: str | None = None,
    ) -> subprocess.CompletedProcess:
        __tracebackhide__ = True  # Never expose credential-bearing locals in pytest.
        # stdin carries credentials, never host argv/environment or model fields.
        secret_role = "postgres_bootstrap" if role == "postgres" else role
        secret = (
            password
            if password is not None
            else self.passwords[secret_role].read_text().strip()
        )
        command = 'IFS= read -r PGPASSWORD; export PGPASSWORD; exec psql -XAtq -h 127.0.0.1 -U "$1" -d "$2" -v ON_ERROR_STOP=1'
        return self.compose(
            "exec",
            "-T",
            "postgres",
            "sh",
            "-c",
            command,
            "sh",
            role,
            database,
            input=secret + "\n" + statement,
            check=check,
        )

    def start(self) -> None:
        self.docker("info")
        assert not self.docker(
            "ps", "-aq", "--filter", f"label=com.docker.compose.project={self.project}"
        ).stdout.strip(), "test project collision"
        assert (
            self.docker("volume", "inspect", self.volume, check=False).returncode != 0
        ), "test volume collision"
        self.docker(
            "volume", "create", "--label", f"mimir.t03_test={self.token}", self.volume
        )
        details = json.loads(self.docker("volume", "inspect", self.volume).stdout)[0]
        assert details.get("Labels", {}).get("mimir.t03_test") == self.token, (
            "test volume ownership mismatch"
        )
        self.owns = True
        self.compose("up", "-d", "--wait", "postgres")

    def migrate(self) -> None:
        self.compose("run", "--rm", "--no-deps", "-T", "role-bootstrap")
        self.flyway("migrate")
        self.compose("run", "--rm", "--no-deps", "-T", "role-credentials")

    def flyway(self, operation: str, check: bool = True) -> subprocess.CompletedProcess:
        return self.compose(
            "run", "--rm", "--no-deps", "-T", "flyway", operation, check=check
        )

    def credential_variant(self, role: str, password: str, tag: str) -> Path:
        path = self.directory / f"{tag}-password"
        path.write_text(password)
        path.chmod(0o600)
        self.extra_passwords.append(path)
        model = json.loads(self.file.read_text())
        model["secrets"][f"{role}_password"]["file"] = str(path)
        service = "role-bootstrap" if role == "mimir_migrator" else "role-credentials"
        model["services"][service]["environment"] = {"PGAPPNAME": tag}
        file = self.directory / f"{tag}.json"
        file.write_text(json.dumps(model))
        return file

    def start_call(
        self, tag: str, *arguments: str, file: Path | None = None
    ) -> subprocess.Popen:
        name = f"{self.project}-{tag}"
        process = subprocess.Popen(
            [
                "docker",
                "compose",
                "-f",
                str(file or self.file),
                "run",
                "--rm",
                "--no-deps",
                "-T",
                "--name",
                name,
                *arguments,
            ],
            env=self.env,
            cwd=ROOT,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        self.calls.append((process, name))
        return process

    def start_helper(self, role: str, tag: str) -> subprocess.Popen:
        # Actual reviewed helper; no injected SQL or production synchronization hook.
        script = 'export PGAPPNAME="$1"; export PGPASSWORD="$(cat /run/secrets/postgres_bootstrap_password)"; exec psql -XAtq -h postgres -U postgres -d postgres -v ON_ERROR_STOP=1 -v role="$2" -f /mimir/database/provision-password.psql'
        return self.start_call(
            tag,
            "--entrypoint",
            "/bin/sh",
            "role-bootstrap",
            "-c",
            script,
            "sh",
            tag,
            role,
        )

    def credential_digest(self, role: str) -> str:
        # Compare fingerprints so a failing assertion cannot print a SCRAM verifier.
        verifier = self.sql(
            f"SELECT coalesce(rolpassword, '') FROM pg_authid WHERE rolname='{role}'",
            database="postgres",
        ).stdout.strip()
        return hashlib.sha256(verifier.encode()).hexdigest()

    def wait_for_credential_lock(self, tags: list[str], granted: bool) -> None:
        names = ",".join(f"'{tag}'" for tag in tags)
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            count = self.sql(
                "SELECT count(*) FROM pg_locks l JOIN pg_stat_activity a ON a.pid=l.pid "
                "WHERE l.locktype='advisory' AND l.classid=1877347689 AND l.objid=4 "
                f"AND l.objsubid=2 AND l.granted={'true' if granted else 'false'} "
                f"AND a.datname='postgres' AND a.application_name IN ({names})",
                database="postgres",
            ).stdout.strip()
            if count == str(len(tags)):
                return
            time.sleep(0.05)
        raise AssertionError(
            "provisioning callers did not reach the expected database lock state"
        )

    def cleanup(self) -> None:
        for process, name in self.calls:
            if process.poll() is None:
                inspected = self.docker("inspect", name, check=False)
                if (
                    inspected.returncode == 0
                    and json.loads(inspected.stdout)[0]
                    .get("Config", {})
                    .get("Labels", {})
                    .get("mimir.t03_test")
                    == self.token
                ):
                    self.docker("rm", "-f", name)
                try:
                    process.communicate(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.communicate(timeout=10)
        if self.owns:
            self.compose("down", "--remove-orphans", check=False)
            inspected = self.docker("volume", "inspect", self.volume, check=False)
            if (
                inspected.returncode == 0
                and json.loads(inspected.stdout)[0]
                .get("Labels", {})
                .get("mimir.t03_test")
                == self.token
            ):
                self.docker("volume", "rm", self.volume)


@pytest.fixture(scope="module")
def database(tmp_path_factory):
    stack = DatabaseStack(tmp_path_factory.mktemp("database"))
    try:
        stack.start()
        stack.migrate()
        yield stack
    finally:
        stack.cleanup()


@pytest.mark.parametrize("service", ("role-bootstrap", "flyway", "role-credentials"))
def test_optional_jobs_attach_only_to_compose_private_network(
    database: DatabaseStack, service: str
) -> None:
    # A test-only stdin barrier keeps each actual image/configuration available
    # for inspection. Normal entrypoints are exercised by the migration tests.
    tag = f"network-{service}"
    name = f"{database.project}-{tag}"
    process = database.start_call(
        tag, "--entrypoint", "/bin/sh", service, "-c", "cat >/dev/null"
    )
    try:
        deadline = time.monotonic() + 15
        while True:
            result = database.docker("inspect", name, check=False)
            if result.returncode == 0:
                info = json.loads(result.stdout)[0]
                if info["State"]["Running"]:
                    break
            assert time.monotonic() < deadline, "optional network probe did not start"
            time.sleep(0.05)
        model = json.loads(database.file.read_text())
        private = model["networks"]["private"]["name"]
        assert info["Config"]["Labels"]["mimir.t03_test"] == database.token
        assert info["HostConfig"]["NetworkMode"] == private
        assert not info["HostConfig"].get("ExtraHosts")
        assert set(info["NetworkSettings"]["Networks"]) == {private}
        assert not any(info["NetworkSettings"]["Ports"].values())
    finally:
        stdout, stderr = process.communicate(input="", timeout=15)
        assert process.returncode == 0, database.redact(stdout + stderr)


def test_fresh_repeat_validate_and_restart(database: DatabaseStack) -> None:
    assert database.sql("SHOW server_version_num").stdout.startswith("18")
    before = database.sql(
        "SELECT version, checksum, success FROM public.flyway_schema_history WHERE version IS NOT NULL"
    ).stdout
    assert before.startswith("001|") and before.strip().endswith("|t")
    database.migrate()
    database.flyway("validate")
    database.compose("down")
    database.compose("up", "-d", "--wait", "postgres")
    database.flyway("validate")
    assert (
        database.sql(
            "SELECT version, checksum, success FROM public.flyway_schema_history WHERE version IS NOT NULL"
        ).stdout
        == before
    )
    assert database.sql(
        "SELECT nspname || ':' || pg_get_userbyid(nspowner) FROM pg_namespace WHERE nspname IN ('archive','auth','runtime') ORDER BY nspname"
    ).stdout.splitlines() == [
        "archive:mimir_owner",
        "auth:mimir_owner",
        "runtime:mimir_owner",
    ]
    assert (
        database.sql(
            "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('archive','auth','runtime')"
        ).stdout.strip()
        == "0"
    )
    assert (
        database.sql(
            "SELECT count(*) FROM pg_namespace WHERE nspname='memory'"
        ).stdout.strip()
        == "0"
    )


def test_role_catalog_and_separate_logins(database: DatabaseStack) -> None:
    rows = database.sql(
        "SELECT rolname, rolcanlogin, rolsuper, rolcreatedb, rolcreaterole, rolinherit, rolreplication, rolbypassrls FROM pg_roles WHERE rolname LIKE 'mimir_%' ORDER BY rolname"
    ).stdout.splitlines()
    assert len(rows) == 6
    for row in rows:
        name, login, superuser, createdb, createrole, inherit, replication, bypass = (
            row.split("|")
        )
        assert login == ("f" if name == "mimir_owner" else "t")
        assert (superuser, createdb, inherit, replication, bypass) == ("f",) * 5
        assert createrole == ("t" if name == "mimir_migrator" else "f")
    assert (
        database.sql(
            "SELECT count(*) FROM pg_authid WHERE rolname LIKE 'mimir_%' AND rolpassword LIKE 'SCRAM-SHA-256$%'"
        ).stdout.strip()
        == "5"
    )
    for role in ROLES:
        assert (
            database.sql("SELECT current_user", f"mimir_{role}").stdout.strip()
            == f"mimir_{role}"
        )
    for role in RUNTIME:
        for other in ("postgres", "template1"):
            assert (
                database.sql(
                    "SELECT 1", f"mimir_{role}", check=False, database=other
                ).returncode
                != 0
            )
    # Runtime roles have no memberships, including no implicit owner/migration path.
    assert (
        database.sql(
            "SELECT count(*) FROM pg_auth_members m JOIN pg_roles r ON m.member=r.oid WHERE r.rolname IN ('mimir_api','mimir_worker','mimir_auth','mimir_maintenance')"
        ).stdout.strip()
        == "0"
    )


@pytest.mark.parametrize("role", RUNTIME)
def test_runtime_cannot_ddl_escalate_or_read_history(
    database: DatabaseStack, role: str
) -> None:
    for statement in (
        "CREATE TABLE public.forbidden(id int)",
        "CREATE TABLE archive.forbidden(id int)",
        "CREATE TABLE auth.forbidden(id int)",
        "CREATE TABLE runtime.forbidden(id int)",
        "CREATE TEMP TABLE forbidden(id int)",
        "CREATE SCHEMA forbidden",
        "CREATE ROLE forbidden",
        "SET ROLE mimir_owner",
        "SET ROLE mimir_migrator",
        "ALTER ROLE CURRENT_USER BYPASSRLS",
        "SELECT * FROM public.flyway_schema_history",
    ):
        result = database.sql(statement, f"mimir_{role}", check=False)
        assert result.returncode != 0, f"{role} unexpectedly executed {statement}"
        assert (
            "permission denied" in result.stderr or "must be superuser" in result.stderr
        )


def test_default_grants_and_forced_rls_under_real_logins(
    database: DatabaseStack,
) -> None:
    # Test-only table/function, dropped before returning; no domain schema invented.
    database.sql("""
        SET ROLE mimir_owner;
        CREATE TABLE archive.t03_rls_probe(user_id uuid NOT NULL, value int);
        CREATE FUNCTION archive.t03_private_probe() RETURNS int LANGUAGE sql AS 'SELECT 1';
        ALTER TABLE archive.t03_rls_probe ENABLE ROW LEVEL SECURITY;
        ALTER TABLE archive.t03_rls_probe FORCE ROW LEVEL SECURITY;
        CREATE POLICY tenant ON archive.t03_rls_probe
          USING (user_id = nullif(current_setting('app.current_user_id', true), '')::uuid)
          WITH CHECK (user_id = nullif(current_setting('app.current_user_id', true), '')::uuid);
        GRANT SELECT, INSERT ON archive.t03_rls_probe TO mimir_api, mimir_worker, mimir_auth, mimir_maintenance;
    """)
    try:
        for role in RUNTIME:
            login = f"mimir_{role}"
            assert (
                database.sql(
                    "SELECT has_function_privilege(current_user,'archive.t03_private_probe()','EXECUTE')",
                    login,
                ).stdout.strip()
                == "f"
            )
            assert (
                database.sql(
                    "SELECT count(*) FROM archive.t03_rls_probe", login
                ).stdout.strip()
                == "0"
            )
            assert (
                database.sql(
                    "INSERT INTO archive.t03_rls_probe VALUES ('00000000-0000-0000-0000-000000000001',1)",
                    login,
                    check=False,
                ).returncode
                != 0
            )
            assert (
                database.sql(
                    "SET row_security=off; SELECT * FROM archive.t03_rls_probe",
                    login,
                    check=False,
                ).returncode
                != 0
            )
            forged = database.sql(
                "BEGIN; SET LOCAL app.current_user_id='00000000-0000-0000-0000-000000000001'; INSERT INTO archive.t03_rls_probe VALUES ('00000000-0000-0000-0000-000000000002',1); COMMIT;",
                login,
                check=False,
            )
            assert forged.returncode != 0
            assert "row-level security" in forged.stderr
            # Reuse one session, change actor only transaction-locally, then clear.
            result = database.sql(
                """
                BEGIN;
                SET LOCAL app.current_user_id='00000000-0000-0000-0000-000000000001';
                INSERT INTO archive.t03_rls_probe VALUES ('00000000-0000-0000-0000-000000000001',1);
                SELECT count(*) FROM archive.t03_rls_probe WHERE user_id='00000000-0000-0000-0000-000000000001';
                COMMIT;
                SELECT count(*) FROM archive.t03_rls_probe;
                BEGIN;
                SET LOCAL app.current_user_id='00000000-0000-0000-0000-000000000002';
                SELECT count(*) FROM archive.t03_rls_probe;
                COMMIT;
            """,
                login,
            )
            assert result.stdout.splitlines()[-2:] == ["0", "0"]
            assert int(result.stdout.splitlines()[0]) >= 1
            assert (
                database.sql(
                    "ALTER TABLE archive.t03_rls_probe DISABLE ROW LEVEL SECURITY",
                    login,
                    check=False,
                ).returncode
                != 0
            )
            assert (
                database.sql(
                    "UPDATE archive.t03_rls_probe SET value=3", login, check=False
                ).returncode
                != 0
            )
        assert (
            database.sql(
                "SET ROLE mimir_owner; SELECT count(*) FROM archive.t03_rls_probe"
            ).stdout.strip()
            == "0"
        )
    finally:
        database.sql(
            "SET ROLE mimir_owner; DROP TABLE archive.t03_rls_probe; DROP FUNCTION archive.t03_private_probe()"
        )


def test_concurrent_migration_uses_flyway_lock(database: DatabaseStack) -> None:
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(database.flyway, "migrate") for _ in range(2)]
        for future in futures:
            assert future.result().returncode == 0
    assert (
        database.sql(
            "SELECT count(*) FROM public.flyway_schema_history WHERE version='001'"
        ).stdout.strip()
        == "1"
    )


def test_checksum_drift_fails_without_repair(database: DatabaseStack) -> None:
    migration = database.migrations / "V001__roles_and_schemas.sql"
    original = migration.read_bytes()
    try:
        migration.write_bytes(original + b"\nSELECT 12345;\n")
        result = database.flyway("validate", check=False)
        assert result.returncode != 0
        assert "checksum" in result.stderr.lower() + result.stdout.lower()
        assert database.flyway("migrate", check=False).returncode != 0
    finally:
        migration.write_bytes(original)
    database.flyway("validate")


def test_incremental_failure_transaction_and_recovery(tmp_path: Path) -> None:
    # A dedicated test-only V002 exercises upgrade; T04 owns the real V002.
    # Destroy the owned test stack afterwards rather than editing successful history.
    database = DatabaseStack(tmp_path)
    try:
        database.start()
        database.migrate()
        probe = database.migrations / "V002__test_only_transaction.sql"
        probe.write_text(
            "SET ROLE mimir_owner; CREATE TABLE runtime.t03_upgrade_probe(id int); SELECT 1/0;"
        )
        assert database.flyway("migrate", check=False).returncode != 0
        assert (
            database.sql(
                "SELECT to_regclass('runtime.t03_upgrade_probe') IS NULL"
            ).stdout.strip()
            == "t"
        )
        assert (
            database.sql(
                "SELECT count(*) FROM public.flyway_schema_history WHERE version='002'"
            ).stdout.strip()
            == "0"
        )
        # Only failed/unapplied SQL is corrected. PostgreSQL rolled back history/DDL.
        probe.write_text(
            "SET ROLE mimir_owner; CREATE TABLE runtime.t03_upgrade_probe(id int); RESET ROLE;"
        )
        database.flyway("migrate")
        database.flyway("validate")
        assert (
            database.sql(
                "SELECT pg_get_userbyid(relowner) FROM pg_class WHERE oid='runtime.t03_upgrade_probe'::regclass"
            ).stdout.strip()
            == "mimir_owner"
        )
        assert database.sql(
            "SELECT version FROM public.flyway_schema_history WHERE version IS NOT NULL ORDER BY installed_rank"
        ).stdout.splitlines() == ["001", "002"]
    finally:
        database.cleanup()


def test_reject_incompatible_role_and_unversioned_schema(tmp_path: Path) -> None:
    database = DatabaseStack(tmp_path)
    try:
        database.start()
        database.sql("CREATE ROLE mimir_migrator SUPERUSER LOGIN", database="postgres")
        result = database.compose(
            "run", "--rm", "--no-deps", "-T", "role-bootstrap", check=False
        )
        assert result.returncode != 0
        assert "incompatible" in result.stderr
        database.sql("DROP ROLE mimir_migrator", database="postgres")
        database.compose("run", "--rm", "--no-deps", "-T", "role-bootstrap")
        database.sql("CREATE TABLE public.t03_unversioned(id int)")
        result = database.flyway("migrate", check=False)
        assert result.returncode != 0
        assert "non-empty" in (result.stdout + result.stderr).lower()
        assert (
            database.sql(
                "SELECT count(*) FROM pg_roles WHERE rolname='mimir_owner'"
            ).stdout.strip()
            == "0"
        )
    finally:
        database.cleanup()


def test_bad_credentials_and_no_silent_rotation(database: DatabaseStack) -> None:
    path = database.passwords["mimir_api"]
    original = path.read_text()
    try:
        path.write_text(secrets.token_urlsafe(48))
        result = database.compose(
            "run", "--rm", "--no-deps", "-T", "role-credentials", check=False
        )
        assert result.returncode != 0
        assert "password authentication failed" in result.stderr
    finally:
        path.write_text(original)
    assert database.sql("SELECT 1", "mimir_api").stdout.strip() == "1"


def test_migrator_wrong_password_and_secret_redaction(database: DatabaseStack) -> None:
    path = database.passwords["mimir_migrator"]
    original = path.read_text()
    try:
        path.write_text(secrets.token_urlsafe(48))
        assert database.flyway("validate", check=False).returncode != 0
    finally:
        path.write_text(original)
    output = database.compose("logs", "--no-color").stdout
    for secret in database.passwords.values():
        assert secret.read_text().strip() not in output
    model = database.file.read_text()
    for secret in database.passwords.values():
        assert secret.read_text().strip() not in model


@contextlib.contextmanager
def credential_lock(database: DatabaseStack):
    """A real controller session makes contention observable rather than probabilistic."""
    tag = f"t03-controller-{uuid.uuid4().hex[:12]}"
    script = 'export PGAPPNAME="$1"; export PGPASSWORD="$(cat /run/secrets/postgres_bootstrap_password)"; exec psql -XAtq -h 127.0.0.1 -U postgres -d postgres -v ON_ERROR_STOP=1'
    controller = subprocess.Popen(
        [
            "docker",
            "compose",
            "-f",
            str(database.file),
            "exec",
            "-T",
            "postgres",
            "sh",
            "-c",
            script,
            "sh",
            tag,
        ],
        env=database.env,
        cwd=ROOT,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        controller.stdin.write(
            "BEGIN; SELECT pg_advisory_xact_lock(1877347689,4); SELECT 't03-lock-ready';\n"
        )
        controller.stdin.flush()
        output = b""
        deadline = time.monotonic() + 20
        while b"t03-lock-ready" not in output:
            remaining = deadline - time.monotonic()
            assert remaining > 0, "controller lock acquisition timed out"
            readable, _, _ = select.select([controller.stdout], [], [], remaining)
            assert readable, "controller lock acquisition timed out"
            chunk = os.read(controller.stdout.fileno(), 4096)
            assert chunk, "controller exited before acquiring lock"
            output += chunk
        yield
    finally:
        try:
            controller.communicate("COMMIT;\n\\q\n", timeout=10)
        except subprocess.TimeoutExpired, BrokenPipeError:
            database.sql(
                f"SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE application_name='{tag}'",
                database="postgres",
            )
            controller.kill()
            controller.communicate(timeout=10)
        assert controller.returncode == 0, "controller did not release its lock cleanly"


@pytest.fixture(params=("mimir_migrator", "mimir_api"))
def uninitialized_credentials(request, tmp_path: Path):
    database = DatabaseStack(tmp_path)
    try:
        database.start()
        if request.param != "mimir_migrator":
            database.compose("run", "--rm", "--no-deps", "-T", "role-bootstrap")
            database.flyway("migrate")
        yield database, request.param
    finally:
        database.cleanup()


@pytest.mark.parametrize("matching", (False, True), ids=("conflicting", "matching"))
def test_concurrent_credential_initialization(
    uninitialized_credentials, matching: bool
) -> None:
    database, role = uninitialized_credentials
    service = "role-bootstrap" if role == "mimir_migrator" else "role-credentials"
    passwords = [secrets.token_urlsafe(48), secrets.token_urlsafe(48)]
    if matching:
        passwords[1] = passwords[0]
    tags = ["initializer-a", "initializer-b"]
    files = [
        database.credential_variant(role, password, tag)
        for password, tag in zip(passwords, tags, strict=True)
    ]
    with credential_lock(database):
        callers = [
            database.start_call(tag, service, file=file)
            for tag, file in zip(tags, files, strict=True)
        ]
        database.wait_for_credential_lock(tags, granted=False)
        assert all(caller.poll() is None for caller in callers), (
            "initializer bypassed the lock"
        )
        assert (
            database.sql(
                f"SELECT rolpassword IS NULL FROM pg_authid WHERE rolname='{role}'",
                database="postgres",
            ).stdout.strip()
            == "t"
        )
    outputs = [caller.communicate(timeout=60) for caller in callers]
    for stdout, stderr in outputs:
        assert all(password not in stdout + stderr for password in passwords), (
            "plaintext credential leaked"
        )
    successes = [
        index for index, caller in enumerate(callers) if caller.returncode == 0
    ]
    assert len(successes) == (2 if matching else 1), database.redact(str(outputs))
    winner = successes[0]
    digest = database.credential_digest(role)
    assert (
        database.sql("SELECT 1", role, password=passwords[winner]).stdout.strip() == "1"
    )
    for index, password in enumerate(passwords):
        result = database.sql("SELECT 1", role, check=False, password=password)
        assert (result.returncode == 0) == (matching or index == winner)
    retry_index = 1 - winner
    retry = database.start_call("initializer-retry", service, file=files[retry_index])
    stdout, stderr = retry.communicate(timeout=60)
    assert all(password not in stdout + stderr for password in passwords), (
        "plaintext credential leaked"
    )
    assert (retry.returncode == 0) == matching
    assert database.credential_digest(role) == digest
    assert (
        database.sql("SELECT 1", role, password=passwords[winner]).stdout.strip() == "1"
    )
    for file in files:
        assert all(password not in file.read_text() for password in passwords)


def test_credential_lock_timeout_and_recovery(database: DatabaseStack) -> None:
    digest = database.credential_digest("mimir_api")
    password = database.passwords["mimir_api"].read_text().strip()
    with credential_lock(database):
        caller = database.start_helper("mimir_api", "timeout-probe")
        stdout, stderr = caller.communicate(
            password + "\n" + password + "\n", timeout=45
        )
        assert caller.returncode != 0
        assert "lock timeout" in stderr
        assert password not in stdout + stderr
        assert database.credential_digest("mimir_api") == digest
    database.compose("run", "--rm", "--no-deps", "-T", "role-credentials")
    assert database.credential_digest("mimir_api") == digest


def test_missing_credential_role_aborts_and_releases_lock(
    database: DatabaseStack,
) -> None:
    password = secrets.token_urlsafe(48)
    caller = database.start_helper("mimir_t03_absent", "missing-role-probe")
    stdout, stderr = caller.communicate(password + "\n" + password + "\n", timeout=20)
    assert caller.returncode != 0
    assert "no rows returned" in stderr
    assert password not in stdout + stderr
    database.compose("run", "--rm", "--no-deps", "-T", "role-credentials")


def test_interrupted_credential_transaction_rolls_back(database: DatabaseStack) -> None:
    # A disposable role, not a domain migration or normal application privilege.
    role = "mimir_t03_interrupted"
    database.sql(f"CREATE ROLE {role} LOGIN; GRANT CONNECT ON DATABASE mimir TO {role}")
    password = secrets.token_urlsafe(48)
    caller = database.start_helper(role, "interrupted-probe")
    try:
        # Withhold prompt input: the real helper has acquired its lock and checked NULL.
        database.wait_for_credential_lock(["interrupted-probe"], granted=True)
        database.sql(
            "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE application_name='interrupted-probe'",
            database="postgres",
        )
        stdout, stderr = caller.communicate(
            password + "\n" + password + "\n", timeout=20
        )
        assert caller.returncode != 0
        assert password not in stdout + stderr
        assert (
            database.sql(
                f"SELECT rolpassword IS NULL FROM pg_authid WHERE rolname='{role}'",
                database="postgres",
            ).stdout.strip()
            == "t"
        )
        retry = database.start_helper(role, "interrupted-retry")
        stdout, stderr = retry.communicate(
            password + "\n" + password + "\n", timeout=20
        )
        assert password not in stdout + stderr
        assert retry.returncode == 0, database.redact(stderr)
        assert database.sql("SELECT 1", role, password=password).stdout.strip() == "1"
    finally:
        database.sql(f"REVOKE CONNECT ON DATABASE mimir FROM {role}; DROP ROLE {role}")


# T04 storage tests. No password verification, bearer issuance or HTTP service.
V002 = "V002__users_identities_and_sessions.sql"
PHC = "$argon2id$v=19$m=65536,t=3,p=4$c3ludGhldGljLXN0b3JhZ2Utc2FsdA$c3ludGhldGljLXN0b3JhZ2UtdmVyaWZpZXItMzJieXQ"


class AuthRows:
    """Synthetic storage fixtures; administrative setup is never runtime auth."""

    def __init__(self, database: DatabaseStack) -> None:
        self.database = database
        self.user = str(uuid.uuid7())
        self.identity = str(uuid.uuid7())
        self.username = f"T04_{uuid.uuid4().hex}"
        self.hash = hashlib.sha256(uuid.uuid7().bytes).hexdigest()

    def owned(self, sql: str, check: bool = True) -> subprocess.CompletedProcess:
        return self.database.sql(
            f"BEGIN; SET LOCAL ROLE mimir_owner; "
            f"SET LOCAL app.current_user_id='{self.user}'; {sql}; COMMIT;",
            check=check,
        )

    def seed(self) -> None:
        self.owned(f"""
            INSERT INTO archive.users(user_id,status) VALUES ('{self.user}','active');
            INSERT INTO auth.identities(identity_id,user_id,username,password_hash)
                VALUES ('{self.identity}','{self.user}','{self.username}','{PHC}');
            INSERT INTO auth.sessions(token_hash,user_id,identity_id,client_type,
                expires_at,absolute_expires_at)
                VALUES (decode('{self.hash}','hex'),'{self.user}','{self.identity}',
                    'cli',CURRENT_TIMESTAMP + interval '30 days',
                    CURRENT_TIMESTAMP + interval '90 days')
        """)

    def update_session(self, assignments: str, check: bool = True):
        return self.owned(
            f"UPDATE auth.sessions SET {assignments} "
            f"WHERE token_hash=decode('{self.hash}','hex')",
            check=check,
        )


@pytest.fixture(scope="module")
def auth_database(tmp_path_factory):
    stack = DatabaseStack(tmp_path_factory.mktemp("auth-database"), through_version=2)
    try:
        stack.start()
        stack.migrate()
        yield stack
    finally:
        stack.cleanup()


@pytest.fixture
def auth_rows(auth_database):
    rows = AuthRows(auth_database)
    rows.seed()
    return rows


def test_t04_fresh_repeat_validate_catalog_and_restart(auth_database):
    database = auth_database
    assert database.sql("SHOW server_version_num").stdout.startswith("18")
    history = database.sql(
        "SELECT version,checksum,success FROM public.flyway_schema_history "
        "WHERE version IS NOT NULL ORDER BY installed_rank"
    ).stdout
    assert [line.split("|")[0] for line in history.splitlines()] == ["001", "002"]
    assert all(line.endswith("|t") for line in history.splitlines())
    database.migrate()
    database.flyway("validate")
    database.compose("down")
    database.compose("up", "-d", "--wait", "postgres")
    database.flyway("validate")
    assert (
        database.sql(
            "SELECT version,checksum,success FROM public.flyway_schema_history "
            "WHERE version IS NOT NULL ORDER BY installed_rank"
        ).stdout
        == history
    )
    assert database.sql(
        "SELECT n.nspname,c.relname,pg_get_userbyid(c.relowner),"
        "c.relrowsecurity,c.relforcerowsecurity FROM pg_class c "
        "JOIN pg_namespace n ON n.oid=c.relnamespace "
        "WHERE n.nspname IN ('archive','auth','runtime') AND c.relkind='r' "
        "ORDER BY n.nspname,c.relname"
    ).stdout.splitlines() == [
        "archive|users|mimir_owner|t|t",
        "auth|identities|mimir_owner|t|t",
        "auth|sessions|mimir_owner|t|t",
    ]
    assert (
        database.sql(
            "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
            "WHERE n.nspname IN ('archive','auth') AND "
            "(pg_get_userbyid(p.proowner)<>'mimir_owner' OR "
            "EXISTS (SELECT FROM aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) a "
            "WHERE a.grantee=0 AND a.privilege_type='EXECUTE'))"
        ).stdout.strip()
        == "0"
    )
    assert database.sql(
        "SELECT p.proname,p.prosecdef,array_to_string(p.proconfig,';') "
        "FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
        "WHERE n.nspname='auth' AND p.proname LIKE 'lookup_%' ORDER BY p.proname"
    ).stdout.splitlines() == [
        "lookup_identity|t|search_path=pg_catalog, pg_temp;row_security=on",
        "lookup_session|t|search_path=pg_catalog, pg_temp;row_security=on",
    ]
    assert (
        database.sql(
            "SELECT count(*) FROM pg_roles WHERE rolname LIKE 'mimir_%' AND rolbypassrls"
        ).stdout.strip()
        == "0"
    )


def test_t04_upgrade_rollback_recovery_and_drift(tmp_path):
    database = DatabaseStack(tmp_path)
    try:
        database.start()
        database.migrate()
        v001_history = database.sql(
            "SELECT checksum FROM public.flyway_schema_history WHERE version='001'"
        ).stdout
        candidate = database.migrations / V002
        original = (ROOT / "backend/migrations" / V002).read_bytes()
        candidate.write_bytes(original + b"\nSELECT 1/0;\n")
        assert database.flyway("migrate", check=False).returncode != 0
        assert (
            database.sql(
                "SELECT to_regclass('archive.users') IS NULL AND "
                "to_regclass('auth.identities') IS NULL AND "
                "to_regclass('auth.sessions') IS NULL AND "
                "to_regprocedure('auth.lookup_identity(text)') IS NULL AND "
                "to_regprocedure('auth.lookup_session(bytea)') IS NULL"
            ).stdout.strip()
            == "t"
        )
        assert (
            database.sql(
                "SELECT count(*) FROM public.flyway_schema_history WHERE version='002'"
            ).stdout.strip()
            == "0"
        )
        # Correct only the failed/unapplied candidate, then upgrade with real V002.
        candidate.write_bytes(original)
        database.flyway("migrate")
        database.flyway("validate")
        rows = AuthRows(database)
        rows.seed()
        database.migrate()
        assert (
            database.sql(
                f"SELECT count(*) FROM archive.users WHERE user_id='{rows.user}'"
            ).stdout.strip()
            == "1"
        )
        assert (
            database.sql(
                "SELECT checksum FROM public.flyway_schema_history WHERE version='001'"
            ).stdout
            == v001_history
        )
        try:
            candidate.write_bytes(original + b"\nSELECT 12345;\n")
            failed = database.flyway("validate", check=False)
            assert failed.returncode != 0
            assert "checksum" in (failed.stdout + failed.stderr).lower()
            assert database.flyway("migrate", check=False).returncode != 0
        finally:
            candidate.write_bytes(original)
        database.flyway("validate")
    finally:
        database.cleanup()


def test_t04_exact_login_and_lookup_boundaries(auth_rows):
    rows = auth_rows
    database = rows.database
    lower = rows.username.lower()
    other_identity = str(uuid.uuid7())
    rows.owned(
        "INSERT INTO auth.identities(identity_id,user_id,username,password_hash) "
        f"VALUES ('{other_identity}','{rows.user}','{lower}','{PHC}')"
    )
    for name, identity in ((rows.username, rows.identity), (lower, other_identity)):
        result = database.sql(
            f"SELECT user_id,identity_id,account_status "
            f"FROM auth.lookup_identity('{name}')",
            "mimir_auth",
        )
        assert result.stdout.strip() == f"{rows.user}|{identity}|active"
    assert (
        database.sql(
            f"SELECT password_hash='{PHC}' FROM auth.lookup_identity('{rows.username}')",
            "mimir_auth",
        ).stdout.strip()
        == "t"
    )
    duplicate = rows.owned(
        "INSERT INTO auth.identities(identity_id,user_id,username,password_hash) "
        f"VALUES ('{uuid.uuid7()}','{rows.user}','{rows.username}','{PHC}')",
        check=False,
    )
    assert duplicate.returncode != 0 and "unique constraint" in duplicate.stderr
    for value in ("'no-such-login'", "NULL", "''' OR true --'"):
        assert (
            database.sql(
                f"SELECT count(*) FROM auth.lookup_identity({value})", "mimir_auth"
            ).stdout.strip()
            == "0"
        )
    for value in ("NULL", "decode('00','hex')", "decode(repeat('00',32),'hex')"):
        assert (
            database.sql(
                f"SELECT count(*) FROM auth.lookup_session({value})", "mimir_auth"
            ).stdout.strip()
            == "0"
        )
    assert (
        database.sql(
            f"SELECT user_id,identity_id,client_type,account_status "
            f"FROM auth.lookup_session(decode('{rows.hash}','hex'))",
            "mimir_auth",
        ).stdout.strip()
        == f"{rows.user}|{rows.identity}|cli|active"
    )


@pytest.mark.parametrize("role", RUNTIME)
def test_t04_real_runtime_privileges(auth_rows, role):
    database = auth_rows.database
    login = f"mimir_{role}"
    for table in ("auth.identities", "auth.sessions"):
        for context in ("", f"SET app.current_user_id='{auth_rows.user}'; "):
            denied = database.sql(
                context + f"SELECT * FROM {table}", login, check=False
            )
            assert denied.returncode != 0 and "permission denied" in denied.stderr
    for call in (
        f"auth.lookup_identity('{auth_rows.username}')",
        f"auth.lookup_session(decode('{auth_rows.hash}','hex'))",
    ):
        result = database.sql(f"SELECT count(*) FROM {call}", login, check=False)
        assert (result.returncode == 0) == (role == "auth")
    for statement in (
        "SET ROLE mimir_owner",
        "SET ROLE mimir_migrator",
        "ALTER TABLE archive.users DISABLE ROW LEVEL SECURITY",
        "CREATE TABLE archive.t04_forbidden(id int)",
        "CREATE TEMP TABLE t04_forbidden(id int)",
        "SELECT * FROM public.flyway_schema_history",
        "UPDATE archive.users SET status='disabled'",
        "DELETE FROM archive.users",
    ):
        assert database.sql(statement, login, check=False).returncode != 0


def test_t04_lookup_cannot_set_actor_or_be_redirected(auth_rows):
    rows = auth_rows
    other = str(uuid.uuid7())
    result = rows.database.sql(
        f"BEGIN; SET LOCAL app.current_user_id='{other}'; "
        "SET LOCAL search_path=public,pg_temp; SET LOCAL row_security=off; "
        f"SELECT user_id FROM auth.lookup_identity('{rows.username}'); "
        f"SELECT user_id FROM auth.lookup_session(decode('{rows.hash}','hex')); "
        "SELECT current_setting('app.current_user_id'); COMMIT; "
        "SELECT nullif(current_setting('app.current_user_id',true),'') IS NULL; "
        "BEGIN; "
        f"SELECT user_id FROM auth.lookup_identity('{rows.username}'); "
        "SELECT nullif(current_setting('app.current_user_id',true),'') IS NULL; ROLLBACK",
        "mimir_auth",
    )
    assert result.stdout.splitlines() == [
        rows.user,
        rows.user,
        other,
        "t",
        rows.user,
        "t",
    ]


@pytest.mark.parametrize("role", ("api", "worker"))
@pytest.mark.parametrize("end", ("COMMIT", "ROLLBACK"))
def test_t04_actual_tenant_rls_and_connection_reuse(auth_rows, role, end):
    rows = auth_rows
    other = AuthRows(rows.database)
    other.seed()
    result = rows.database.sql(
        "SELECT count(*) FROM archive.users; BEGIN; "
        f"SET LOCAL app.current_user_id='{rows.user}'; "
        "SELECT user_id FROM archive.users; "
        f"SELECT count(*) FROM archive.users WHERE user_id='{other.user}'; "
        f"{end}; SELECT count(*) FROM archive.users; BEGIN; "
        f"SET LOCAL app.current_user_id='{other.user}'; "
        "SELECT user_id FROM archive.users; COMMIT; "
        "SELECT count(*) FROM archive.users;",
        f"mimir_{role}",
    )
    assert result.stdout.splitlines() == ["0", rows.user, "0", "0", other.user, "0"]
    off = rows.database.sql(
        "SET row_security=off; SELECT * FROM archive.users",
        f"mimir_{role}",
        check=False,
    )
    assert off.returncode != 0 and "row-level security" in off.stderr
    malformed = rows.database.sql(
        "SET app.current_user_id='invalid-uuid'; SELECT * FROM archive.users",
        f"mimir_{role}",
        check=False,
    )
    assert malformed.returncode != 0
    if role == "api":
        result = rows.database.sql(
            f"BEGIN; SET LOCAL app.current_user_id='{rows.user}'; "
            "UPDATE archive.users SET display_name='synthetic' RETURNING user_id; "
            f"UPDATE archive.users SET display_name='forged' WHERE user_id='{other.user}' "
            "RETURNING user_id; COMMIT",
            "mimir_api",
        )
        assert result.stdout.strip() == rows.user


def test_t04_cross_owner_foreign_keys_and_stable_identity(auth_rows):
    rows = auth_rows
    other = AuthRows(rows.database)
    other.seed()
    for identity in (other.identity, str(uuid.uuid7())):
        result = rows.owned(
            "INSERT INTO auth.sessions(token_hash,user_id,identity_id,client_type,"
            "expires_at,absolute_expires_at) VALUES "
            f"(decode('{hashlib.sha256(identity.encode()).hexdigest()}','hex'),"
            f"'{rows.user}','{identity}','cli',now()+interval '30 days',"
            "now()+interval '90 days')",
            check=False,
        )
        assert result.returncode != 0 and "foreign key constraint" in result.stderr
    invalid_user = rows.database.sql(
        "INSERT INTO auth.identities(identity_id,user_id,username,password_hash) "
        f"VALUES ('{uuid.uuid7()}','{uuid.uuid7()}','absent_{uuid.uuid4().hex}','{PHC}')",
        check=False,
    )
    assert (
        invalid_user.returncode != 0 and "foreign key constraint" in invalid_user.stderr
    )
    forged = rows.owned(
        f"INSERT INTO archive.users(user_id,status) VALUES ('{uuid.uuid7()}','active')",
        check=False,
    )
    assert forged.returncode != 0 and "row-level security" in forged.stderr
    for table, predicate, assignments in (
        ("archive.users", f"user_id='{rows.user}'", f"user_id='{uuid.uuid7()}'"),
        (
            "archive.users",
            f"user_id='{rows.user}'",
            "created_at=created_at-interval '1 day'",
        ),
        (
            "auth.identities",
            f"identity_id='{rows.identity}'",
            f"user_id='{other.user}'",
        ),
        (
            "auth.identities",
            f"identity_id='{rows.identity}'",
            f"identity_id='{uuid.uuid7()}'",
        ),
    ):
        rejected = rows.database.sql(
            f"UPDATE {table} SET {assignments} WHERE {predicate}", check=False
        )
        assert rejected.returncode != 0 and "immutable" in rejected.stderr
    assert (
        rows.owned(
            f"DELETE FROM archive.users WHERE user_id='{rows.user}'", check=False
        ).returncode
        != 0
    )


@pytest.mark.parametrize(
    "assignments",
    [
        "absolute_expires_at=absolute_expires_at+interval '1 day'",
        "created_at=created_at-interval '1 day'",
        "token_hash=decode(repeat('ff',32),'hex')",
        "user_id=uuidv7()",
        "identity_id=uuidv7()",
        "client_type='web'",
        "expires_at=absolute_expires_at+interval '1 second'",
        "expires_at=expires_at-interval '1 second'",
        "last_used_at=last_used_at-interval '1 second'",
        "last_used_at=expires_at",
        "revoked_at=created_at-interval '1 second'",
        "expires_at='infinity'",
    ],
)
def test_t04_reject_session_boundary_updates(auth_rows, assignments):
    assert auth_rows.update_session(assignments, check=False).returncode != 0


@pytest.mark.parametrize("state", ("revoked", "idle_expired", "absolute_expired"))
def test_t04_terminal_session_never_reactivates(auth_rows, state):
    rows = auth_rows
    if state == "revoked":
        rows.update_session("revoked_at=clock_timestamp()")
        assert rows.update_session("revoked_at=NULL", check=False).returncode != 0
        assert (
            rows.update_session(
                "revoked_at=revoked_at+interval '1 second'", check=False
            ).returncode
            != 0
        )
    else:
        # Insert historical expired state directly, rather than wait on the clock
        # or alter an already issued session's immutable absolute expiration.
        rows.hash = hashlib.sha256(uuid.uuid7().bytes).hexdigest()
        absolute = "1 day" if state == "idle_expired" else "-1 day"
        rows.owned(
            "INSERT INTO auth.sessions(token_hash,user_id,identity_id,client_type,"
            "created_at,last_used_at,expires_at,absolute_expires_at) VALUES "
            f"(decode('{rows.hash}','hex'),'{rows.user}','{rows.identity}','cli',"
            "now()-interval '40 days',now()-interval '35 days',"
            f"now()-interval '2 days',now()+interval '{absolute}')"
        )
    rejected = rows.update_session(
        "expires_at=least(clock_timestamp()+interval '30 days',absolute_expires_at),"
        "last_used_at=clock_timestamp()",
        check=False,
    )
    assert rejected.returncode != 0 and "cannot be renewed" in rejected.stderr
    # Lookups expose state for T08's decision; they never authenticate it.
    assert (
        rows.database.sql(
            f"SELECT count(*) FROM auth.lookup_session(decode('{rows.hash}','hex'))",
            "mimir_auth",
        ).stdout.strip()
        == "1"
    )


def test_t04_session_ceiling_and_account_status(auth_rows):
    rows = auth_rows
    rows.update_session("expires_at=absolute_expires_at,last_used_at=clock_timestamp()")
    assert (
        rows.database.sql(
            f"SELECT expires_at=absolute_expires_at FROM auth.lookup_session("
            f"decode('{rows.hash}','hex'))",
            "mimir_auth",
        ).stdout.strip()
        == "t"
    )
    rows.owned(
        f"UPDATE archive.users SET status='disabled' WHERE user_id='{rows.user}'"
    )
    for lookup in (
        f"auth.lookup_identity('{rows.username}')",
        f"auth.lookup_session(decode('{rows.hash}','hex'))",
    ):
        assert (
            rows.database.sql(
                f"SELECT account_status FROM {lookup}", "mimir_auth"
            ).stdout.strip()
            == "disabled"
        )


@pytest.mark.parametrize("bad_hash", ("plaintext", "$argon2i$v=19$m=1,t=1,p=1$a$b", ""))
def test_t04_password_storage_rejects_non_argon2id(auth_rows, bad_hash):
    rows = auth_rows
    result = rows.owned(
        f"UPDATE auth.identities SET password_hash='{bad_hash}' "
        f"WHERE identity_id='{rows.identity}'",
        check=False,
    )
    assert result.returncode != 0 and "check constraint" in result.stderr


@pytest.mark.parametrize("size", (0, 31, 33))
def test_t04_session_hash_storage_is_sha256_sized(auth_rows, size):
    rows = auth_rows
    result = rows.owned(
        "INSERT INTO auth.sessions(token_hash,user_id,identity_id,client_type,"
        "expires_at,absolute_expires_at) VALUES "
        f"(decode(repeat('00',{size}),'hex'),'{rows.user}','{rows.identity}','cli',"
        "now()+interval '30 days',now()+interval '90 days')",
        check=False,
    )
    assert result.returncode != 0 and "check constraint" in result.stderr


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("expires_at", "CURRENT_TIMESTAMP"),
        ("absolute_expires_at", "CURRENT_TIMESTAMP"),
        ("absolute_expires_at", "'infinity'"),
        ("absolute_expires_at", "NULL"),
        ("created_at", "CURRENT_TIMESTAMP + interval '1 day'"),
        ("last_used_at", "CURRENT_TIMESTAMP + interval '31 days'"),
        ("client_type", "'unknown'"),
    ],
)
def test_t04_invalid_issued_session_rejected(auth_rows, column, value):
    rows = auth_rows
    fields = {
        "token_hash": f"decode('{hashlib.sha256(uuid.uuid7().bytes).hexdigest()}','hex')",
        "user_id": f"'{rows.user}'",
        "identity_id": f"'{rows.identity}'",
        "client_type": "'cli'",
        "created_at": "CURRENT_TIMESTAMP",
        "last_used_at": "CURRENT_TIMESTAMP",
        "expires_at": "CURRENT_TIMESTAMP + interval '30 days'",
        "absolute_expires_at": "CURRENT_TIMESTAMP + interval '90 days'",
    }
    fields[column] = value
    result = rows.owned(
        f"INSERT INTO auth.sessions({','.join(fields)}) "
        f"VALUES ({','.join(fields.values())})",
        check=False,
    )
    assert result.returncode != 0 and "constraint" in result.stderr


def test_t04_revocation_wins_over_concurrent_renewal(auth_rows):
    rows = auth_rows
    barrier = threading.Barrier(2)

    def update(assignments):
        barrier.wait(timeout=15)
        return rows.update_session(assignments, check=False)

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        revoked = pool.submit(update, "revoked_at=clock_timestamp()")
        renewed = pool.submit(
            update,
            "expires_at=created_at+interval '60 days',last_used_at=clock_timestamp()",
        )
        assert revoked.result().returncode == 0
        result = renewed.result()
        assert result.returncode == 0 or "cannot be renewed" in result.stderr
    assert (
        rows.database.sql(
            f"SELECT revoked_at IS NOT NULL FROM auth.lookup_session("
            f"decode('{rows.hash}','hex'))",
            "mimir_auth",
        ).stdout.strip()
        == "t"
    )
    assert (
        rows.update_session("last_used_at=clock_timestamp()", check=False).returncode
        != 0
    )


def test_t04_concurrent_login_uniqueness_and_session_updates(auth_rows):
    rows = auth_rows
    barrier = threading.Barrier(2)
    username = "race_" + uuid.uuid4().hex

    def insert():
        barrier.wait(timeout=15)
        return rows.owned(
            "INSERT INTO auth.identities(identity_id,user_id,username,password_hash) "
            f"VALUES ('{uuid.uuid7()}','{rows.user}','{username}','{PHC}')",
            check=False,
        )

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results = [
            future.result() for future in [pool.submit(insert) for _ in range(2)]
        ]
    assert sorted(result.returncode == 0 for result in results) == [False, True]
    assert all(
        "unique constraint" in result.stderr for result in results if result.returncode
    )
    assert (
        rows.database.sql(
            f"SELECT count(*) FROM auth.lookup_identity('{username}')", "mimir_auth"
        ).stdout.strip()
        == "1"
    )

    def renew(days):
        barrier.wait(timeout=15)
        return rows.update_session(
            f"expires_at=greatest(expires_at,created_at+interval '{days} days'),"
            "last_used_at=greatest(last_used_at,clock_timestamp())"
        )

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(renew, days) for days in (45, 60)]
        assert all(future.result().returncode == 0 for future in futures)
    assert (
        rows.database.sql(
            "SELECT count(*),bool_and(expires_at=created_at+interval '60 days' "
            "AND absolute_expires_at=created_at+interval '90 days') FROM auth.sessions "
            f"WHERE token_hash=decode('{rows.hash}','hex')"
        ).stdout.strip()
        == "1|t"
    )


# T05 archive-local SQL guarantees. No runtime, branch, submission or HTTP code.
V003 = "V003__projects_conversations_and_messages.sql"
ARCHIVE_TABLES = ("projects", "conversations", "messages", "message_revisions")


class ArchiveRows:
    """Synthetic owners/content; actors here model already-authenticated code."""

    def __init__(self, database):
        self.database = database
        self.user = str(uuid.uuid7())
        self.project = str(uuid.uuid7())
        self.conversation = str(uuid.uuid7())
        self.message = str(uuid.uuid7())
        self.revision = str(uuid.uuid7())

    def actor(self, sql, role="api", check=True):
        return self.database.sql(
            f"BEGIN; SET LOCAL app.current_user_id='{self.user}'; {sql}; COMMIT;",
            f"mimir_{role}",
            check=check,
        )

    def owner(self, sql, check=True):
        return self.database.sql(
            f"BEGIN; SET LOCAL ROLE mimir_owner; "
            f"SET LOCAL app.current_user_id='{self.user}'; {sql}; COMMIT;",
            check=check,
        )

    def message_sql(
        self,
        ordinal=2,
        message=None,
        revision=None,
        pointer_first=False,
        role="user",
        text="'synthetic content'",
        revision_number=1,
        status_sql="DEFAULT",
    ):
        message = message or str(uuid.uuid7())
        revision = revision or str(uuid.uuid7())
        pointer = f"'{revision}'" if pointer_first else "NULL"
        return f"""
            INSERT INTO archive.messages(message_id,user_id,conversation_id,ordinal,
                role,status,current_revision_id) VALUES ('{message}','{self.user}',
                    '{self.conversation}',{ordinal},'{role}',{status_sql},{pointer});
            INSERT INTO archive.message_revisions(revision_id,user_id,message_id,
                revision_number,content_text) VALUES ('{revision}','{self.user}',
                    '{message}',{revision_number},{text});
            UPDATE archive.messages SET current_revision_id='{revision}'
                WHERE message_id='{message}'
        """

    def seed(self):
        self.owner(
            f"INSERT INTO archive.users(user_id,status) VALUES ('{self.user}','active')"
        )
        self.actor(f"""
            INSERT INTO archive.projects(project_id,user_id,name,instructions)
                VALUES ('{self.project}','{self.user}','synthetic project','synthetic instructions');
            INSERT INTO archive.conversations(conversation_id,user_id,project_id,title)
                VALUES ('{self.conversation}','{self.user}','{self.project}','synthetic conversation');
            {self.message_sql(1, self.message, self.revision)}
        """)

    def incomplete_sql(self, message=None):
        return f"""
            INSERT INTO archive.messages(message_id,user_id,conversation_id,ordinal,role)
                VALUES ('{message or uuid.uuid7()}','{self.user}','{self.conversation}',2,'user')
        """


@pytest.fixture(scope="module")
def archive_database(tmp_path_factory):
    stack = DatabaseStack(
        tmp_path_factory.mktemp("archive-database"), through_version=3
    )
    try:
        stack.start()
        stack.migrate()
        yield stack
    finally:
        stack.cleanup()


@pytest.fixture
def archive_rows(archive_database):
    rows = ArchiveRows(archive_database)
    rows.seed()
    return rows


def test_t05_fresh_repeat_validate_restart_and_catalog(archive_rows):
    rows = archive_rows
    database = rows.database
    assert database.sql("SHOW server_version_num").stdout.startswith("18")
    query = "SELECT version,checksum,success FROM public.flyway_schema_history ORDER BY installed_rank"
    history = database.sql(query).stdout
    assert [line.split("|")[0] for line in history.splitlines()] == [
        "001",
        "002",
        "003",
    ]
    database.migrate()
    database.flyway("validate")
    database.compose("restart", "postgres")
    database.compose("up", "-d", "--wait", "postgres")
    database.flyway("validate")
    assert database.sql(query).stdout == history
    assert (
        rows.actor(
            f"SELECT current_revision_id FROM archive.messages WHERE message_id='{rows.message}'"
        ).stdout.strip()
        == rows.revision
    )
    assert database.sql("""
        SELECT c.relname,pg_get_userbyid(c.relowner),c.relrowsecurity,c.relforcerowsecurity
        FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
        WHERE n.nspname='archive' AND c.relname IN
            ('projects','conversations','messages','message_revisions') ORDER BY c.relname
    """).stdout.splitlines() == [
        f"{table}|mimir_owner|t|t" for table in sorted(ARCHIVE_TABLES)
    ]
    assert (
        database.sql("""
        SELECT conname,condeferrable,condeferred FROM pg_constraint
        WHERE conname='message_current_revision_fk'
    """).stdout.strip()
        == "message_current_revision_fk|t|t"
    )
    assert (
        database.sql("""
        SELECT tgdeferrable,tginitdeferred FROM pg_trigger
        WHERE tgname='message_revision_required'
    """).stdout.strip()
        == "t|t"
    )
    assert (
        database.sql("""
        SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
        WHERE n.nspname='archive' AND (pg_get_userbyid(p.proowner)<>'mimir_owner' OR
            EXISTS (SELECT FROM aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) a
            WHERE a.grantee=0 AND a.privilege_type='EXECUTE'))
    """).stdout.strip()
        == "0"
    )


def test_t05_upgrade_failure_rollback_recovery_and_drift(tmp_path):
    database = DatabaseStack(tmp_path, through_version=2)
    try:
        database.start()
        database.migrate()
        rows = AuthRows(database)
        rows.seed()
        history = database.sql(
            "SELECT version,checksum FROM public.flyway_schema_history ORDER BY installed_rank"
        ).stdout
        candidate = database.migrations / V003
        original = (ROOT / "backend/migrations" / V003).read_bytes()
        candidate.write_bytes(original + b"\nSELECT 1/0;\n")
        assert database.flyway("migrate", check=False).returncode != 0
        assert (
            database.sql(
                "SELECT count(*) FROM public.flyway_schema_history WHERE version='003'"
            ).stdout.strip()
            == "0"
        )
        for table in ARCHIVE_TABLES:
            assert (
                database.sql(
                    f"SELECT to_regclass('archive.{table}') IS NULL"
                ).stdout.strip()
                == "t"
            )
        assert (
            database.sql(
                "SELECT to_regprocedure('archive.require_message_revision()') IS NULL"
            ).stdout.strip()
            == "t"
        )
        assert (
            database.sql(
                "SELECT version,checksum FROM public.flyway_schema_history ORDER BY installed_rank"
            ).stdout
            == history
        )
        candidate.write_bytes(original)
        database.flyway("migrate")
        database.flyway("validate")
        assert (
            database.sql(
                f"SELECT count(*) FROM archive.users WHERE user_id='{rows.user}'"
            ).stdout.strip()
            == "1"
        )
        assert (
            database.sql(
                "SELECT version,checksum FROM public.flyway_schema_history WHERE version<>'003' ORDER BY installed_rank"
            ).stdout
            == history
        )
        archive = ArchiveRows(database)
        archive.seed()
        try:
            candidate.write_bytes(original + b"\nSELECT 12345;\n")
            failed = database.flyway("validate", check=False)
            assert (
                failed.returncode != 0
                and "checksum" in (failed.stdout + failed.stderr).lower()
            )
            assert database.flyway("migrate", check=False).returncode != 0
        finally:
            candidate.write_bytes(original)
        database.flyway("validate")
    finally:
        database.cleanup()


@pytest.mark.parametrize("role", ("api", "worker"))
@pytest.mark.parametrize("pointer_first", (False, True))
def test_t05_atomic_creation_and_consecutive_user_messages(
    archive_rows, role, pointer_first
):
    rows = archive_rows
    rows.actor(rows.message_sql(pointer_first=pointer_first), role)
    assert rows.actor(
        f"""
        SELECT m.ordinal,m.role,m.status,r.revision_number,r.content_text,
            r.content_hash=sha256(convert_to(r.content_text,'UTF8'))
        FROM archive.messages m JOIN archive.message_revisions r
            ON (r.user_id,r.message_id,r.revision_id)=(m.user_id,m.message_id,m.current_revision_id)
        WHERE m.conversation_id='{rows.conversation}' ORDER BY m.ordinal
    """,
        role,
    ).stdout.splitlines() == [
        f"{ordinal}|user|completed|1|synthetic content|t" for ordinal in (1, 2)
    ]


@pytest.mark.parametrize(
    "context",
    (
        "",
        "SET LOCAL app.current_user_id='';",
        f"SET LOCAL app.current_user_id='{uuid.uuid7()}';",
    ),
)
def test_t05_commit_guard_survives_actor_context_changes(archive_rows, context):
    rows = archive_rows
    message = str(uuid.uuid7())
    failed = rows.actor(rows.incomplete_sql(message) + ";" + context, check=False)
    assert failed.returncode != 0 and "selected revision at commit" in failed.stderr
    assert (
        rows.actor(
            f"SELECT count(*) FROM archive.messages WHERE message_id='{message}'"
        ).stdout.strip()
        == "0"
    )
    rows.actor(rows.message_sql(message=message))


@pytest.mark.parametrize(
    "status", ("pending", "failed", "cancelled", "interrupted", "NULL")
)
def test_t05_unsupported_message_states_rejected(archive_rows, status):
    rows = archive_rows
    message = str(uuid.uuid7())
    revision = str(uuid.uuid7())
    value = status if status == "NULL" else f"'{status}'"
    # The pair is otherwise valid: removing the status CHECK must let the four
    # non-null invalid states commit, making this regression test fail.
    failed = rows.actor(
        rows.message_sql(message=message, revision=revision, status_sql=value),
        check=False,
    )
    assert failed.returncode != 0
    if status == "NULL":
        expected = 'null value in column "status" of relation "messages" violates not-null constraint'
    else:
        expected = 'violates check constraint "messages_status_check"'
    assert expected in failed.stderr
    assert (
        rows.actor(
            f"SELECT count(*) FROM archive.messages WHERE message_id='{message}'"
        ).stdout.strip()
        == "0"
    )
    assert (
        rows.actor(
            f"SELECT count(*) FROM archive.message_revisions WHERE revision_id='{revision}'"
        ).stdout.strip()
        == "0"
    )
    # Reusing the exact identities/ordinal with completed status is a positive
    # control and confirms the rejected transaction left no conflicting rows.
    rows.actor(
        rows.message_sql(message=message, revision=revision, status_sql="'completed'")
    )


@pytest.mark.parametrize("foreign_owner", (False, True))
def test_t05_selected_revision_must_match_message_and_owner(
    archive_rows, foreign_owner
):
    rows = archive_rows
    target = ArchiveRows(rows.database) if foreign_owner else rows
    if foreign_owner:
        target.seed()
    failed = rows.actor(
        rows.incomplete_sql()
        .replace("ordinal,role)", "ordinal,role,current_revision_id)")
        .replace("2,'user')", f"2,'user','{target.revision}')"),
        check=False,
    )
    assert failed.returncode != 0 and "message_current_revision_fk" in failed.stderr


@pytest.mark.parametrize(
    "assignment",
    (
        "current_revision_id=NULL",
        "current_revision_id='{replacement}'",
        "message_id='{replacement}'",
        "user_id='{replacement}'",
        "conversation_id='{replacement}'",
        "role='assistant'",
        "ordinal=2",
        "created_at=created_at+interval '1 second'",
    ),
)
def test_t05_committed_message_fields_are_immutable_even_for_owner(
    archive_rows, assignment
):
    rows = archive_rows
    assignment = assignment.format(replacement=uuid.uuid7())
    failed = rows.owner(
        f"UPDATE archive.messages SET {assignment} WHERE message_id='{rows.message}'",
        check=False,
    )
    assert failed.returncode != 0 and "immutable" in failed.stderr


def test_t05_pointer_cannot_switch_to_another_valid_revision(archive_rows):
    rows = archive_rows
    revision = str(uuid.uuid7())
    sql = f"""
        INSERT INTO archive.message_revisions(revision_id,user_id,message_id,revision_number,content_text)
            VALUES ('{revision}','{rows.user}','{rows.message}',2,'synthetic alternative');
        UPDATE archive.messages SET current_revision_id='{revision}' WHERE message_id='{rows.message}'
    """
    failed = rows.actor(sql, check=False)
    assert failed.returncode != 0 and "immutable" in failed.stderr
    assert (
        rows.actor(
            f"SELECT count(*) FROM archive.message_revisions WHERE message_id='{rows.message}'"
        ).stdout.strip()
        == "1"
    )


@pytest.mark.parametrize(
    "assignment",
    (
        "content_text='changed'",
        "content_format='text/v1'",
        "revision_number=2",
        "message_id='{replacement}'",
        "user_id='{replacement}'",
        "revision_id='{replacement}'",
        "created_at=created_at+interval '1 second'",
    ),
)
def test_t05_revision_updates_rejected_even_for_owner(archive_rows, assignment):
    rows = archive_rows
    assignment = assignment.format(replacement=uuid.uuid7())
    failed = rows.owner(
        f"UPDATE archive.message_revisions SET {assignment} WHERE revision_id='{rows.revision}'",
        check=False,
    )
    assert failed.returncode != 0 and "immutable" in failed.stderr


@pytest.mark.parametrize("role", ("api", "worker"))
@pytest.mark.parametrize("end", ("COMMIT", "ROLLBACK"))
def test_t05_actual_rls_and_reused_connection(archive_rows, role, end):
    rows = archive_rows
    other = ArchiveRows(rows.database)
    other.seed()
    for table in ARCHIVE_TABLES:
        result = rows.database.sql(
            f"""
            SELECT count(*) FROM archive.{table}; BEGIN;
            SET LOCAL app.current_user_id='{rows.user}';
            SELECT count(*) FROM archive.{table};
            SELECT count(*) FROM archive.{table} WHERE user_id='{other.user}';
            {end}; SELECT count(*) FROM archive.{table}; BEGIN;
            SET LOCAL app.current_user_id='{other.user}';
            SELECT count(*) FROM archive.{table}; COMMIT;
            SELECT count(*) FROM archive.{table}
        """,
            f"mimir_{role}",
        )
        assert result.stdout.splitlines() == ["0", "1", "0", "0", "1", "0"]
        for context, error in (
            ("SET row_security=off", "row-level security"),
            ("SET app.current_user_id='invalid'", "uuid"),
        ):
            failed = rows.database.sql(
                f"{context}; SELECT * FROM archive.{table}",
                f"mimir_{role}",
                check=False,
            )
            assert failed.returncode != 0 and error in failed.stderr
        failed = rows.actor(
            f"UPDATE archive.messages SET current_revision_id=NULL WHERE user_id='{other.user}' RETURNING message_id",
            role,
        )
        assert failed.stdout.strip() == ""
    forged = rows.actor(
        rows.message_sql().replace(f"'{rows.user}'", f"'{other.user}'"),
        role,
        check=False,
    )
    assert forged.returncode != 0
    # Normal logins cannot invoke the owner commit-guard routine directly.
    assert (
        rows.database.sql(
            "SELECT has_function_privilege(current_user,'archive.require_message_revision()','EXECUTE')",
            f"mimir_{role}",
        ).stdout.strip()
        == "f"
    )


def test_t05_cross_owner_relationships_rejected(archive_rows):
    rows = archive_rows
    other = ArchiveRows(rows.database)
    other.seed()
    for statement in (
        f"INSERT INTO archive.conversations(conversation_id,user_id,project_id,title) VALUES ('{uuid.uuid7()}','{rows.user}','{other.project}','synthetic')",
        rows.message_sql().replace(f"'{rows.conversation}'", f"'{other.conversation}'"),
        f"INSERT INTO archive.message_revisions(revision_id,user_id,message_id,revision_number,content_text) VALUES ('{uuid.uuid7()}','{rows.user}','{other.message}',1,'synthetic')",
    ):
        failed = rows.actor(statement, check=False)
        assert failed.returncode != 0 and (
            "foreign key" in failed.stderr or "owned" in failed.stderr
        )


@pytest.mark.parametrize("role", RUNTIME)
def test_t05_least_privilege_and_no_unrestricted_purge(archive_rows, role):
    rows = archive_rows
    for table in ARCHIVE_TABLES:
        for statement in (
            f"DELETE FROM archive.{table}",
            f"TRUNCATE archive.{table} CASCADE",
            f"ALTER TABLE archive.{table} DISABLE ROW LEVEL SECURITY",
        ):
            assert rows.actor(statement, role, check=False).returncode != 0
        if role in ("auth", "maintenance"):
            assert (
                rows.actor(
                    f"SELECT * FROM archive.{table}", role, check=False
                ).returncode
                != 0
            )
    for statement in (
        "UPDATE archive.message_revisions SET content_text='changed'",
        "UPDATE archive.messages SET role='assistant'",
        "SET ROLE mimir_owner",
        "SET ROLE mimir_migrator",
    ):
        assert rows.actor(statement, role, check=False).returncode != 0


@pytest.mark.parametrize("role", ("user", "assistant"))
def test_t05_utf8_content_limit_and_hash(archive_rows, role):
    rows = archive_rows
    rows.actor(rows.message_sql(role=role, text="repeat('é',524288)"))
    assert (
        rows.actor(
            f"SELECT octet_length(content_text),content_hash=sha256(convert_to(content_text,'UTF8')) FROM archive.message_revisions r JOIN archive.messages m USING(user_id,message_id) WHERE m.conversation_id='{rows.conversation}' AND m.ordinal=2"
        ).stdout.strip()
        == "1048576|t"
    )
    failed = rows.actor(
        rows.message_sql(ordinal=3, role=role, text="repeat('é',524288)||'x'"),
        check=False,
    )
    assert failed.returncode != 0 and "check constraint" in failed.stderr
    assert (
        rows.actor(
            f"SELECT count(*) FROM archive.messages WHERE conversation_id='{rows.conversation}'"
        ).stdout.strip()
        == "2"
    )


def test_t05_dense_ordinals_revisions_and_savepoint_rollback(archive_rows):
    rows = archive_rows
    for sql in (
        rows.message_sql(ordinal=0),
        rows.message_sql(ordinal=3),
        rows.message_sql(revision_number=2),
    ):
        failed = rows.actor(sql, check=False)
        assert failed.returncode != 0 and "dense" in failed.stderr
    rows.actor(
        f"SAVEPOINT candidate; {rows.incomplete_sql()}; ROLLBACK TO candidate; {rows.message_sql()}"
    )
    failed = rows.actor(
        f"""
        INSERT INTO archive.message_revisions(revision_id,user_id,message_id,revision_number,content_text)
            VALUES ('{uuid.uuid7()}','{rows.user}','{rows.message}',3,'synthetic')
    """,
        check=False,
    )
    assert failed.returncode != 0 and "dense" in failed.stderr


def test_t05_project_reassignment_archive_and_version_cas(archive_rows):
    rows = archive_rows
    failed = rows.actor(
        f"UPDATE archive.conversations SET project_id=NULL WHERE conversation_id='{rows.conversation}'",
        check=False,
    )
    assert failed.returncode != 0 and "increasing version" in failed.stderr
    rows.actor(
        f"UPDATE archive.conversations SET project_id=NULL,status='archived',conversation_version=2 WHERE conversation_id='{rows.conversation}'"
    )
    assert (
        rows.actor(
            f"SELECT current_revision_id FROM archive.messages WHERE message_id='{rows.message}'"
        ).stdout.strip()
        == rows.revision
    )
    failed = rows.actor(
        f"UPDATE archive.conversations SET conversation_version=1 WHERE conversation_id='{rows.conversation}'",
        check=False,
    )
    assert failed.returncode != 0
    barrier = threading.Barrier(2)

    def change(title):
        barrier.wait(timeout=15)
        return rows.actor(
            f"UPDATE archive.conversations SET title='{title}',conversation_version=3 WHERE conversation_id='{rows.conversation}' AND conversation_version=2 RETURNING conversation_version"
        )

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures = [
            pool.submit(change, title) for title in ("synthetic A", "synthetic B")
        ]
        assert sorted(future.result().stdout.strip() for future in futures) == ["", "3"]


def test_t05_competing_appends_and_revision_numbers(archive_rows):
    rows = archive_rows
    barrier = threading.Barrier(2)

    def insert(sql):
        barrier.wait(timeout=15)
        return rows.actor(sql, check=False)

    for statements in (
        [rows.message_sql() for _ in range(2)],
        [
            f"INSERT INTO archive.message_revisions(revision_id,user_id,message_id,revision_number,content_text) VALUES ('{uuid.uuid7()}','{rows.user}','{rows.message}',2,'synthetic')"
            for _ in range(2)
        ],
    ):
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(insert, sql) for sql in statements]
            results = [future.result() for future in futures]
        assert sorted(result.returncode == 0 for result in results) == [False, True]
        assert all("dense" in result.stderr for result in results if result.returncode)
    assert (
        rows.actor(
            f"SELECT string_agg(ordinal::text,',' ORDER BY ordinal) FROM archive.messages WHERE conversation_id='{rows.conversation}'"
        ).stdout.strip()
        == "1,2"
    )


def test_t05_deferred_pair_validation_and_full_transaction_rollback(archive_rows):
    rows = archive_rows
    # Neither a missing row behind a non-null pointer nor forcing deferred
    # constraints early can leave an incomplete canonical message committed.
    for sql in (
        rows.incomplete_sql()
        .replace("ordinal,role)", "ordinal,role,current_revision_id)")
        .replace("2,'user')", f"2,'user','{uuid.uuid7()}')"),
        rows.incomplete_sql() + "; SET CONSTRAINTS ALL IMMEDIATE",
        rows.message_sql() + "; SELECT 1/0",
    ):
        assert rows.actor(sql, check=False).returncode != 0
        assert (
            rows.actor(
                f"SELECT count(*) FROM archive.messages WHERE conversation_id='{rows.conversation}'"
            ).stdout.strip()
            == "1"
        )
        assert (
            rows.actor("SELECT count(*) FROM archive.message_revisions").stdout.strip()
            == "1"
        )
    rows.actor(rows.message_sql())


@pytest.mark.parametrize(
    "table,key",
    (
        ("projects", "project_id"),
        ("conversations", "conversation_id"),
    ),
)
def test_t05_metadata_identity_ownership_and_status_guards(archive_rows, table, key):
    rows = archive_rows
    identity = rows.project if table == "projects" else rows.conversation
    for assignment in (
        f"{key}='{uuid.uuid7()}'",
        f"user_id='{uuid.uuid7()}'",
        "created_at=created_at-interval '1 day'",
        "status='invalid'",
    ):
        assert (
            rows.owner(
                f"UPDATE archive.{table} SET {assignment} WHERE {key}='{identity}'",
                check=False,
            ).returncode
            != 0
        )
    if table == "conversations":
        assert (
            rows.owner(
                f"UPDATE archive.conversations SET updated_at=updated_at-interval '1 second' WHERE conversation_id='{identity}'",
                check=False,
            ).returncode
            != 0
        )
    else:
        rows.actor(
            f"UPDATE archive.projects SET status='archived' WHERE project_id='{identity}'"
        )
        assert rows.actor("SELECT count(*) FROM archive.messages").stdout.strip() == "1"


def test_t05_governed_deletion_has_no_immutability_update_bypass(archive_rows):
    rows = archive_rows
    # Schema-owner deletion is a storage capability for future reviewed purge
    # routines, not a runtime grant or an implemented T35/T36 lifecycle service.
    failed = rows.owner(
        f"DELETE FROM archive.message_revisions WHERE revision_id='{rows.revision}'",
        check=False,
    )
    assert failed.returncode != 0 and "foreign key" in failed.stderr
    rows.owner(f"""
        DELETE FROM archive.message_revisions WHERE message_id='{rows.message}';
        DELETE FROM archive.messages WHERE message_id='{rows.message}'
    """)
    assert rows.actor("SELECT count(*) FROM archive.messages").stdout.strip() == "0"
    assert (
        rows.actor("SELECT count(*) FROM archive.message_revisions").stdout.strip()
        == "0"
    )


V004 = "V004__immutable_branch_snapshots.sql"


class BranchRows(ArchiveRows):
    def seed_prefix(self, count):
        self.actor(
            ";".join(self.message_sql(ordinal) for ordinal in range(2, count + 1))
        )
        return self.actor(f"""
            SELECT revision_id FROM archive.conversation_visible_revisions
            WHERE conversation_id='{self.conversation}' AND ordinal={count}
        """).stdout.strip()

    def validation_calls_sql(self):
        return """
            SELECT coalesce(sum(calls),0) FROM pg_stat_xact_user_functions
            WHERE funcid='archive.require_exact_branch_snapshot()'::regprocedure
        """

    def branch_sql(self, child, parent=None, point=None, mode="after_revision"):
        parent = parent or self.conversation
        point = point or self.revision
        return f"""
            INSERT INTO archive.conversations(conversation_id,user_id,project_id,title,
                parent_conversation_id,branch_point_revision_id,branch_mode)
            SELECT '{child}','{self.user}',project_id,'synthetic branch',
                '{parent}','{point}','{mode}' FROM archive.conversations
                WHERE conversation_id='{parent}'
        """

    def snapshot_sql(self, child, parent=None):
        return f"""
            INSERT INTO archive.conversation_branch_revisions
                (user_id,conversation_id,ordinal,message_id,revision_id)
            SELECT p.user_id,'{child}',p.ordinal,p.message_id,p.revision_id
            FROM archive.conversation_visible_revisions p
            JOIN archive.conversations c ON c.user_id=p.user_id
                AND c.conversation_id='{child}'
            WHERE p.conversation_id='{parent or self.conversation}'
                AND p.ordinal<=c.inherited_revision_count
        """

    def create_branch(self, child=None, parent=None, point=None, mode="after_revision"):
        child = child or str(uuid.uuid7())
        self.actor(
            self.branch_sql(child, parent, point, mode)
            + ";"
            + self.snapshot_sql(child, parent)
        )
        return child

    def visible(self, conversation):
        return self.actor(f"""
            SELECT ordinal,message_id,revision_id FROM archive.conversation_visible_revisions
            WHERE conversation_id='{conversation}' ORDER BY ordinal
        """).stdout.splitlines()


@pytest.fixture(scope="module")
def branch_database(tmp_path_factory):
    stack = DatabaseStack(tmp_path_factory.mktemp("branch-database"), through_version=4)
    try:
        stack.start()
        stack.migrate()
        yield stack
    finally:
        stack.cleanup()


@pytest.fixture
def branch_rows(branch_database):
    rows = BranchRows(branch_database)
    rows.seed()
    return rows


@pytest.fixture
def tracked_branch_rows(branch_rows):
    # Test-only superuser configuration; transactions still use the actual API
    # login and its unchanged grants. Transaction-local counters need no polling.
    branch_rows.database.sql("ALTER ROLE mimir_api SET track_functions='pl'")
    try:
        yield branch_rows
    finally:
        branch_rows.database.sql("ALTER ROLE mimir_api RESET track_functions")


@pytest.mark.parametrize("count", (1000, 2000, 5000))
@pytest.mark.parametrize("nested", (False, True), ids=("root", "nested"))
def test_t06_large_prefix_validated_once(tracked_branch_rows, count, nested):
    rows = tracked_branch_rows
    point = rows.seed_prefix(count)
    expected = rows.visible(rows.conversation)
    parent = rows.conversation
    if nested:
        parent = rows.create_branch(point=point)
    child = str(uuid.uuid7())
    started = time.monotonic()
    result = rows.actor(
        rows.branch_sql(child, parent=parent, point=point)
        + ";"
        + rows.snapshot_sql(child, parent=parent)
        + ";"
        + rows.validation_calls_sql()
        + "; SET CONSTRAINTS ALL IMMEDIATE;"
        + rows.validation_calls_sql()
        + "; SET CONSTRAINTS ALL IMMEDIATE;"
        + rows.validation_calls_sql()
    )
    elapsed = time.monotonic() - started  # Includes successful COMMIT, excludes seed.
    print(f"T06 prefix={count} nested={nested} commit_seconds={elapsed:.3f}")
    assert result.stdout.splitlines() == ["0", "1", "1"]
    assert rows.visible(child) == expected


def test_t06_split_inserts_and_multiple_branches_validate_once_each(
    tracked_branch_rows,
):
    rows = tracked_branch_rows
    point = rows.seed_prefix(3)
    children = [str(uuid.uuid7()), str(uuid.uuid7())]
    statements = []
    for child in children:
        statements.append(rows.branch_sql(child, point=point))
        for ordinal in range(1, 4):
            statements.append(rows.snapshot_sql(child) + f" AND p.ordinal={ordinal}")
    statements.extend(
        (
            rows.validation_calls_sql(),
            "SET CONSTRAINTS ALL IMMEDIATE",
            rows.validation_calls_sql(),
        )
    )
    assert rows.actor(";".join(statements)).stdout.splitlines() == ["0", "2"]
    for child in children:
        assert rows.visible(child) == rows.visible(rows.conversation)


@pytest.mark.parametrize("complete", (False, True))
def test_t06_explicit_constraint_check_preserves_completeness(branch_rows, complete):
    rows = branch_rows
    child = str(uuid.uuid7())
    sql = rows.branch_sql(child)
    if complete:
        sql += ";" + rows.snapshot_sql(child)
    result = rows.actor(sql + "; SET CONSTRAINTS ALL IMMEDIATE", check=False)
    if complete:
        assert result.returncode == 0
        assert rows.visible(child) == rows.visible(rows.conversation)
    else:
        assert result.returncode != 0 and "dense exact parent prefix" in result.stderr
        assert (
            rows.actor(
                f"SELECT count(*) FROM archive.conversations WHERE conversation_id='{child}'"
            ).stdout.strip()
            == "0"
        )


@pytest.mark.parametrize("empty", (False, True))
@pytest.mark.parametrize("committed", (False, True))
def test_t06_snapshot_cannot_extend_after_successful_validation(
    branch_rows, empty, committed
):
    rows = branch_rows
    child = str(uuid.uuid7())
    create = (
        rows.branch_sql(child, mode="replace_message" if empty else "after_revision")
        + ";"
        + rows.snapshot_sql(child)
    )
    point = rows.seed_prefix(2)
    insert = f"""
        INSERT INTO archive.conversation_branch_revisions
            (user_id,conversation_id,ordinal,message_id,revision_id)
        SELECT user_id,'{child}',{1 if empty else 2},message_id,revision_id
        FROM archive.conversation_visible_revisions
        WHERE conversation_id='{rows.conversation}' AND revision_id='{point}'
    """
    if committed:
        rows.actor(create)
        result = rows.actor(insert, check=False)
    else:
        result = rows.actor(
            create + "; SET CONSTRAINTS ALL IMMEDIATE;" + insert, check=False
        )
    assert result.returncode != 0 and "dense exact parent prefix" in result.stderr
    if committed:
        assert rows.visible(child) == (
            [] if empty else [f"1|{rows.message}|{rows.revision}"]
        )
    else:
        assert (
            rows.actor(
                f"SELECT count(*) FROM archive.conversations WHERE conversation_id='{child}'"
            ).stdout.strip()
            == "0"
        )


def test_t06_fresh_repeat_validate_restart_and_catalog(branch_rows):
    rows = branch_rows
    child = rows.create_branch()
    database = rows.database
    history_sql = "SELECT version,checksum,success FROM public.flyway_schema_history ORDER BY installed_rank"
    history = database.sql(history_sql).stdout
    assert [line.split("|")[0] for line in history.splitlines()] == [
        "001",
        "002",
        "003",
        "004",
    ]
    assert database.sql("SHOW server_version_num").stdout.startswith("18")
    database.migrate()
    database.flyway("validate")
    database.compose("restart", "postgres")
    database.compose("up", "-d", "--wait", "postgres")
    database.flyway("validate")
    assert database.sql(history_sql).stdout == history
    assert rows.visible(child) == [f"1|{rows.message}|{rows.revision}"]
    assert (
        database.sql("""
        SELECT pg_get_userbyid(relowner),relrowsecurity,relforcerowsecurity
        FROM pg_class WHERE oid='archive.conversation_branch_revisions'::regclass
    """).stdout.strip()
        == "mimir_owner|t|t"
    )
    assert database.sql("""
        SELECT tgname,tgdeferrable,tginitdeferred FROM pg_trigger
        WHERE tgname IN ('branch_snapshot_required','branch_revision_insert_guard',
            'branch_snapshot_exact') ORDER BY tgname
    """).stdout.splitlines() == [
        "branch_revision_insert_guard|f|f",
        "branch_snapshot_required|t|t",
    ]
    assert (
        database.sql("""
        SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
        WHERE n.nspname='archive' AND (pg_get_userbyid(p.proowner)<>'mimir_owner' OR
            EXISTS (SELECT FROM aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) a
                WHERE a.grantee=0 AND a.privilege_type='EXECUTE'))
    """).stdout.strip()
        == "0"
    )


def test_t06_upgrade_rollback_recovery_and_drift(tmp_path):
    database = DatabaseStack(tmp_path, through_version=3)
    try:
        database.start()
        database.migrate()
        rows = BranchRows(database)
        rows.seed()
        history_sql = "SELECT version,checksum FROM public.flyway_schema_history ORDER BY installed_rank"
        history = database.sql(history_sql).stdout
        candidate = database.migrations / V004
        original = (ROOT / "backend/migrations" / V004).read_bytes()
        candidate.write_bytes(original + b"\nSELECT 1/0;\n")
        assert database.flyway("migrate", check=False).returncode != 0
        assert database.sql(history_sql).stdout == history
        assert (
            database.sql("""
            SELECT to_regclass('archive.conversation_branch_revisions') IS NULL,
                to_regclass('archive.conversation_visible_revisions') IS NULL,
                to_regprocedure('archive.prepare_branch_link()') IS NULL
        """).stdout.strip()
            == "t|t|t"
        )
        assert (
            database.sql("""
            SELECT count(*) FROM information_schema.columns WHERE table_schema='archive'
                AND table_name='conversations' AND column_name='parent_conversation_id'
        """).stdout.strip()
            == "0"
        )
        candidate.write_bytes(original)
        database.flyway("migrate")
        database.flyway("validate")
        assert database.sql(history_sql + " LIMIT 3").stdout == history
        assert rows.visible(rows.conversation) == [f"1|{rows.message}|{rows.revision}"]
        rows.create_branch()
        try:
            candidate.write_bytes(original + b"\nSELECT 12345;\n")
            failed = database.flyway("validate", check=False)
            assert (
                failed.returncode != 0
                and "checksum" in (failed.stdout + failed.stderr).lower()
            )
            assert database.flyway("migrate", check=False).returncode != 0
        finally:
            candidate.write_bytes(original)
        database.flyway("validate")
    finally:
        database.cleanup()


@pytest.mark.parametrize("mode", ("after_revision", "replace_message"))
def test_t06_nested_flattened_prefix_and_local_ordinals(branch_rows, mode):
    rows = branch_rows
    second_message, second_revision = str(uuid.uuid7()), str(uuid.uuid7())
    rows.actor(rows.message_sql(2, second_message, second_revision))
    parent_history = rows.visible(rows.conversation)
    child = rows.create_branch(point=second_revision, mode=mode)
    length = 2 if mode == "after_revision" else 1
    assert rows.visible(child) == parent_history[:length]
    # Append new local content at local ordinal one, after inherited history.
    root = rows.conversation
    rows.conversation = child
    local_message, local_revision = str(uuid.uuid7()), str(uuid.uuid7())
    rows.actor(rows.message_sql(1, local_message, local_revision))
    grandchild = rows.create_branch(point=local_revision)
    assert rows.visible(grandchild) == parent_history[:length] + [
        f"{length + 1}|{local_message}|{local_revision}"
    ]
    # Branch from an inherited point in a nested parent, excluding later history.
    nested = rows.create_branch(parent=grandchild, point=rows.revision)
    assert rows.visible(nested) == parent_history[:1]
    assert (
        rows.actor(
            f"SELECT count(*) FROM archive.messages WHERE conversation_id='{grandchild}'"
        ).stdout.strip()
        == "0"
    )
    rows.conversation = root
    rows.actor(rows.message_sql(3))
    extra_revision = str(uuid.uuid7())
    rows.actor(f"""
        INSERT INTO archive.message_revisions(revision_id,user_id,message_id,revision_number,content_text)
        VALUES ('{extra_revision}','{rows.user}','{rows.message}',2,'synthetic later revision')
    """)
    for sql in (
        f"UPDATE archive.message_revisions SET content_text='changed' WHERE revision_id='{rows.revision}'",
        f"UPDATE archive.messages SET current_revision_id='{extra_revision}' WHERE message_id='{rows.message}'",
    ):
        assert rows.owner(sql, check=False).returncode != 0
    assert rows.visible(nested) == parent_history[:1]
    assert rows.visible(grandchild) == parent_history[:length] + [
        f"{length + 1}|{local_message}|{local_revision}"
    ]
    # Parent and child project association become independent after creation.
    rows.actor(
        f"UPDATE archive.conversations SET project_id=NULL,conversation_version=2 WHERE conversation_id='{root}'"
    )
    assert (
        rows.actor(
            f"SELECT project_id FROM archive.conversations WHERE conversation_id='{child}'"
        ).stdout.strip()
        == rows.project
    )


def test_t06_replace_first_revision_has_empty_prefix(branch_rows):
    rows = branch_rows
    child = rows.create_branch(mode="replace_message")
    assert rows.visible(child) == []
    assert (
        rows.actor(
            f"SELECT inherited_revision_count FROM archive.conversations WHERE conversation_id='{child}'"
        ).stdout.strip()
        == "0"
    )


@pytest.mark.parametrize(
    "context",
    (
        "RESET app.current_user_id",
        "SET LOCAL app.current_user_id='00000000-0000-0000-0000-000000000001'",
    ),
)
def test_t06_complete_snapshot_survives_actor_change_and_savepoint_recovery(
    branch_rows, context
):
    rows = branch_rows
    child = str(uuid.uuid7())
    rows.actor(rows.branch_sql(child) + ";" + rows.snapshot_sql(child) + ";" + context)
    assert rows.visible(child) == [f"1|{rows.message}|{rows.revision}"]
    # A rolled-back attempted branch leaves no rows and does not consume ordinals.
    aborted = str(uuid.uuid7())
    rows.actor(
        "SAVEPOINT branch_attempt;"
        + rows.branch_sql(aborted)
        + ";"
        + rows.snapshot_sql(aborted)
        + "; ROLLBACK TO SAVEPOINT branch_attempt"
    )
    assert rows.visible(aborted) == []
    assert (
        rows.actor(
            f"SELECT count(*) FROM archive.conversations WHERE conversation_id='{aborted}'"
        ).stdout.strip()
        == "0"
    )
    rows.create_branch(child=aborted)
    assert rows.visible(aborted) == rows.visible(child)


@pytest.mark.parametrize("ordinal", (0, -1, 1))
def test_t06_snapshot_ordinal_boundaries_and_duplicate_rejected(branch_rows, ordinal):
    rows = branch_rows
    child = rows.create_branch()
    failed = rows.actor(
        f"INSERT INTO archive.conversation_branch_revisions VALUES ('{rows.user}','{child}',{ordinal},'{rows.message}','{rows.revision}')",
        check=False,
    )
    assert failed.returncode != 0
    assert (
        "check constraint" in failed.stderr
        if ordinal <= 0
        else "duplicate key" in failed.stderr
    )


def test_t06_incomplete_branch_and_missing_actor_fail_closed(branch_rows):
    rows = branch_rows
    child = str(uuid.uuid7())
    failed = rows.actor(rows.branch_sql(child), check=False)
    assert failed.returncode != 0 and "dense exact parent prefix" in failed.stderr
    assert (
        rows.actor(
            f"SELECT count(*) FROM archive.conversations WHERE conversation_id='{child}'"
        ).stdout.strip()
        == "0"
    )
    failed = rows.database.sql(
        f"INSERT INTO archive.conversations(conversation_id,user_id,title) VALUES ('{child}','{rows.user}','synthetic')",
        "mimir_api",
        check=False,
    )
    assert failed.returncode != 0 and "row-level security" in failed.stderr


@pytest.mark.parametrize(
    "fault", ("missing", "gap", "swapped", "wrong_revision", "extra", "root")
)
@pytest.mark.parametrize("clear_actor", (False, True))
def test_t06_malformed_snapshot_rejected_and_rolled_back(
    branch_rows, fault, clear_actor
):
    rows = branch_rows
    rows.actor(rows.message_sql(2))
    point = rows.actor(
        f"SELECT revision_id FROM archive.conversation_visible_revisions WHERE conversation_id='{rows.conversation}' AND ordinal=2"
    ).stdout.strip()
    extra_revision = str(uuid.uuid7())
    rows.actor(
        f"INSERT INTO archive.message_revisions(revision_id,user_id,message_id,revision_number,content_text) VALUES ('{extra_revision}','{rows.user}','{rows.message}',2,'synthetic')"
    )
    child = str(uuid.uuid7())
    create = rows.branch_sql(child, point=point)
    select_sql = f"SELECT user_id,'{child}',ordinal,message_id,revision_id FROM archive.conversation_visible_revisions WHERE conversation_id='{rows.conversation}'"
    if fault == "missing":
        select_sql += " AND ordinal=1"
    elif fault == "gap":
        select_sql = select_sql.replace(",ordinal,", ",ordinal+1,")
    elif fault == "swapped":
        select_sql = select_sql.replace(",ordinal,", ",3-ordinal,")
    elif fault == "wrong_revision":
        select_sql = select_sql.replace(
            ",revision_id FROM",
            f",CASE WHEN ordinal=1 THEN '{extra_revision}'::uuid ELSE revision_id END FROM",
        )
    elif fault == "extra":
        create = rows.branch_sql(child)  # boundary one, snapshot two
    else:
        create = f"INSERT INTO archive.conversations(conversation_id,user_id,title) VALUES ('{child}','{rows.user}','synthetic root')"
    result = rows.actor(
        create
        + "; INSERT INTO archive.conversation_branch_revisions(user_id,conversation_id,ordinal,message_id,revision_id) "
        + select_sql
        + "; SELECT 'reference_inserts_finished'"
        + ("; RESET app.current_user_id" if clear_actor else ""),
        check=False,
    )
    assert result.returncode != 0 and "dense exact parent prefix" in result.stderr
    # Missing/substituted/reordered content fails at the deferred commit guard;
    # an upper-bound violation must fail immediately before this marker.
    assert ("reference_inserts_finished" in result.stdout) == (
        fault in ("missing", "swapped", "wrong_revision")
    )
    assert (
        rows.actor(
            f"SELECT count(*) FROM archive.conversations WHERE conversation_id='{child}'"
        ).stdout.strip()
        == "0"
    )
    assert (
        rows.actor(
            f"SELECT count(*) FROM archive.conversation_branch_revisions WHERE conversation_id='{child}'"
        ).stdout.strip()
        == "0"
    )


@pytest.mark.parametrize(
    "fault",
    (
        "unselected",
        "unrelated",
        "foreign_parent",
        "foreign_point",
        "project",
        "self",
        "mode",
    ),
)
def test_t06_invalid_linkage_and_cross_owner_foreign_keys(branch_rows, fault):
    rows = branch_rows
    other = BranchRows(rows.database)
    other.seed()
    child = str(uuid.uuid7())
    sql = rows.branch_sql(child)
    if fault == "unselected":
        point = str(uuid.uuid7())
        rows.actor(
            f"INSERT INTO archive.message_revisions(revision_id,user_id,message_id,revision_number,content_text) VALUES ('{point}','{rows.user}','{rows.message}',2,'synthetic')"
        )
        sql = rows.branch_sql(child, point=point)
    elif fault == "unrelated":
        sibling = rows.create_branch(mode="replace_message")
        root = rows.conversation
        rows.conversation = sibling
        point = str(uuid.uuid7())
        rows.actor(rows.message_sql(1, revision=point))
        rows.conversation = root
        sql = rows.branch_sql(child, point=point)
    elif fault == "foreign_parent":
        # Direct VALUES avoids an RLS-filtered INSERT SELECT silently inserting zero rows.
        sql = f"INSERT INTO archive.conversations(conversation_id,user_id,title,parent_conversation_id,branch_point_revision_id,branch_mode) VALUES ('{child}','{rows.user}','synthetic','{other.conversation}','{other.revision}','after_revision')"
    elif fault == "foreign_point":
        sql = rows.branch_sql(child, point=other.revision)
    elif fault == "project":
        sql = sql.replace("project_id,'synthetic branch'", "NULL,'synthetic branch'")
    elif fault == "self":
        sql = sql.replace(
            f"'{rows.conversation}','{rows.revision}'", f"'{child}','{rows.revision}'"
        )
    else:
        sql = rows.branch_sql(child, mode="unknown")
    assert rows.actor(sql, check=False).returncode != 0
    child = rows.create_branch()
    # Composite owner FK rejects a same-owner message paired with a foreign revision.
    assert (
        rows.owner(
            f"INSERT INTO archive.conversation_branch_revisions VALUES ('{rows.user}','{child}',2,'{rows.message}','{other.revision}')",
            check=False,
        ).returncode
        != 0
    )
    assert (
        rows.owner(
            f"INSERT INTO archive.conversation_branch_revisions VALUES ('{other.user}','{child}',2,'{other.message}','{other.revision}')",
            check=False,
        ).returncode
        != 0
    )


@pytest.mark.parametrize("role", RUNTIME)
def test_t06_runtime_privileges_rls_and_view_scope(branch_rows, role):
    rows = branch_rows
    child = rows.create_branch()
    for statement in (
        f"UPDATE archive.conversation_branch_revisions SET ordinal=2 WHERE conversation_id='{child}'",
        f"DELETE FROM archive.conversation_branch_revisions WHERE conversation_id='{child}'",
        "TRUNCATE archive.conversation_branch_revisions",
        "SELECT archive.require_exact_branch_snapshot()",
        f"UPDATE archive.conversations SET parent_conversation_id=NULL WHERE conversation_id='{child}'",
    ):
        assert rows.actor(statement, role=role, check=False).returncode != 0
    if role in ("auth", "maintenance"):
        assert (
            rows.actor(
                "SELECT * FROM archive.conversation_visible_revisions",
                role=role,
                check=False,
            ).returncode
            != 0
        )
        return
    other = BranchRows(rows.database)
    other.seed()
    for end in ("COMMIT", "ROLLBACK"):
        result = rows.database.sql(
            f"""
            BEGIN; SET LOCAL app.current_user_id='{rows.user}';
            SELECT count(*) FROM archive.conversation_branch_revisions;
            SELECT count(*) FROM archive.conversation_visible_revisions WHERE user_id<>'{rows.user}';
            {end};
            SELECT count(*) FROM archive.conversation_branch_revisions;
            SELECT count(*) FROM archive.conversation_visible_revisions;
        """,
            f"mimir_{role}",
        )
        assert result.stdout.splitlines() == ["1", "0", "0", "0"]
    assert (
        rows.actor(
            "SET LOCAL row_security=off; SELECT * FROM archive.conversation_branch_revisions",
            role=role,
            check=False,
        ).returncode
        != 0
    )
    assert (
        rows.actor(
            "SET LOCAL app.current_user_id='malformed'; SELECT * FROM archive.conversation_visible_revisions",
            role=role,
            check=False,
        ).returncode
        != 0
    )
    assert (
        rows.actor(
            f"INSERT INTO archive.conversation_branch_revisions VALUES ('{other.user}','{child}',2,'{other.message}','{other.revision}')",
            role=role,
            check=False,
        ).returncode
        != 0
    )
    if role == "worker":
        assert (
            rows.actor(
                rows.branch_sql(str(uuid.uuid7())), role=role, check=False
            ).returncode
            != 0
        )


def test_t06_committed_snapshot_and_linkage_are_immutable(branch_rows):
    rows = branch_rows
    child = rows.create_branch()
    for assignment in (
        "parent_conversation_id=NULL",
        "branch_point_revision_id=NULL",
        "branch_mode='replace_message'",
        "inherited_revision_count=0",
    ):
        result = rows.owner(
            f"UPDATE archive.conversations SET {assignment} WHERE conversation_id='{child}'",
            check=False,
        )
        assert result.returncode != 0 and "immutable" in result.stderr
    assert (
        rows.owner(
            f"UPDATE archive.conversation_branch_revisions SET ordinal=ordinal WHERE conversation_id='{child}'",
            check=False,
        ).returncode
        != 0
    )
    rows.actor(rows.message_sql())
    # Adding valid later parent history to an already committed child is forbidden.
    assert (
        rows.actor(
            f"INSERT INTO archive.conversation_branch_revisions SELECT user_id,'{child}',ordinal,message_id,revision_id FROM archive.conversation_visible_revisions WHERE conversation_id='{rows.conversation}' AND ordinal=2",
            check=False,
        ).returncode
        != 0
    )
    assert (
        rows.owner(
            f"DELETE FROM archive.conversations WHERE conversation_id='{rows.conversation}'",
            check=False,
        ).returncode
        != 0
    )
    assert (
        rows.owner(
            f"DELETE FROM archive.message_revisions WHERE revision_id='{rows.revision}'",
            check=False,
        ).returncode
        != 0
    )
    assert rows.visible(child) == [f"1|{rows.message}|{rows.revision}"]


def test_t06_competing_branches_and_parent_appends(branch_rows):
    rows = branch_rows
    barrier = threading.Barrier(3)
    children = [str(uuid.uuid7()), str(uuid.uuid7())]

    def execute(sql):
        barrier.wait(timeout=15)
        return rows.actor(sql)

    statements = [
        rows.branch_sql(child) + ";" + rows.snapshot_sql(child) for child in children
    ]
    statements.append(rows.message_sql())
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(execute, statements))
    assert all(result.returncode == 0 for result in results)
    for child in children:
        assert rows.visible(child) == [f"1|{rows.message}|{rows.revision}"]
    assert len(rows.visible(rows.conversation)) == 2


def test_t06_branch_and_parent_delete_preserve_foreign_keys(branch_rows):
    rows = branch_rows
    child = str(uuid.uuid7())
    barrier = threading.Barrier(2)

    def branch():
        barrier.wait(timeout=15)
        return rows.actor(
            rows.branch_sql(child) + ";" + rows.snapshot_sql(child), check=False
        )

    def delete():
        barrier.wait(timeout=15)
        return rows.owner(
            # Storage-only candidate purge, under the privileged test owner.
            # Removing all source rows avoids relying on pre-existing message
            # FKs to make every deletion fail regardless of the branch race.
            f"""
                SELECT 1 FROM archive.conversations
                    WHERE conversation_id='{rows.conversation}' FOR UPDATE;
                DELETE FROM archive.message_revisions WHERE message_id='{rows.message}';
                DELETE FROM archive.messages WHERE message_id='{rows.message}';
                DELETE FROM archive.conversations WHERE conversation_id='{rows.conversation}'
            """,
            check=False,
        )

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        created = pool.submit(branch)
        deleted = pool.submit(delete)
        branch_result, purge_result = created.result(), deleted.result()
    remaining = rows.actor(
        f"SELECT count(*) FROM archive.conversations WHERE conversation_id IN ('{child}','{rows.conversation}')"
    ).stdout.strip()
    if purge_result.returncode == 0:
        assert remaining == "0"
        assert rows.visible(child) == []
    else:
        assert branch_result.returncode == 0
        assert remaining == "2"
        assert rows.visible(child) == [f"1|{rows.message}|{rows.revision}"]


V005 = "V005__runtime_jobs_and_operations.sql"
RUNTIME_TABLES = (
    "model_runs",
    "model_run_attempts",
    "jobs",
    "memory_ingestions",
    "operation_ledger",
    "outbox_events",
    "context_assembly_records",
    "deletion_controls",
)


class RuntimeRows(ArchiveRows):
    """SQL protocol probes for T07 storage, not a production queue/executor."""

    def __init__(self, database):
        super().__init__(database)
        self.run = str(uuid.uuid7())
        self.job = str(uuid.uuid7())
        self.token = str(uuid.uuid4())

    def run_sql(self, run=None, kind="conversation", extra_columns="", extra_values=""):
        conversation = f"'{self.conversation}'" if kind == "conversation" else "NULL"
        message = f"'{self.message}'" if kind == "conversation" else "NULL"
        return f"""
            INSERT INTO runtime.model_runs(run_id,user_id,kind,conversation_id,input_message_id,
                model_config_id{extra_columns}) VALUES ('{run or self.run}','{self.user}',
                '{kind}',{conversation},{message},'synthetic-model'{extra_values})
        """

    def job_sql(self, job=None, job_type="memory_ingest"):
        return f"""
            INSERT INTO runtime.jobs(job_id,user_id,job_type)
                VALUES ('{job or self.job}','{self.user}','{job_type}')
        """

    def running_sql(self, run=None, token=None, generation=1):
        return f"""
            UPDATE runtime.model_runs SET status='running',started_at=created_at,
                execution_token='{token or self.token}',execution_generation={generation},
                lease_expires_at=clock_timestamp()+interval '2 minutes'
                WHERE run_id='{run or self.run}'
        """

    def finish_sql(self, outcome="cancelled", run=None, extra=""):
        return f"""
            UPDATE runtime.model_runs SET status='{outcome}',completed_at=clock_timestamp(),
                execution_token=NULL,lease_expires_at=NULL {extra}
                WHERE run_id='{run or self.run}'
        """

    def operation_sql(self, key="synthetic-key", run=None, kind="message_submit"):
        standalone = kind == "standalone_submit"
        conversation = "NULL" if standalone else f"'{self.conversation}'"
        message = "NULL" if standalone else f"'{self.message}'"
        version = "NULL" if standalone else "1"
        return f"""
            INSERT INTO runtime.operation_ledger(user_id,operation_type,idempotency_key,
                request_fingerprint,run_id,conversation_id,message_id,conversation_version,
                retained_until,tombstone_until) VALUES ('{self.user}','{kind}','{key}',
                sha256('synthetic fingerprint'::bytea),'{run or self.run}',{conversation},
                {message},{version},CURRENT_TIMESTAMP+interval '720 hours',
                CURRENT_TIMESTAMP+interval '1440 hours')
        """

    def claim_sql(self, token=None, predicate=None):
        return f"""
            WITH next AS (SELECT job_id FROM runtime.jobs
                WHERE user_id='{self.user}' AND status IN ('pending','retry_wait')
                    AND available_at <= clock_timestamp() {predicate or ""}
                ORDER BY created_at,job_id FOR UPDATE SKIP LOCKED LIMIT 1)
            UPDATE runtime.jobs j SET status='running',lease_token='{token or self.token}',
                lease_generation=lease_generation+1,attempt_count=attempt_count+1,
                heartbeat_at=clock_timestamp(),lease_expires_at=clock_timestamp()+interval '2 minutes'
                FROM next WHERE j.job_id=next.job_id RETURNING j.job_id
        """

    def success_sql(self):
        assistant, revision = str(uuid.uuid7()), str(uuid.uuid7())
        return (
            self.message_sql(2, assistant, revision, role="assistant")
            + ";"
            + self.finish_sql(
                "completed", extra=f",assistant_message_id='{assistant}'"
            ),
            revision,
        )

    def ingestion_sql(self, assistant_revision, job=None):
        return f"""
            INSERT INTO runtime.memory_ingestions(ingestion_id,user_id,job_id,run_id,
                conversation_id,project_id,user_revision_id,assistant_revision_id,
                provider_config_id,committed_at) VALUES ('{uuid.uuid7()}','{self.user}',
                '{job or self.job}','{self.run}','{self.conversation}','{self.project}',
                '{self.revision}','{assistant_revision}','synthetic-memory',CURRENT_TIMESTAMP)
        """


@pytest.fixture(scope="module")
def runtime_database(tmp_path_factory):
    stack = DatabaseStack(
        tmp_path_factory.mktemp("runtime-database"), through_version=5
    )
    try:
        stack.start()
        stack.migrate()
        yield stack
    finally:
        stack.cleanup()


@pytest.fixture
def runtime_rows(runtime_database):
    rows = RuntimeRows(runtime_database)
    rows.seed()
    rows.actor(rows.run_sql() + ";" + rows.job_sql())
    return rows


def test_t07_fresh_repeat_validate_restart_catalog(runtime_rows):
    rows = runtime_rows
    database = rows.database
    history_sql = "SELECT version,checksum,success FROM public.flyway_schema_history ORDER BY installed_rank"
    history = database.sql(history_sql).stdout
    assert [line.split("|")[0] for line in history.splitlines()] == [
        "001",
        "002",
        "003",
        "004",
        "005",
    ]
    assert database.sql("SHOW server_version_num").stdout.startswith("18")
    database.migrate()
    database.flyway("validate")
    database.compose("restart", "postgres")
    database.compose("up", "-d", "--wait", "postgres")
    database.flyway("validate")
    assert database.sql(history_sql).stdout == history
    tables = database.sql("""
        SELECT relname,pg_get_userbyid(relowner),relrowsecurity,relforcerowsecurity
        FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
        WHERE n.nspname='runtime' AND relkind='r' ORDER BY relname
    """).stdout.splitlines()
    assert tables == [f"{name}|mimir_owner|t|t" for name in sorted(RUNTIME_TABLES)]
    indexes = database.sql("""
        SELECT indexname FROM pg_indexes WHERE schemaname='runtime'
            AND indexname IN ('model_runs_one_active_conversation','model_runs_pending',
                'model_runs_leases','model_runs_expiry','model_run_attempts_one_open',
                'jobs_claimable','jobs_owner_fifo','jobs_expired_leases',
                'operation_ledger_cleanup','outbox_events_unpublished')
    """).stdout.splitlines()
    assert len(indexes) == 10
    assert (
        database.sql("""
        SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
        WHERE n.nspname='runtime' AND (p.prosecdef OR EXISTS
            (SELECT FROM aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) a
                WHERE a.grantee=0 AND a.privilege_type='EXECUTE'))
    """).stdout.strip()
        == "0"
    )
    assert (
        rows.actor(
            f"SELECT status FROM runtime.model_runs WHERE run_id='{rows.run}'"
        ).stdout.strip()
        == "pending"
    )


def test_t07_upgrade_rollback_recovery_and_checksum_drift(tmp_path):
    database = DatabaseStack(tmp_path, through_version=4)
    try:
        database.start()
        database.migrate()
        rows = BranchRows(database)
        rows.seed()
        child = rows.create_branch()
        visible = rows.visible(child)
        history_sql = "SELECT version,checksum FROM public.flyway_schema_history ORDER BY installed_rank"
        history = database.sql(history_sql).stdout
        candidate = database.migrations / V005
        original = (ROOT / "backend/migrations" / V005).read_bytes()
        candidate.write_bytes(original + b"\nSELECT 1/0;\n")
        assert database.flyway("migrate", check=False).returncode != 0
        assert database.sql(history_sql).stdout == history
        assert (
            database.sql("""
            SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
                WHERE n.nspname='runtime'
        """).stdout.strip()
            == "0"
        )
        assert (
            database.sql(
                "SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='runtime'"
            ).stdout.strip()
            == "0"
        )
        candidate.write_bytes(original)
        database.flyway("migrate")
        database.flyway("validate")
        assert database.sql(history_sql + " LIMIT 4").stdout == history
        assert rows.visible(child) == visible
        try:
            candidate.write_bytes(original + b"\nSELECT 12345;\n")
            failed = database.flyway("validate", check=False)
            assert (
                failed.returncode != 0
                and "checksum" in (failed.stdout + failed.stderr).lower()
            )
            assert database.flyway("migrate", check=False).returncode != 0
        finally:
            candidate.write_bytes(original)
        database.flyway("validate")
    finally:
        database.cleanup()


def test_t07_active_run_uniqueness_competing_transactions(runtime_rows):
    rows = runtime_rows
    assert rows.actor(rows.run_sql(str(uuid.uuid7())), check=False).returncode != 0
    rows.actor(rows.finish_sql(), role="worker")
    barrier = threading.Barrier(2)

    def submit():
        barrier.wait(timeout=15)
        return rows.actor(rows.run_sql(str(uuid.uuid7())), check=False)

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results = [
            future.result() for future in [pool.submit(submit), pool.submit(submit)]
        ]
    assert sorted(result.returncode == 0 for result in results) == [False, True]
    assert "unique constraint" in next(
        result.stderr for result in results if result.returncode
    )


def test_t07_standalone_parallel_runs_and_protected_input(runtime_rows):
    rows = runtime_rows
    before = rows.actor(
        "SELECT count(*) FROM archive.messages; SELECT count(*) FROM archive.conversations"
    ).stdout
    standalone = str(uuid.uuid7())
    rows.actor(
        rows.run_sql(
            standalone,
            "standalone",
            ",input_text",
            ",'synthetic prompt'",
        )
        + ";"
        + rows.run_sql(str(uuid.uuid7()), "standalone")
    )
    assert (
        rows.actor(
            f"SELECT input_text='synthetic prompt' FROM runtime.model_runs WHERE run_id='{standalone}'"
        ).stdout.strip()
        == "t"
    )
    rows.actor(rows.running_sql(standalone), role="worker")
    # Use one timestamp for exact completed_at/expiry, as a future finalizer must.
    rows.actor(
        f"""
        UPDATE runtime.model_runs SET status='completed',completed_at=CURRENT_TIMESTAMP,
            execution_token=NULL,lease_expires_at=NULL,final_text='synthetic result',
            result_expires_at=CURRENT_TIMESTAMP+interval '168 hours' WHERE run_id='{standalone}'
    """,
        role="worker",
    )
    assert (
        rows.actor(
            "SELECT count(*) FROM archive.messages; SELECT count(*) FROM archive.conversations"
        ).stdout
        == before
    )
    assert (
        rows.actor("SELECT count(*) FROM runtime.memory_ingestions").stdout.strip()
        == "0"
    )
    assert (
        rows.actor(
            f"SELECT result_expires_at-completed_at FROM runtime.model_runs WHERE run_id='{standalone}'"
        ).stdout.strip()
        == "7 days"
    )


@pytest.mark.parametrize("characters,accepted", ((524288, True), (524289, False)))
def test_t07_standalone_input_utf8_limit(runtime_rows, characters, accepted):
    rows = runtime_rows
    run = str(uuid.uuid7())
    result = rows.actor(
        rows.run_sql(run, "standalone", ",input_text", f",repeat('é',{characters})"),
        check=False,
    )
    assert (result.returncode == 0) is accepted
    if accepted:
        assert (
            rows.actor(
                f"SELECT octet_length(convert_to(input_text,'UTF8')) FROM runtime.model_runs WHERE run_id='{run}'"
            ).stdout.strip()
            == "1048576"
        )
    else:
        assert (
            rows.actor(
                f"SELECT count(*) FROM runtime.model_runs WHERE run_id='{run}'"
            ).stdout.strip()
            == "0"
        )


@pytest.mark.parametrize("role", ("api", "worker"))
def test_t07_standalone_input_scope_and_runtime_write_denial(runtime_rows, role):
    rows = runtime_rows
    run = str(uuid.uuid7())
    rows.actor(rows.run_sql(run, "standalone", ",input_text", ",'synthetic prompt'"))
    other = RuntimeRows(rows.database)
    other.seed()
    query = f"SELECT count(*) FROM runtime.model_runs WHERE run_id='{run}' AND input_text IS NOT NULL"
    assert rows.actor(query, role=role).stdout.strip() == "1"
    assert other.actor(query, role=role).stdout.strip() == "0"
    # Reuse the same real connection across COMMIT; no prompt text is emitted.
    assert rows.database.sql(
        f"BEGIN; SET LOCAL app.current_user_id='{rows.user}'; {query}; COMMIT; {query}",
        f"mimir_{role}",
    ).stdout.splitlines() == ["1", "0"]
    assert (
        rows.actor(
            f"UPDATE runtime.model_runs SET input_text='changed' WHERE run_id='{run}'",
            role=role,
            check=False,
        ).returncode
        != 0
    )
    assert rows.database.sql("""
        SELECT column_name,data_type FROM information_schema.columns
        WHERE table_schema='runtime' AND table_name='model_runs'
            AND column_name IN ('input_text','input_ciphertext','input_key_id')
        ORDER BY column_name
    """).stdout.splitlines() == ["input_text|text"]


@pytest.mark.parametrize(
    "fault",
    (
        "kind",
        "missing_input",
        "standalone_conversation",
        "wrong_conversation",
        "assistant_input",
        "standalone_input_on_conversation",
        "initial_terminal",
    ),
)
def test_t07_invalid_run_shapes_and_message_roles(runtime_rows, fault):
    rows = runtime_rows
    rows.actor(rows.finish_sql(), role="worker")
    sql = rows.run_sql(str(uuid.uuid7()))
    if fault == "kind":
        sql = sql.replace("'conversation'", "'unknown'")
    elif fault == "missing_input":
        sql = sql.replace(f"'{rows.message}'", "NULL")
    elif fault == "standalone_conversation":
        sql = sql.replace("'conversation'", "'standalone'")
    elif fault == "wrong_conversation":
        other = str(uuid.uuid7())
        rows.actor(
            f"INSERT INTO archive.conversations(conversation_id,user_id,title) VALUES ('{other}','{rows.user}','synthetic')"
        )
        sql = sql.replace(f"'{rows.conversation}'", f"'{other}'")
    elif fault == "assistant_input":
        message = str(uuid.uuid7())
        rows.actor(rows.message_sql(2, message=message, role="assistant"))
        sql = sql.replace(f"'{rows.message}'", f"'{message}'")
    elif fault == "standalone_input_on_conversation":
        sql = rows.run_sql(
            str(uuid.uuid7()),
            extra_columns=",input_text",
            extra_values=",'synthetic prompt'",
        )
    else:
        sql = rows.run_sql(
            str(uuid.uuid7()), extra_columns=",status", extra_values=",'completed'"
        )
    assert rows.actor(sql, check=False).returncode != 0


@pytest.mark.parametrize(
    "fault",
    (
        "unclaimed",
        "skip_running",
        "sequence",
        "new_token_same_generation",
        "backwards_state",
        "no_assistant",
        "standalone_expiry",
    ),
)
def test_t07_run_state_checkpoint_and_fencing_constraints(runtime_rows, fault):
    rows = runtime_rows
    if fault in ("unclaimed", "skip_running"):
        sql = (
            "status='running'"
            if fault == "unclaimed"
            else "status='completed',completed_at=CURRENT_TIMESTAMP"
        )
    else:
        rows.actor(rows.running_sql(), role="worker")
        rows.actor(
            f"UPDATE runtime.model_runs SET checkpoint_text='synthetic partial',checkpoint_sequence=1 WHERE run_id='{rows.run}'",
            role="worker",
        )
        sql = {
            "sequence": "checkpoint_text='changed',checkpoint_sequence=1",
            "new_token_same_generation": f"execution_token='{uuid.uuid4()}'",
            "backwards_state": "status='pending',execution_token=NULL,lease_expires_at=NULL",
            "no_assistant": "status='completed',completed_at=CURRENT_TIMESTAMP,execution_token=NULL,lease_expires_at=NULL",
            "standalone_expiry": "result_expires_at=CURRENT_TIMESTAMP",
        }[fault]
    assert (
        rows.actor(
            f"UPDATE runtime.model_runs SET {sql} WHERE run_id='{rows.run}'",
            role="worker",
            check=False,
        ).returncode
        != 0
    )


def test_t07_successful_pair_ingestion_atomicity_and_deduplication(runtime_rows):
    rows = runtime_rows
    rows.actor(rows.running_sql(), role="worker")
    success, revision = rows.success_sql()
    failed = rows.actor(
        success + ";" + rows.ingestion_sql(revision) + ";SELECT 1/0",
        role="worker",
        check=False,
    )
    assert failed.returncode != 0
    assert rows.actor(
        f"SELECT status FROM runtime.model_runs WHERE run_id='{rows.run}'; SELECT count(*) FROM archive.messages WHERE conversation_id='{rows.conversation}'"
    ).stdout.splitlines() == ["running", "1"]
    rows.actor(success + ";" + rows.ingestion_sql(revision), role="worker")
    duplicate_job = str(uuid.uuid7())
    rows.actor(rows.job_sql(duplicate_job))
    assert (
        rows.actor(
            rows.ingestion_sql(revision, duplicate_job), role="worker", check=False
        ).returncode
        != 0
    )
    assert (
        rows.actor(rows.finish_sql("failed"), role="worker", check=False).returncode
        != 0
    )
    assert (
        rows.actor(
            f"UPDATE runtime.model_runs SET checkpoint_text='rewrite',checkpoint_sequence=1 WHERE run_id='{rows.run}'",
            role="worker",
            check=False,
        ).returncode
        != 0
    )


@pytest.mark.parametrize("fault", ("wrong_pair", "wrong_job_type"))
def test_t07_ingestion_cannot_bypass_exact_pair_or_serial_job_type(runtime_rows, fault):
    rows = runtime_rows
    rows.actor(rows.running_sql(), role="worker")
    success, revision = rows.success_sql()
    rows.actor(success, role="worker")
    if fault == "wrong_pair":
        sql = rows.ingestion_sql(rows.revision)
    else:
        job = str(uuid.uuid7())
        rows.actor(rows.job_sql(job, "synthetic"))
        sql = rows.ingestion_sql(revision, job)
    result = rows.actor(sql, role="worker", check=False)
    assert result.returncode != 0 and "ingestion requires" in result.stderr


@pytest.mark.parametrize(
    "outcome", ("pending", "cancelled", "failed", "interrupted", "standalone")
)
def test_t07_ineligible_ingestion_sources_rejected(runtime_rows, outcome):
    rows = runtime_rows
    if outcome == "standalone":
        rows.actor(rows.finish_sql(), role="worker")
        rows.run = str(uuid.uuid7())
        rows.actor(rows.run_sql(kind="standalone"))
    elif outcome != "pending":
        rows.actor(rows.finish_sql(outcome), role="worker")
    assert (
        rows.actor(
            rows.ingestion_sql(rows.revision), role="worker", check=False
        ).returncode
        != 0
    )


def test_t07_attempt_identity_usage_and_terminal_evidence(runtime_rows):
    rows = runtime_rows
    rows.actor(rows.running_sql(), role="worker")
    attempt = str(uuid.uuid7())
    insert = f"""
        INSERT INTO runtime.model_run_attempts(attempt_id,user_id,run_id,attempt_number,
            execution_generation,execution_token,provider_config_id) VALUES
            ('{attempt}','{rows.user}','{rows.run}',1,1,'{rows.token}','synthetic-provider')
    """
    rows.actor(insert, role="worker")
    assert (
        rows.actor(
            insert.replace(attempt, str(uuid.uuid7())).replace(",1,1,", ",2,1,"),
            role="worker",
            check=False,
        ).returncode
        != 0
    )
    assert (
        rows.actor(
            f"UPDATE runtime.model_run_attempts SET output_tokens=-1 WHERE attempt_id='{attempt}'",
            role="worker",
            check=False,
        ).returncode
        != 0
    )
    rows.actor(
        f"UPDATE runtime.model_run_attempts SET output_visible=true,outcome='interrupted',completed_at=CURRENT_TIMESTAMP WHERE attempt_id='{attempt}'",
        role="worker",
    )
    assert (
        rows.actor(
            f"UPDATE runtime.model_run_attempts SET outcome='completed' WHERE attempt_id='{attempt}'",
            role="worker",
            check=False,
        ).returncode
        != 0
    )


def test_t07_competing_skip_locked_claims_and_stale_job_token(runtime_rows):
    rows = runtime_rows
    rows.job = str(uuid.uuid7())
    second_job = str(uuid.uuid7())
    rows.actor(
        rows.job_sql(job_type="synthetic") + ";" + rows.job_sql(second_job, "synthetic")
    )
    barrier = threading.Barrier(2)

    def claim():
        barrier.wait(timeout=15)
        # Hold row locks long enough for the competing worker to skip them.
        return rows.actor(
            rows.claim_sql(str(uuid.uuid4()), "AND job_type='synthetic'")
            + ";SELECT pg_sleep(0.2)",
            role="worker",
        ).stdout.strip()

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results = [
            future.result() for future in [pool.submit(claim), pool.submit(claim)]
        ]
    assert {result.splitlines()[0] for result in results} == {rows.job, second_job}
    old_token = rows.actor(
        f"SELECT lease_token FROM runtime.jobs WHERE job_id='{rows.job}'"
    ).stdout.strip()
    rows.actor(
        f"""
        UPDATE runtime.jobs SET heartbeat_at=CURRENT_TIMESTAMP-interval '3 minutes',
            lease_expires_at=CURRENT_TIMESTAMP-interval '1 minute' WHERE job_id='{rows.job}';
        UPDATE runtime.jobs SET status='reconciliation_required',lease_token=NULL,
            lease_expires_at=NULL,heartbeat_at=NULL
            WHERE job_id='{rows.job}' AND lease_expires_at < CURRENT_TIMESTAMP;
    """,
        role="worker",
    )
    # Unknown external outcomes cannot be directly reclaimed as retry_wait/running.
    assert (
        rows.actor(
            f"UPDATE runtime.jobs SET status='retry_wait' WHERE job_id='{rows.job}'",
            role="worker",
            check=False,
        ).returncode
        != 0
    )
    rows.actor(
        f"UPDATE runtime.jobs SET status='pending' WHERE job_id='{rows.job}'",
        role="worker",
    )
    rows.actor(rows.claim_sql(predicate=f"AND job_id='{rows.job}'"), role="worker")
    finish = f"""
        UPDATE runtime.jobs SET status='completed',completed_at=CURRENT_TIMESTAMP,
            lease_token=NULL,lease_expires_at=NULL,heartbeat_at=NULL
            WHERE job_id='{rows.job}' AND status='running' AND lease_token='{{token}}'
            RETURNING job_id
    """
    assert (
        rows.actor(finish.format(token=old_token), role="worker").stdout.strip() == ""
    )
    assert (
        rows.actor(finish.format(token=rows.token), role="worker").stdout.strip()
        == rows.job
    )
    assert (
        rows.actor(
            f"UPDATE runtime.jobs SET status='pending',completed_at=NULL WHERE job_id='{rows.job}'",
            role="worker",
            check=False,
        ).returncode
        != 0
    )


def test_t07_job_attempt_bound_and_retry_lease_shape(runtime_rows):
    rows = runtime_rows
    for count in range(1, 6):
        token = str(uuid.uuid4())
        rows.actor(rows.claim_sql(token), role="worker")
        assert rows.actor(
            f"SELECT attempt_count FROM runtime.jobs WHERE job_id='{rows.job}'"
        ).stdout.strip() == str(count)
        rows.actor(
            f"UPDATE runtime.jobs SET status='retry_wait',lease_token=NULL,lease_expires_at=NULL,heartbeat_at=NULL WHERE job_id='{rows.job}'",
            role="worker",
        )
    assert (
        rows.actor(
            rows.claim_sql(str(uuid.uuid4())), role="worker", check=False
        ).returncode
        != 0
    )
    assert (
        rows.actor(
            f"UPDATE runtime.jobs SET lease_token='{uuid.uuid4()}' WHERE job_id='{rows.job}'",
            role="worker",
            check=False,
        ).returncode
        != 0
    )


def test_t07_operation_replay_identity_race_and_retention(runtime_rows):
    rows = runtime_rows
    barrier = threading.Barrier(2)

    def accept():
        barrier.wait(timeout=15)
        return rows.actor(rows.operation_sql(), check=False)

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results = [
            future.result() for future in [pool.submit(accept), pool.submit(accept)]
        ]
    assert sorted(result.returncode == 0 for result in results) == [False, True]
    assert (
        rows.actor(
            f"SELECT run_id,conversation_id,retained_until-accepted_at,tombstone_until-retained_until,resolved_at IS NULL FROM runtime.operation_ledger WHERE user_id='{rows.user}'"
        ).stdout.strip()
        == f"{rows.run}|{rows.conversation}|30 days|30 days|t"
    )
    for assignment in (
        "request_fingerprint=sha256('changed'::bytea)",
        "retained_until=retained_until+interval '1 day'",
        f"run_id='{uuid.uuid7()}'",
    ):
        assert (
            rows.owner(
                f"UPDATE runtime.operation_ledger SET {assignment} WHERE user_id='{rows.user}'",
                check=False,
            ).returncode
            != 0
        )
    # Replay can query the same fingerprint/identity without storing prompt bodies.
    assert (
        rows.actor(
            f"SELECT run_id FROM runtime.operation_ledger WHERE user_id='{rows.user}' AND request_fingerprint=sha256('synthetic fingerprint'::bytea)"
        ).stdout.strip()
        == rows.run
    )
    assert (
        rows.actor(
            f"SELECT run_id FROM runtime.operation_ledger WHERE user_id='{rows.user}' AND request_fingerprint=sha256('changed'::bytea)"
        ).stdout.strip()
        == ""
    )


@pytest.mark.parametrize(
    "fault",
    (
        "short_key",
        "long_key",
        "invalid_key",
        "unknown_type",
        "short_hash",
        "bad_retention",
        "wrong_run_kind",
    ),
)
def test_t07_operation_identity_boundaries(runtime_rows, fault):
    rows = runtime_rows
    sql = rows.operation_sql()
    if fault == "short_key":
        sql = sql.replace("synthetic-key", "short")
    elif fault == "long_key":
        sql = sql.replace("synthetic-key", "x" * 129)
    elif fault == "invalid_key":
        sql = sql.replace("synthetic-key", "invalid key")
    elif fault == "unknown_type":
        sql = sql.replace("message_submit", "unknown")
    elif fault == "short_hash":
        sql = sql.replace("sha256('synthetic fingerprint'::bytea)", "'short'::bytea")
    elif fault == "bad_retention":
        sql = sql.replace("720 hours", "721 hours")
    else:
        sql = rows.operation_sql(kind="standalone_submit")
    assert rows.actor(sql, check=False).returncode != 0


@pytest.mark.parametrize("role", ("api", "worker"))
def test_t07_all_operational_tables_rls_context_and_owner_integrity(runtime_rows, role):
    rows = runtime_rows
    other = RuntimeRows(rows.database)
    other.seed()
    other.actor(other.run_sql() + ";" + other.job_sql())
    rows.actor(rows.operation_sql())
    rows.owner(
        f"INSERT INTO runtime.deletion_controls(deletion_id,user_id) VALUES ('{uuid.uuid7()}','{rows.user}')"
    )
    rows.actor(rows.running_sql(), role="worker")
    success, revision = rows.success_sql()
    rows.actor(success + ";" + rows.ingestion_sql(revision), role="worker")
    rows.actor(
        f"""
        INSERT INTO runtime.model_run_attempts(attempt_id,user_id,run_id,attempt_number,
            execution_generation,execution_token,provider_config_id) VALUES
            ('{uuid.uuid7()}','{rows.user}','{rows.run}',1,1,'{rows.token}','synthetic');
        INSERT INTO runtime.outbox_events(event_id,user_id,event_type,event_version,payload)
            VALUES ('{uuid.uuid7()}','{rows.user}','synthetic',1,'{{}}');
        INSERT INTO runtime.context_assembly_records(context_id,user_id,run_id,policy_version,
            model_policy_version,estimated_input_tokens,reserved_output_tokens,budget_mode)
            VALUES ('{uuid.uuid7()}','{rows.user}','{rows.run}','synthetic','synthetic',1,1,'synthetic')
    """,
        role="worker",
    )
    for table in RUNTIME_TABLES:
        assert (
            int(
                rows.actor(
                    f"SELECT count(*) FROM runtime.{table}", role=role
                ).stdout.strip()
            )
            >= 1
        )
        assert (
            other.actor(
                f"SELECT count(*) FROM runtime.{table} WHERE user_id='{rows.user}'",
                role=role,
            ).stdout.strip()
            == "0"
        )
        assert (
            rows.database.sql(
                f"BEGIN; SELECT count(*) FROM runtime.{table}; COMMIT", f"mimir_{role}"
            ).stdout.strip()
            == "0"
        )
        assert (
            rows.database.sql(
                f"BEGIN; SET LOCAL row_security=off; SELECT * FROM runtime.{table}; COMMIT",
                f"mimir_{role}",
                check=False,
            ).returncode
            != 0
        )
    # Same-user actor with a foreign user's run/job references is rejected too.
    assert (
        rows.actor(
            rows.operation_sql(key="foreign-key", run=other.run), check=False
        ).returncode
        != 0
    )
    assert (
        rows.actor(
            rows.ingestion_sql(revision, job=other.job), role="worker", check=False
        ).returncode
        != 0
    )
    forged = rows.job_sql(str(uuid.uuid7())).replace(rows.user, other.user)
    assert rows.actor(forged, role=role, check=False).returncode != 0
    assert rows.database.sql(
        f"BEGIN; SET LOCAL app.current_user_id='{rows.user}'; SELECT count(*) FROM runtime.jobs; COMMIT; SELECT count(*) FROM runtime.jobs",
        f"mimir_{role}",
    ).stdout.splitlines() == ["1", "0"]


@pytest.mark.parametrize("role", ("api", "worker", "auth", "maintenance"))
def test_t07_least_privilege_and_no_unrestricted_purge(runtime_rows, role):
    rows = runtime_rows
    for table in RUNTIME_TABLES:
        for operation in (
            f"DELETE FROM runtime.{table}",
            f"TRUNCATE runtime.{table}",
            f"ALTER TABLE runtime.{table} DISABLE ROW LEVEL SECURITY",
        ):
            assert rows.actor(operation, role=role, check=False).returncode != 0
    if role in ("auth", "maintenance"):
        for table in RUNTIME_TABLES:
            assert (
                rows.actor(
                    f"SELECT * FROM runtime.{table}", role=role, check=False
                ).returncode
                != 0
            )
    if role == "api":
        assert rows.actor(rows.running_sql(), check=False).returncode != 0
    assert (
        rows.actor(
            f"INSERT INTO runtime.deletion_controls(deletion_id,user_id) VALUES ('{uuid.uuid7()}','{rows.user}')",
            role=role,
            check=False,
        ).returncode
        != 0
    )
    for routine in (
        "guard_run",
        "guard_job",
        "guard_attempt",
        "guard_operation",
        "require_ingestion_source",
    ):
        assert (
            rows.actor(f"SELECT runtime.{routine}()", role=role, check=False).returncode
            != 0
        )


def test_t07_standalone_expiry_preserves_ledger_identity_and_fails_closed(runtime_rows):
    rows = runtime_rows
    run = str(uuid.uuid7())
    rows.actor(
        rows.run_sql(
            run,
            "standalone",
            ",created_at,input_text",
            ",CURRENT_TIMESTAMP-interval '9 days','synthetic prompt'",
        )
    )
    rows.actor(rows.operation_sql(run=run, kind="standalone_submit"))
    rows.actor(rows.running_sql(run), role="worker")
    rows.actor(
        f"""
        UPDATE runtime.model_runs SET status='completed',completed_at=CURRENT_TIMESTAMP-interval '8 days',
            result_expires_at=CURRENT_TIMESTAMP-interval '1 day',final_text='synthetic result',
            execution_token=NULL,lease_expires_at=NULL WHERE run_id='{run}'
    """,
        role="worker",
    )
    purge = f"""
        UPDATE runtime.model_runs SET artifacts_purged_at=CURRENT_TIMESTAMP,
            input_text=NULL,checkpoint_text='',checkpoint_sequence=0,
            final_text=NULL WHERE run_id='{run}'
    """
    assert rows.actor(purge, role="worker", check=False).returncode != 0
    assert (
        rows.owner(purge.replace("input_text=NULL,", ""), check=False).returncode != 0
    )
    rows.owner(purge)
    assert (
        rows.actor(
            f"SELECT run_id,status,final_text IS NULL,input_text IS NULL FROM runtime.model_runs WHERE run_id='{run}'"
        ).stdout.strip()
        == f"{run}|completed|t|t"
    )
    assert (
        rows.actor(
            f"SELECT run_id FROM runtime.operation_ledger WHERE user_id='{rows.user}'"
        ).stdout.strip()
        == run
    )
    assert (
        rows.owner(
            f"UPDATE runtime.model_runs SET final_text='resurrected' WHERE run_id='{run}'",
            check=False,
        ).returncode
        != 0
    )


def test_t07_operation_evidence_outlives_owned_source_deletion(runtime_rows):
    rows = runtime_rows
    run = str(uuid.uuid7())
    rows.actor(rows.run_sql(run, "standalone"))
    rows.actor(rows.operation_sql(run=run, kind="standalone_submit"))
    # Privileged storage probe only. No application purge is implemented here.
    rows.owner(f"DELETE FROM runtime.model_runs WHERE run_id='{run}'")
    assert (
        rows.actor(
            f"SELECT run_id FROM runtime.operation_ledger WHERE user_id='{rows.user}'"
        ).stdout.strip()
        == run
    )
    assert (
        rows.actor(
            rows.operation_sql(key="invented-key", run=run, kind="standalone_submit"),
            check=False,
        ).returncode
        != 0
    )


@pytest.mark.parametrize("kind", ("conversation_create", "branch_create"))
def test_t07_created_resource_operation_identity_survives_archive_delete(
    runtime_rows, kind
):
    rows = BranchRows(runtime_rows.database)
    rows.seed()
    conversation = (
        rows.conversation
        if kind == "conversation_create"
        else rows.create_branch(mode="replace_message")
    )
    sql = f"""
        INSERT INTO runtime.operation_ledger(user_id,operation_type,idempotency_key,
            request_fingerprint,conversation_id,conversation_version,retained_until,tombstone_until)
            VALUES ('{rows.user}','{kind}','synthetic-key',sha256('synthetic'::bytea),
                '{conversation}',1,CURRENT_TIMESTAMP+interval '720 hours',CURRENT_TIMESTAMP+interval '1440 hours')
    """
    rows.actor(sql)
    if kind == "conversation_create":
        rows.owner(
            f"DELETE FROM archive.message_revisions WHERE user_id='{rows.user}'; DELETE FROM archive.messages WHERE user_id='{rows.user}'"
        )
    rows.owner(
        f"DELETE FROM archive.conversations WHERE conversation_id='{conversation}'"
    )
    assert (
        rows.actor(
            f"SELECT conversation_id FROM runtime.operation_ledger WHERE user_id='{rows.user}'"
        ).stdout.strip()
        == conversation
    )
    assert (
        rows.actor(sql.replace("synthetic-key", "invented-key"), check=False).returncode
        != 0
    )


def test_t07_memory_ingestion_serial_per_owner_cross_owner_parallel(runtime_rows):
    rows = runtime_rows
    rows.actor(rows.job_sql(str(uuid.uuid7())))
    barrier = threading.Barrier(2)

    def claim():
        barrier.wait(timeout=15)
        return rows.actor(rows.claim_sql(str(uuid.uuid4())), role="worker", check=False)

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results = [
            future.result() for future in [pool.submit(claim), pool.submit(claim)]
        ]
    assert sorted(result.returncode == 0 for result in results) == [False, True]
    assert "unique constraint" in next(
        result.stderr for result in results if result.returncode
    )
    other = RuntimeRows(rows.database)
    other.seed()
    other.actor(other.job_sql())
    assert other.actor(other.claim_sql(), role="worker").stdout.strip() == other.job


def test_t07_stale_executor_token_and_terminal_race(runtime_rows):
    rows = runtime_rows
    rows.actor(rows.running_sql(), role="worker")
    replacement = str(uuid.uuid4())
    rows.actor(rows.running_sql(token=replacement, generation=2), role="worker")
    assert (
        rows.actor(
            f"""
        UPDATE runtime.model_runs SET checkpoint_text='stale',checkpoint_sequence=1
            WHERE run_id='{rows.run}' AND status='running' AND execution_token='{rows.token}'
                AND execution_generation=1 RETURNING run_id
    """,
            role="worker",
        ).stdout.strip()
        == ""
    )
    barrier = threading.Barrier(2)

    def finish(status):
        barrier.wait(timeout=15)
        return rows.actor(
            f"""
            UPDATE runtime.model_runs SET status='{status}',completed_at=CURRENT_TIMESTAMP,
                execution_token=NULL,lease_expires_at=NULL
                WHERE run_id='{rows.run}' AND status='running'
                    AND execution_token='{replacement}' AND execution_generation=2 RETURNING status
        """,
            role="worker",
        ).stdout.strip()

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results = [
            future.result()
            for future in [
                pool.submit(finish, "failed"),
                pool.submit(finish, "cancelled"),
            ]
        ]
    assert results.count("") == 1
    assert (set(results) - {""}) <= {"failed", "cancelled"}


def test_t07_standalone_final_utf8_limit(runtime_rows):
    rows = runtime_rows
    run = str(uuid.uuid7())
    rows.actor(rows.run_sql(run, "standalone"))
    rows.actor(rows.running_sql(run), role="worker")
    finish = f"""
        UPDATE runtime.model_runs SET status='completed',completed_at=CURRENT_TIMESTAMP,
            execution_token=NULL,lease_expires_at=NULL,final_text=repeat('é',{{count}}),
            result_expires_at=CURRENT_TIMESTAMP+interval '168 hours' WHERE run_id='{run}'
    """
    assert (
        rows.actor(finish.format(count=524289), role="worker", check=False).returncode
        != 0
    )
    rows.actor(finish.format(count=524288), role="worker")
    assert (
        rows.actor(
            f"SELECT octet_length(convert_to(final_text,'UTF8')) FROM runtime.model_runs WHERE run_id='{run}'"
        ).stdout.strip()
        == "1048576"
    )


def test_t07_unresolved_operation_evidence_survives_cleanup_boundary(runtime_rows):
    rows = runtime_rows
    # Probe the future cleanup predicate; no deletion/cleanup worker is installed.
    sql = rows.operation_sql().replace(
        "retained_until,tombstone_until", "accepted_at,retained_until,tombstone_until"
    )
    sql = sql.replace(
        "CURRENT_TIMESTAMP+interval '720 hours'",
        "CURRENT_TIMESTAMP-interval '61 days',CURRENT_TIMESTAMP-interval '31 days'",
    )
    sql = sql.replace(
        "CURRENT_TIMESTAMP+interval '1440 hours'", "CURRENT_TIMESTAMP-interval '1 day'"
    )
    rows.actor(sql)
    eligible = f"SELECT count(*) FROM runtime.operation_ledger WHERE user_id='{rows.user}' AND resolved_at IS NOT NULL AND tombstone_until<CURRENT_TIMESTAMP"
    assert rows.actor(eligible).stdout.strip() == "0"
    rows.actor(
        f"UPDATE runtime.operation_ledger SET status='cancelled',resolved_at=CURRENT_TIMESTAMP WHERE user_id='{rows.user}'",
        role="worker",
    )
    assert rows.actor(eligible).stdout.strip() == "1"
    assert (
        rows.actor(
            f"UPDATE runtime.operation_ledger SET status='accepted',resolved_at=NULL WHERE user_id='{rows.user}'",
            role="worker",
            check=False,
        ).returncode
        != 0
    )


def test_t07_deletion_control_metadata_requires_fence_and_verified_state_sequence(
    runtime_rows,
):
    rows = runtime_rows
    deletion = str(uuid.uuid7())
    rows.owner(
        f"INSERT INTO runtime.deletion_controls(deletion_id,user_id) VALUES ('{deletion}','{rows.user}')"
    )
    update = f"UPDATE runtime.deletion_controls SET {{assignment}} WHERE deletion_id='{deletion}'"
    assert (
        rows.owner(update.format(assignment="status='purging'"), check=False).returncode
        != 0
    )
    assert (
        rows.owner(update.format(assignment="status='fenced'"), check=False).returncode
        != 0
    )
    rows.owner(
        update.format(
            assignment=f"status='fenced',fence_token='{uuid.uuid4()}',fenced_at=CURRENT_TIMESTAMP,journal_reference='synthetic-journal-reference'"
        )
    )
    assert (
        rows.owner(
            update.format(assignment=f"fence_token='{uuid.uuid4()}'"), check=False
        ).returncode
        != 0
    )
    rows.owner(update.format(assignment="status='purging'"))
    rows.owner(update.format(assignment="status='verification_required'"))
    rows.owner(
        update.format(assignment="status='complete',completed_at=CURRENT_TIMESTAMP")
    )
    assert (
        rows.owner(
            update.format(assignment="status='purging',completed_at=NULL"), check=False
        ).returncode
        != 0
    )


# T08 uses the actual services/SQLAlchemy adapters against the private test DB.
# Linux Docker bridge IPs are reachable from this test host; no published DB port
# or production topology change is necessary. CI's real-engine gate is Linux.
V006 = "V006__restricted_auth_operations.sql"


@pytest.fixture(scope="module")
def session_database(tmp_path_factory):
    stack = DatabaseStack(
        tmp_path_factory.mktemp("session-database"), through_version=6
    )
    try:
        stack.start()
        stack.migrate()
        yield stack
    finally:
        stack.cleanup()


class SessionServices:
    def __init__(self, stack):
        self.stack = stack
        info = json.loads(stack.compose("ps", "--format", "json").stdout)
        # Compose emits one JSON object for the sole long-running service.
        if isinstance(info, list):
            info = info[0]
        container = json.loads(stack.docker("inspect", info["ID"]).stdout)[0]
        networks = container["NetworkSettings"]["Networks"]
        self.host = next(iter(networks.values()))["IPAddress"]
        self.auth_database = self.database("mimir_auth")
        self.maintenance_database = self.database("mimir_maintenance")
        self.repository = PostgresAuthRepository(self.auth_database)
        self.passwords = PasswordService()
        self.tokens = SessionTokens()
        self.auth = AuthService(
            self.repository, self.passwords, self.tokens, SystemClock()
        )
        self.admin = ProvisioningService(
            PostgresProvisioningRepository(self.maintenance_database), self.passwords
        )
        self.username = f"synthetic_t08_{uuid.uuid7()}"
        self.password = "synthetic T08 test password"
        self.user = None

    def database(self, role):
        return AuthDatabase(
            URL.create(
                "postgresql+psycopg",
                username=role,
                password=self.stack.passwords[role].read_text().strip(),
                host=self.host,
                database="mimir",
            )
        )

    async def seed(self):
        self.user = await self.admin.provision(self.username, self.password)

    async def login(self):
        return await self.auth.login(self.username, self.password, ClientType.CLI)

    async def close(self):
        await self.auth_database.close()
        await self.maintenance_database.close()

    def seed_session(
        self, *, created="-1 day", used="-1 day", idle="+1 day", absolute="+89 days"
    ):
        token = self.tokens.generate()
        key = self.tokens.digest(token).hex()
        self.stack.sql(f"""
            INSERT INTO auth.sessions(token_hash,user_id,identity_id,client_type,
                created_at,last_used_at,expires_at,absolute_expires_at)
            SELECT decode('{key}','hex'),user_id,identity_id,'cli',
                now()+interval '{created}',now()+interval '{used}',
                now()+interval '{idle}',now()+interval '{absolute}'
            FROM auth.identities WHERE user_id='{self.user}'
        """)
        return token

    async def wait_for_auth_lock(self, minimum=1):
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            count = int(
                self.stack.sql("""
                SELECT count(*) FROM pg_stat_activity
                WHERE usename='mimir_auth' AND wait_event_type='Lock'
            """).stdout.strip()
            )
            if count >= minimum:
                return
            await asyncio.sleep(0.02)
        raise AssertionError("Auth callers did not reach the account lock")


@pytest_asyncio.fixture
async def session_services(session_database):
    services = SessionServices(session_database)
    try:
        await services.seed()
        yield services
    finally:
        await services.close()


def test_t08_fresh_repeat_restart_validate_and_routine_catalog(session_database):
    database = session_database
    sql = "SELECT version,checksum,success FROM public.flyway_schema_history ORDER BY installed_rank"
    before = database.sql(sql).stdout
    assert [line.split("|")[0] for line in before.splitlines()] == [
        "001",
        "002",
        "003",
        "004",
        "005",
        "006",
    ]
    database.migrate()
    database.flyway("validate")
    database.compose("restart", "postgres")
    database.compose("up", "-d", "--wait", "postgres")
    database.flyway("validate")
    assert database.sql(sql).stdout == before
    assert (
        database.sql("""
        SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
        WHERE (n.nspname,c.relname) IN
            (('archive','users'),('auth','identities'),('auth','sessions'))
            AND c.relrowsecurity AND c.relforcerowsecurity
            AND pg_get_userbyid(c.relowner)='mimir_owner'
    """).stdout.strip()
        == "3"
    )
    assert (
        database.sql("""
        SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
        WHERE n.nspname='auth' AND p.proname IN
            ('provision_user','disable_account','issue_session','renew_session','revoke_session')
            AND p.prosecdef AND pg_get_userbyid(p.proowner)='mimir_owner'
            AND p.proconfig @> ARRAY['search_path=pg_catalog, pg_temp','row_security=on']
            AND NOT EXISTS (SELECT FROM aclexplode(p.proacl) a WHERE a.grantee=0)
    """).stdout.strip()
        == "5"
    )


def test_t08_v005_upgrade_failure_rollback_recovery_and_drift(tmp_path):
    database = DatabaseStack(tmp_path, through_version=5)
    try:
        database.start()
        database.migrate()
        rows = RuntimeRows(database)
        rows.seed()
        rows.actor(rows.run_sql())
        legacy = AuthRows(database)
        legacy.seed()
        legacy_sql = f"SELECT user_id,identity_id,absolute_expires_at FROM auth.sessions WHERE token_hash=decode('{legacy.hash}','hex')"
        legacy_before = database.sql(legacy_sql).stdout
        history_sql = "SELECT version,checksum FROM public.flyway_schema_history ORDER BY installed_rank"
        before = database.sql(history_sql).stdout
        candidate = database.migrations / V006
        original = (ROOT / "backend/migrations" / V006).read_bytes()
        candidate.write_bytes(original + b"\nSELECT 1/0;\n")
        assert database.flyway("migrate", check=False).returncode != 0
        assert database.sql(history_sql).stdout == before
        assert (
            database.sql(
                "SELECT to_regprocedure('auth.renew_session(bytea)') IS NULL"
            ).stdout.strip()
            == "t"
        )
        assert (
            database.sql(
                "SELECT count(*) FROM pg_proc WHERE proname='provision_user'"
            ).stdout.strip()
            == "0"
        )
        candidate.write_bytes(original)
        database.flyway("migrate")
        database.flyway("validate")
        assert database.sql(history_sql + " LIMIT 5").stdout == before
        assert database.sql(legacy_sql).stdout == legacy_before
        assert (
            database.sql(
                f"SELECT user_id FROM auth.renew_session(decode('{legacy.hash}','hex'))",
                "mimir_auth",
            ).stdout.strip()
            == legacy.user
        )
        assert (
            rows.actor(
                f"SELECT status FROM runtime.model_runs WHERE run_id='{rows.run}'"
            ).stdout.strip()
            == "pending"
        )
        try:
            candidate.write_bytes(original + b"\nSELECT 12345;\n")
            failed = database.flyway("validate", check=False)
            assert (
                failed.returncode != 0
                and "checksum" in (failed.stdout + failed.stderr).lower()
            )
            assert database.flyway("migrate", check=False).returncode != 0
        finally:
            candidate.write_bytes(original)
        database.flyway("validate")
    finally:
        database.cleanup()


@pytest.mark.asyncio
async def test_t08_provision_login_hash_only_exact_case_injection_and_rejection(
    session_services, caplog
):
    services = session_services
    assert services.user.version == 7
    issued = await services.login()
    assert issued.session.user_id == services.user
    key = services.tokens.digest(issued.token)
    row = services.stack.sql(f"""
        SELECT octet_length(token_hash),expires_at-s.created_at,absolute_expires_at-s.created_at,
            password_hash LIKE '$argon2id$v=19$%'
        FROM auth.sessions s JOIN auth.identities USING (user_id,identity_id)
        WHERE token_hash=decode('{key.hex()}','hex')
    """).stdout.strip()
    assert row == "32|30 days|90 days|t"
    assert issued.token not in repr(issued) and issued.token not in caplog.text
    # No normalization, and SQLAlchemy bind parameters preserve hostile-looking text.
    other_name = services.username.upper() + "'); SELECT 1; --"
    other = await services.admin.provision(other_name, services.password)
    assert other != services.user
    await services.auth.login(other_name, services.password, ClientType.WEB)
    with pytest.raises(AccountAlreadyExists):
        await services.admin.provision(services.username, services.password)
    assert (
        services.stack.sql(
            f"SELECT count(*) FROM archive.users WHERE user_id='{services.user}'"
        ).stdout.strip()
        == "1"
    )
    for username, password in (
        (services.username.upper(), services.password),
        (services.username, "wrong synthetic password"),
        ("unknown synthetic username", services.password),
    ):
        with pytest.raises(AuthenticationRejected):
            await services.auth.login(username, password, ClientType.CLI)
    assert (
        services.stack.sql(
            f"SELECT count(*) FROM auth.sessions WHERE user_id='{services.user}'"
        ).stdout.strip()
        == "1"
    )
    identity = await services.repository.lookup_identity(services.username)
    assert identity is not None
    assert not await services.repository.issue_session(
        replace(identity, password_hash="stale synthetic verifier"),
        services.tokens.digest(services.tokens.generate()),
        ClientType.CLI,
    )


@pytest.mark.asyncio
async def test_t08_competing_provision_is_atomic_without_orphan_accounts(
    session_services,
):
    services = session_services
    before = services.stack.sql("SELECT count(*) FROM archive.users").stdout
    username = f"synthetic_duplicate_{uuid.uuid7()}"
    results = await asyncio.gather(
        services.admin.provision(username, services.password),
        services.admin.provision(username, services.password),
        return_exceptions=True,
    )
    assert sum(isinstance(value, uuid.UUID) for value in results) == 1
    assert sum(isinstance(value, AccountAlreadyExists) for value in results) == 1
    assert (
        int(services.stack.sql("SELECT count(*) FROM archive.users").stdout)
        == int(before) + 1
    )


@pytest.mark.asyncio
async def test_t08_concurrent_renewal_keeps_token_and_monotonic_lifetime(
    session_services,
):
    services = session_services
    token = services.seed_session(
        created="-20 days", used="-2 days", idle="+10 days", absolute="+70 days"
    )
    first, second = await asyncio.gather(
        services.auth.authenticate(token), services.auth.authenticate(token)
    )
    assert first.user_id == second.user_id == services.user
    assert max(first.expires_at, second.expires_at) > datetime.now(UTC) + timedelta(
        days=29
    )
    assert first.absolute_expires_at == second.absolute_expires_at
    assert (
        services.stack.sql(
            f"SELECT count(*) FROM auth.sessions WHERE user_id='{services.user}'"
        ).stdout.strip()
        == "1"
    )
    identity = await services.repository.lookup_identity(services.username)
    assert identity is not None
    # A separate session remains valid when the first session logs out.
    other = await services.login()
    await services.auth.logout(token)
    await services.auth.logout(token)
    with pytest.raises(AuthenticationRejected):
        await services.auth.authenticate(token)
    assert (await services.auth.authenticate(other.token)).user_id == services.user


@pytest.mark.asyncio
async def test_t08_expiry_cap_and_never_reactivate_expired_or_revoked(session_services):
    services = session_services
    capped = services.seed_session(
        created="-89 days", used="-1 day", idle="+12 hours", absolute="+1 day"
    )
    renewed = await services.auth.authenticate(capped)
    assert renewed.expires_at == renewed.absolute_expires_at
    for kwargs in (
        {"idle": "0 seconds"},
        {"idle": "-1 hour", "absolute": "0 seconds"},
    ):
        token = services.seed_session(**kwargs)
        key = services.tokens.digest(token)
        before = await services.repository.lookup_session(key)
        assert before is not None
        with pytest.raises(AuthenticationRejected):
            await services.auth.authenticate(token)
        assert await services.repository.renew_session(key) is None
        assert await services.repository.lookup_session(key) == before
    await services.auth.logout(capped)
    assert (
        await services.repository.renew_session(services.tokens.digest(capped)) is None
    )
    await services.auth.logout(services.tokens.generate())


@pytest.mark.asyncio
async def test_t08_disable_wins_waiting_issuance_and_renewal_races(session_services):
    services = session_services
    issued = await services.login()
    second = await services.login()
    other_name = services.username + "_other_owner"
    other_owner = await services.admin.provision(other_name, services.password)
    other = await services.auth.login(other_name, services.password, ClientType.WEB)
    # The real disable operation holds the account lock until commit. Other
    # connections see the old state for lookup, then block at their final check.
    async with services.maintenance_database.engine.begin() as connection:
        await connection.execute(
            text("SELECT auth.disable_account(:user)"), {"user": services.user}
        )
        login = asyncio.create_task(services.login())
        renewal = asyncio.create_task(services.auth.authenticate(issued.token))
        await services.wait_for_auth_lock(minimum=2)
    results = await asyncio.gather(login, renewal, return_exceptions=True)
    assert all(isinstance(result, AuthenticationRejected) for result in results)
    assert (
        services.stack.sql(
            f"SELECT count(*) FROM auth.sessions WHERE user_id='{services.user}' AND revoked_at IS NULL"
        ).stdout.strip()
        == "0"
    )
    assert await services.admin.disable(services.user)
    assert not await services.admin.disable(uuid.uuid7())
    with pytest.raises(AuthenticationRejected):
        await services.auth.authenticate(second.token)
    assert (await services.auth.authenticate(other.token)).user_id == other_owner
    with pytest.raises(AuthenticationRejected):
        await services.login()


@pytest.mark.asyncio
async def test_t08_revocation_wins_waiting_renewal(session_services):
    services = session_services
    issued = await services.login()
    async with services.auth_database.engine.begin() as connection:
        await connection.execute(
            text("SELECT auth.revoke_session(:hash)"),
            {"hash": services.tokens.digest(issued.token)},
        )
        renewal = asyncio.create_task(services.auth.authenticate(issued.token))
        await services.wait_for_auth_lock()
    with pytest.raises(AuthenticationRejected):
        await renewal


@pytest.mark.asyncio
async def test_t08_routines_restore_actor_on_pooled_commit_rollback_and_hostile_settings(
    session_services,
):
    services = session_services
    issued = await services.login()
    key = services.tokens.digest(issued.token)
    for end in ("commit", "rollback"):
        async with services.auth_database.engine.connect() as connection:
            transaction = await connection.begin()
            await connection.execute(
                text("SET LOCAL app.current_user_id='malformed-untrusted-context'")
            )
            await connection.execute(text("SET LOCAL row_security=off"))
            await connection.execute(text("SET LOCAL search_path=pg_temp"))
            await connection.execute(text("SET LOCAL timezone='America/New_York'"))
            row = (
                (
                    await connection.execute(
                        text("SELECT * FROM auth.renew_session(:hash)"), {"hash": key}
                    )
                )
                .mappings()
                .one()
            )
            assert row["user_id"] == services.user
            assert (
                await connection.execute(
                    text("SELECT current_setting('app.current_user_id')")
                )
            ).scalar_one() == "malformed-untrusted-context"
            await getattr(transaction, end)()
            context = (
                await connection.execute(
                    text("SELECT current_setting('app.current_user_id',true)")
                )
            ).scalar_one()
            assert context in ("", None)
    # Provision/disable also restore administrator context instead of leaking the
    # selected account to the next operation on the same pooled connection.
    async with services.maintenance_database.engine.begin() as connection:
        await connection.execute(
            text("SET LOCAL app.current_user_id='previous-admin-context'")
        )
        await connection.execute(
            text("SELECT auth.disable_account(:user)"), {"user": services.user}
        )
        assert (
            await connection.execute(
                text("SELECT current_setting('app.current_user_id')")
            )
        ).scalar_one() == "previous-admin-context"


@pytest.mark.parametrize("role", RUNTIME)
def test_t08_actual_role_least_privilege_and_execution_allowlist(
    session_database, role
):
    database = session_database
    for table in ("auth.identities", "auth.sessions"):
        for operation in ("SELECT * FROM", "DELETE FROM", "UPDATE"):
            sql = f"{operation} {table}"
            if operation == "UPDATE":
                sql += " SET user_id=user_id"
            result = database.sql(sql, f"mimir_{role}", check=False)
            assert result.returncode != 0 and "permission denied" in result.stderr
        assert (
            database.sql(
                f"INSERT INTO {table} DEFAULT VALUES", f"mimir_{role}", check=False
            ).returncode
            != 0
        )
    result = database.sql(
        "UPDATE archive.users SET status='active'", f"mimir_{role}", check=False
    )
    assert result.returncode != 0 and "permission denied" in result.stderr
    for name, arguments, allowed in (
        ("provision_user", "NULL,NULL,NULL,NULL,NULL", "maintenance"),
        ("disable_account", f"'{uuid.uuid7()}'::uuid", "maintenance"),
        ("issue_session", "NULL,NULL,NULL,NULL", "auth"),
        ("renew_session", "NULL::bytea", "auth"),
        ("revoke_session", "NULL::bytea", "auth"),
    ):
        if role == allowed:
            continue
        result = database.sql(
            f"SELECT auth.{name}({arguments})", f"mimir_{role}", check=False
        )
        assert result.returncode != 0 and "permission denied" in result.stderr
    assert (
        database.sql(
            f"SELECT rolsuper,rolbypassrls,pg_has_role('mimir_{role}','mimir_owner','SET') FROM pg_roles WHERE rolname='mimir_{role}'"
        ).stdout.strip()
        == "f|f|f"
    )


@pytest.mark.asyncio
async def test_t08_malformed_parameters_storage_failure_and_transaction_recovery(
    session_services,
):
    services = session_services
    # No successful principal is returned if persistence fails; the next pooled
    # operation must start cleanly after the failed transaction rolls back.
    identity = await services.repository.lookup_identity(services.username)
    assert identity is not None
    with pytest.raises(AuthStorageError):
        await services.repository.issue_session(identity, b"short", ClientType.CLI)
    assert await services.login()
    with pytest.raises(AuthStorageError):
        await PostgresProvisioningRepository(services.auth_database).disable(
            services.user
        )
    assert await services.login()


@pytest.mark.asyncio
async def test_t08_expiration_while_waiting_for_lock_cannot_renew(session_services):
    services = session_services
    token = services.seed_session(idle="+3 seconds")
    key = services.tokens.digest(token)
    original = await services.repository.lookup_session(key)
    assert original is not None
    # Privileged connection is confined to this uniquely labelled disposable DB.
    engine = create_async_engine(
        URL.create(
            "postgresql+psycopg",
            username="postgres",
            host=services.host,
            password=services.stack.passwords["postgres_bootstrap"].read_text().strip(),
            database="mimir",
        ),
        hide_parameters=True,
    )
    task = None
    try:
        async with engine.begin() as connection:
            await connection.execute(
                text("SELECT FROM archive.users WHERE user_id=:user FOR UPDATE"),
                {"user": services.user},
            )
            task = asyncio.create_task(services.auth.authenticate(token))
            await services.wait_for_auth_lock()
            await asyncio.sleep(
                max(0, (original.expires_at - datetime.now(UTC)).total_seconds()) + 0.02
            )
        with pytest.raises(AuthenticationRejected):
            await task
        assert await services.repository.lookup_session(key) == original
    finally:
        if task is not None and not task.done():
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task
        await engine.dispose()


@pytest.mark.asyncio
async def test_t08_local_admin_command_real_create_disable(session_services, capsys):
    services = session_services
    command = MaintenanceCommand()
    common = [
        "--host",
        services.host,
        "--credential-file",
        str(services.stack.passwords["mimir_maintenance"]),
    ]
    username = f"synthetic_command_{uuid.uuid7()}"
    args = command.parser().parse_args([*common, "create-user", "--username", username])
    with patch(
        "mimir_backend.provision.getpass.getpass", return_value=services.password
    ):
        assert await command.run(args) == 0
    identity = await services.repository.lookup_identity(username)
    assert identity is not None
    issued = await services.auth.login(username, services.password, ClientType.CLI)
    args = command.parser().parse_args(
        [*common, "disable-user", "--user-id", str(identity.user_id)]
    )
    assert await command.run(args) == 0
    with pytest.raises(AuthenticationRejected):
        await services.auth.authenticate(issued.token)
    output = capsys.readouterr()
    assert services.password not in output.out + output.err
    assert issued.token not in output.out + output.err


V007 = "V007__session_profile_username.sql"


def test_t09_upgrade_profile_lookup_and_rollback(tmp_path):
    database = DatabaseStack(tmp_path, through_version=6)
    try:
        database.start()
        database.migrate()
        owner = AuthRows(database)
        other = AuthRows(database)
        owner.seed()
        other.seed()
        original = (ROOT / "backend/migrations" / V007).read_bytes()
        candidate = database.migrations / V007
        candidate.write_bytes(original + b"\nSELECT 1/0;\n")
        assert database.flyway("migrate", check=False).returncode != 0
        assert (
            database.sql(
                "SELECT to_regprocedure('archive.session_username(uuid)') IS NULL"
            ).stdout.strip()
            == "t"
        )
        candidate.write_bytes(original)
        database.flyway("migrate")
        database.flyway("validate")
        lookup = f"SELECT archive.session_username('{owner.identity}')"
        assert database.sql(lookup, "mimir_api").stdout.strip() == ""
        assert (
            database.sql(
                f"BEGIN; SET LOCAL app.current_user_id='{owner.user}'; {lookup}; COMMIT",
                "mimir_api",
            ).stdout.strip()
            == owner.username
        )
        assert (
            database.sql(
                f"BEGIN; SET LOCAL app.current_user_id='{other.user}'; {lookup}; COMMIT",
                "mimir_api",
            ).stdout.strip()
            == ""
        )
        assert (
            database.sql(
                "SELECT username FROM auth.identities", "mimir_api", check=False
            ).returncode
            != 0
        )
        for role in ("mimir_worker", "mimir_auth", "mimir_maintenance"):
            assert database.sql(lookup, role, check=False).returncode != 0
        assert (
            database.sql(
                f"BEGIN; SET LOCAL app.current_user_id='{owner.user}'; "
                f"SET LOCAL row_security=off; SELECT user_id FROM archive.users; COMMIT",
                "mimir_api",
                check=False,
            ).returncode
            != 0
        )
    finally:
        database.cleanup()


@pytest.mark.asyncio
async def test_t09_http_real_roles_renewal_profile_logout(tmp_path):
    database = DatabaseStack(tmp_path, through_version=7)
    try:
        database.start()
        database.migrate()
        database.flyway("validate")
        services = SessionServices(database)
        try:
            await services.seed()
            second = await services.admin.provision(
                "other", services.password, "private"
            )
            auth_url = services.auth_database.engine.url
            app = create_app(
                auth_url=auth_url,
                api_url=auth_url.set(
                    username="mimir_api",
                    password=database.passwords["mimir_api"].read_text().strip(),
                ),
                cli_authority="127.0.0.1:8000",
                default_model_config_id="synthetic-t12-model",
                enabled_model_config_ids=frozenset(
                    {"synthetic-t12-model", "synthetic-override"}
                ),
                browser_origin="https://browser.invalid",
            )
            transport = httpx.ASGITransport(app=app)
            async with (
                app.router.lifespan_context(app),
                httpx.AsyncClient(
                    base_url="http://127.0.0.1:8000/api/v1/",
                    transport=transport,
                ) as cli,
                httpx.AsyncClient(
                    base_url="https://browser.invalid/api/v1/", transport=transport
                ) as web,
            ):
                login = {"username": services.username, "password": services.password}
                browser = {"Origin": "https://browser.invalid", "X-Mimir-CSRF": "1"}
                issued = await cli.post(
                    "auth/login", json={**login, "client_type": "cli"}
                )
                assert issued.status_code == 201
                assert issued.headers["cache-control"] == "no-store"
                assert "set-cookie" not in issued.headers
                token = issued.json()["access_token"]
                bearer = {"Authorization": f"Bearer {token}"}
                issued_web = await web.post(
                    "auth/login", json={**login, "client_type": "web"}, headers=browser
                )
                assert issued_web.status_code == 201
                assert set(issued_web.json()) == {"session"}
                cookie = issued_web.headers["set-cookie"].lower()
                assert all(
                    attr in cookie
                    for attr in [
                        "httponly",
                        "secure",
                        "samesite=strict",
                        "path=/",
                        "max-age=",
                    ]
                )
                assert "domain=" not in cookie
                assert (await cli.get("users/me")).status_code == 401
                old = services.seed_session()
                old_header = {"Authorization": f"Bearer {old}"}
                reads = await asyncio.gather(
                    *(cli.get("auth/session", headers=old_header) for _ in range(4))
                )
                for res in reads:
                    assert res.status_code == 200
                    metadata = res.json()
                    assert set(metadata) == {
                        "user_id",
                        "client_type",
                        "expires_at",
                        "absolute_expires_at",
                    }
                    assert datetime.fromisoformat(
                        metadata["expires_at"]
                    ) > datetime.now(UTC) + timedelta(days=29)
                profile = {
                    "user_id": str(services.user),
                    "username": services.username,
                    "display_name": None,
                }
                assert (await web.get("users/me")).json() == profile
                assert (await cli.get("users/me", headers=bearer)).json() == profile
                session_state_sql = (
                    "SELECT client_type,last_used_at,expires_at,revoked_at "
                    f"FROM auth.sessions WHERE user_id='{services.user}' "
                    "ORDER BY client_type,created_at"
                )
                session_state = database.sql(session_state_sql).stdout
                rejected = [
                    await web.patch("users/me", json={"display_name": "wrong"}),
                    await web.patch(
                        "users/me",
                        json={"display_name": "wrong"},
                        headers={**browser, "Origin": "https://other.invalid"},
                    ),
                    await web.patch(
                        "users/me",
                        json={"display_name": "wrong"},
                        headers={**browser, "Host": "untrusted.invalid"},
                    ),
                ]
                for response in rejected:
                    assert response.status_code == 403
                    assert response.json()["error"]["code"] == "forbidden"
                rejected_bodies = [
                    (b'{"display_name":"wrong"}', "application/problem+json"),
                    (b'{"display_name":"wrong"', "application/json"),
                    (b'{"display_name":"wrong\xff"}', "application/json"),
                ]
                for encoding in (
                    "utf-16-le",
                    "utf-16-be",
                    "utf-32-le",
                    "utf-32-be",
                    "utf-16",
                    "utf-32",
                ):
                    rejected_bodies.append(
                        (
                            json.dumps({"display_name": "wrong"}).encode(encoding),
                            "application/json",
                        )
                    )
                    for client, kind, headers in [
                        (cli, "cli", {}),
                        (web, "web", browser),
                    ]:
                        response = await client.post(
                            "auth/login",
                            content=json.dumps({**login, "client_type": kind}).encode(
                                encoding
                            ),
                            headers={**headers, "Content-Type": "application/json"},
                        )
                        assert response.status_code == 422
                        assert response.json()["error"]["code"] == "invalid_request"
                for content, media_type in rejected_bodies:
                    for client, headers in [(cli, bearer), (web, browser)]:
                        response = await client.patch(
                            "users/me",
                            content=content,
                            headers={**headers, "Content-Type": media_type},
                        )
                        assert response.status_code == 422
                        assert response.json()["error"]["code"] == "invalid_request"
                assert database.sql(session_state_sql).stdout == session_state
                assert (
                    database.sql(
                        f"SELECT display_name IS NULL FROM archive.users WHERE user_id='{services.user}'"
                    ).stdout.strip()
                    == "t"
                )

                profile["display_name"] = "updated é 世界 😀"
                assert (
                    await web.patch(
                        "users/me",
                        json={"display_name": profile["display_name"]},
                        headers=browser,
                    )
                ).json() == profile
                assert (
                    await cli.patch("users/me", json={}, headers=bearer)
                ).json() == profile
                session_state = database.sql(session_state_sql).stdout
                nul = await cli.patch(
                    "users/me",
                    json={"display_name": "Synthetic\x00profile"},
                    headers=bearer,
                )
                assert nul.status_code == 422
                t11_validate("Error", nul.json())
                assert nul.json()["error"]["code"] == "invalid_request"
                assert "Synthetic" not in nul.text
                assert database.sql(session_state_sql).stdout == session_state
                assert (await cli.get("users/me", headers=bearer)).json() == profile
                assert (
                    await cli.patch(
                        "users/me", json={"user_id": str(second)}, headers=bearer
                    )
                ).status_code == 422
                boundary = "é" * 524_288
                boundary_bytes = boundary.encode("utf-8")
                assert len(boundary_bytes) == 1_048_576
                expected_digest = hashlib.sha256(boundary_bytes).hexdigest()
                accepted = await cli.patch(
                    "users/me", json={"display_name": boundary}, headers=bearer
                )
                assert accepted.status_code == 200
                assert (
                    hashlib.sha256(
                        accepted.json()["display_name"].encode("utf-8")
                    ).hexdigest()
                    == expected_digest
                )
                over = {"display_name": boundary + "é"}
                t11_validate("UserPatch", over)
                oversized = await cli.patch("users/me", json=over, headers=bearer)
                assert oversized.status_code == 422
                t11_validate("Error", oversized.json())
                assert oversized.json()["error"]["code"] == "invalid_request"
                stored = await cli.get("users/me", headers=bearer)
                assert stored.status_code == 200
                assert (
                    hashlib.sha256(
                        stored.json()["display_name"].encode("utf-8")
                    ).hexdigest()
                    == expected_digest
                )
                profile["display_name"] = None
                assert (
                    await cli.patch(
                        "users/me", json={"display_name": None}, headers=bearer
                    )
                ).json() == profile
                assert (
                    database.sql(
                        f"SELECT display_name FROM archive.users WHERE user_id='{second}'"
                    ).stdout.strip()
                    == "private"
                )
                assert (
                    await web.get("auth/session", headers=bearer)
                ).status_code == 400
                logged_out = await web.post("auth/logout", headers=browser)
                assert logged_out.status_code == 204 and not logged_out.content
                assert "max-age=0" in logged_out.headers["set-cookie"].lower()
                assert (await web.get("auth/session")).status_code == 401
                assert (
                    await cli.post("auth/logout", headers=bearer)
                ).status_code == 204
                assert (
                    await cli.get("auth/session", headers=bearer)
                ).status_code == 401
                denied = await cli.patch(
                    "users/me",
                    json={"display_name": "Synthetic\x00profile"},
                    headers=bearer,
                )
                assert denied.status_code == 401
                assert denied.json()["error"]["code"] == "unauthenticated"
        finally:
            await services.close()
    finally:
        database.cleanup()


# T10: real service/repository calls, using privileged synthetic principal/fence
# fixtures. No production deletion writer or message executor is implemented here.
V008 = "V008__conversation_visibility_fences.sql"


@pytest.fixture(scope="module")
def conversation_database(tmp_path_factory):
    stack = DatabaseStack(
        tmp_path_factory.mktemp("conversation-domain"), through_version=8
    )
    try:
        stack.start()
        stack.migrate()
        yield stack
    finally:
        stack.cleanup()


class ConversationCases(RuntimeRows):
    def __init__(self, stack):
        super().__init__(stack)
        info = json.loads(stack.compose("ps", "--format", "json").stdout)
        if isinstance(info, list):
            info = info[0]
        container = json.loads(stack.docker("inspect", info["ID"]).stdout)[0]
        host = next(iter(container["NetworkSettings"]["Networks"].values()))[
            "IPAddress"
        ]
        self.archive = ArchiveDatabase(
            URL.create(
                "postgresql+psycopg",
                username="mimir_api",
                host=host,
                database="mimir",
                password=stack.passwords["mimir_api"].read_text().strip(),
            ),
            SystemClock(),
        )
        now = datetime.now(UTC)
        # Principal fixture models the already verified T09 authentication result.
        self.session = Session(
            uuid.UUID(self.user),
            uuid.uuid7(),
            ClientType.CLI,
            now,
            now + timedelta(days=30),
            now + timedelta(days=90),
            None,
            "active",
        )

    def service(self, unit):
        return ConversationService(
            unit.conversations, unit.projects, SystemClock(), UUID7IDs()
        )

    def projects(self, unit):
        return ProjectService(unit.projects, UUID7IDs())

    def fence(self, root):
        self.owner(
            f"INSERT INTO runtime.conversation_deletion_fences(user_id,root_conversation_id) "
            f"VALUES ('{self.user}','{root}')"
        )

    def account_fence(self, state):
        identity = uuid.uuid7()
        self.database.sql(
            f"INSERT INTO runtime.deletion_controls(deletion_id,user_id) "
            f"VALUES ('{identity}','{self.user}')"
        )
        if state == "requested":
            return
        self.database.sql(
            f"UPDATE runtime.deletion_controls SET status='fenced',fence_token='{uuid.uuid4()}',"
            f"fenced_at=clock_timestamp(),journal_reference='synthetic-fixture' "
            f"WHERE deletion_id='{identity}'"
        )
        if state == "fenced":
            return
        self.database.sql(
            f"UPDATE runtime.deletion_controls SET status='purging' WHERE deletion_id='{identity}'"
        )
        if state == "purging":
            return
        if state == "verification_required":
            self.database.sql(
                f"UPDATE runtime.deletion_controls SET status='verification_required' WHERE deletion_id='{identity}'"
            )
        else:
            self.database.sql(
                f"UPDATE runtime.deletion_controls SET status='complete',completed_at=clock_timestamp() WHERE deletion_id='{identity}'"
            )

    async def branch(self, parent=None, source=None, mode="after_revision"):
        async with self.archive.transaction(self.session, write=True) as unit:
            service = self.service(unit)
            parent = uuid.UUID(str(parent or self.conversation))
            detail = await service.get(parent)
            return await service.branch(
                parent,
                BranchCreate(
                    mode=mode,
                    source_revision_id=uuid.UUID(str(source or self.revision)),
                    expected_conversation_version=detail.conversation_version,
                    title="synthetic branch",
                ),
            )

    async def wait_for_api_lock(self):
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            count = self.database.sql(
                "SELECT count(*) FROM pg_stat_activity WHERE usename='mimir_api' AND wait_event_type='Lock'"
            ).stdout.strip()
            if int(count) > 0:
                return
            await asyncio.sleep(0.02)
        raise AssertionError("Branch caller did not reach the parent lock")


class FixedArchiveClock:
    def __init__(self, value):
        self.value = value

    def now(self):
        return self.value


@pytest_asyncio.fixture
async def conversation_cases(conversation_database):
    cases = ConversationCases(conversation_database)
    cases.seed()
    try:
        yield cases
    finally:
        await cases.archive.close()


def test_t10_fresh_repeat_restart_catalog_and_runtime_privileges(conversation_database):
    stack = conversation_database
    query = "SELECT version,checksum,success FROM public.flyway_schema_history ORDER BY installed_rank"
    before = stack.sql(query).stdout
    assert [row.split("|")[0] for row in before.splitlines()] == [
        f"{i:03}" for i in range(1, 9)
    ]
    stack.migrate()
    stack.flyway("validate")
    stack.compose("restart", "postgres")
    stack.compose("up", "-d", "--wait", "postgres")
    stack.flyway("validate")
    assert stack.sql(query).stdout == before
    assert stack.sql("""
        SELECT pg_get_userbyid(relowner),relrowsecurity,relforcerowsecurity
        FROM pg_class WHERE oid='runtime.conversation_deletion_fences'::regclass;
        SELECT reloptions @> ARRAY['security_invoker=true'] FROM pg_class
            WHERE oid='archive.visible_conversations'::regclass
    """).stdout.splitlines() == ["mimir_owner|t|t", "t"]
    for role in RUNTIME:
        readable = role in ("api", "worker")
        for table in (
            "runtime.conversation_deletion_fences",
            "archive.visible_conversations",
        ):
            assert stack.sql(
                f"SELECT has_table_privilege('mimir_{role}','{table}','SELECT')"
            ).stdout.strip() == ("t" if readable else "f")
            assert (
                stack.sql(
                    f"SELECT has_table_privilege('mimir_{role}','{table}','INSERT,UPDATE,DELETE,TRUNCATE')"
                ).stdout.strip()
                == "f"
            )
        assert stack.sql(
            "SELECT count(*) FROM runtime.conversation_deletion_fences",
            f"mimir_{role}",
            check=readable,
        ).returncode == (0 if readable else 3)


def test_t10_v007_upgrade_failure_recovery_and_checksum_drift(tmp_path):
    stack = DatabaseStack(tmp_path, through_version=7)
    try:
        stack.start()
        stack.migrate()
        rows = BranchRows(stack)
        rows.seed()
        child = rows.create_branch()
        rows.create_branch(parent=child)
        data = stack.sql(
            "SELECT * FROM archive.conversation_visible_revisions ORDER BY conversation_id,ordinal"
        ).stdout
        history = "SELECT version,checksum FROM public.flyway_schema_history ORDER BY installed_rank"
        before = stack.sql(history).stdout
        original = (ROOT / "backend/migrations" / V008).read_bytes()
        candidate = stack.migrations / V008
        candidate.write_bytes(original + b"\nSELECT 1/0;\n")
        assert stack.flyway("migrate", check=False).returncode != 0
        assert stack.sql(history).stdout == before
        assert (
            stack.sql(
                "SELECT to_regclass('runtime.conversation_deletion_fences') IS NULL"
            ).stdout.strip()
            == "t"
        )
        assert (
            stack.sql(
                "SELECT * FROM archive.conversation_visible_revisions ORDER BY conversation_id,ordinal"
            ).stdout
            == data
        )
        candidate.write_bytes(original)
        stack.migrate()
        stack.flyway("validate")
        assert (
            stack.sql(
                "SELECT * FROM archive.conversation_visible_revisions ORDER BY conversation_id,ordinal"
            ).stdout
            == data
        )
        candidate.write_bytes(original + b"\n-- checksum drift probe\n")
        assert stack.flyway("validate", check=False).returncode != 0
        candidate.write_bytes(original)
        stack.flyway("validate")
    finally:
        stack.cleanup()


@pytest.mark.asyncio
async def test_t10_nested_snapshot_history_and_zero_prefix(conversation_cases):
    rows = conversation_cases
    root = uuid.UUID(rows.conversation)
    second, third = uuid.uuid7(), uuid.uuid7()
    rows.actor(
        rows.message_sql(2, revision=str(second), role="assistant")
        + ";"
        + rows.message_sql(3, revision=str(third))
    )
    child = await rows.branch(source=second)
    child_revision = uuid.uuid7()
    original = rows.conversation
    rows.conversation = str(child.conversation_id)
    rows.actor(rows.message_sql(1, revision=str(child_revision)))
    rows.conversation = original
    grandchild = await rows.branch(
        child.conversation_id, child_revision, "replace_message"
    )
    empty = await rows.branch(mode="replace_message")
    rows.actor(rows.message_sql(4))
    async with rows.archive.transaction(rows.session) as unit:
        service = rows.service(unit)
        child_history = await service.history(child.conversation_id)
        nested = await service.history(grandchild.conversation_id)
        assert [m.revision_id for m in nested.items] == [
            uuid.UUID(rows.revision),
            second,
        ]
        assert [m.revision_id for m in child_history.items] == [
            uuid.UUID(rows.revision),
            second,
            child_revision,
        ]
        assert [m.ordinal for m in child_history.items] == [1, 2, 3]
        assert all(
            m.conversation_id == child.conversation_id for m in child_history.items
        )
        assert (await service.history(empty.conversation_id)).items == ()
        assert len((await service.history(root)).items) == 4
        assert child.project_id == grandchild.project_id == uuid.UUID(rows.project)
    assert (
        rows.actor(
            f"SELECT count(*) FROM archive.messages WHERE conversation_id IN ('{grandchild.conversation_id}','{empty.conversation_id}')"
        ).stdout.strip()
        == "0"
    )
    assert rows.actor(
        "SELECT count(*) FROM runtime.jobs; SELECT count(*) FROM runtime.model_runs"
    ).stdout.splitlines() == ["0", "0"]


@pytest.mark.asyncio
async def test_t10_reassignment_noop_versions_and_provenance(conversation_cases):
    rows = conversation_cases
    root = uuid.UUID(rows.conversation)
    child = await rows.branch()
    rows.actor(rows.run_sql() + ";" + rows.job_sql())
    rows.actor(rows.running_sql(), role="worker")
    success, revision = rows.success_sql()
    rows.actor(success + ";" + rows.ingestion_sql(revision), role="worker")
    evidence = "SELECT * FROM archive.message_revisions ORDER BY revision_id; SELECT * FROM archive.conversation_branch_revisions ORDER BY conversation_id,ordinal; SELECT * FROM runtime.memory_ingestions ORDER BY ingestion_id"
    before = rows.database.sql(evidence).stdout
    async with rows.archive.transaction(rows.session, write=True) as unit:
        service = rows.service(unit)
        initial = await service.get(root)
        project = await rows.projects(unit).create(ProjectCreate(name="destination"))
        moved = await service.patch(
            root,
            ConversationPatch(
                expected_conversation_version=1, project_id=project.project_id
            ),
        )
        assert (
            moved.conversation_version == 2 and moved.updated_at >= initial.updated_at
        )
        noop = await service.patch(
            root,
            ConversationPatch(
                expected_conversation_version=2,
                project_id=project.project_id,
                title=moved.title,
            ),
        )
        assert noop == moved
        unassigned = await service.patch(
            root, ConversationPatch(expected_conversation_version=2, project_id=None)
        )
        assert unassigned.project_id is None and unassigned.conversation_version == 3
        assert (await service.get(child.conversation_id)).project_id == uuid.UUID(
            rows.project
        )
    assert rows.database.sql(evidence).stdout == before
    async with rows.archive.transaction(rows.session, write=True) as unit:
        with pytest.raises(ConversationVersionConflict):
            await rows.service(unit).patch(
                root, ConversationPatch(expected_conversation_version=2, title="stale")
            )
        with pytest.raises(ConversationVersionConflict):
            await rows.service(unit).branch(
                root,
                BranchCreate(
                    mode="after_revision",
                    source_revision_id=uuid.UUID(rows.revision),
                    expected_conversation_version=2,
                    title="stale",
                ),
            )


@pytest.mark.asyncio
async def test_t10_concurrent_metadata_cas_exactly_one_commit(conversation_cases):
    rows = conversation_cases

    async def update(title):
        async with rows.archive.transaction(rows.session, write=True) as unit:
            return await rows.service(unit).patch(
                uuid.UUID(rows.conversation),
                ConversationPatch(expected_conversation_version=1, title=title),
            )

    outcomes = await asyncio.gather(
        update("first"), update("second"), return_exceptions=True
    )
    assert (
        sum(isinstance(result, ConversationVersionConflict) for result in outcomes) == 1
    )
    assert sum(not isinstance(result, BaseException) for result in outcomes) == 1
    assert (
        rows.actor(
            f"SELECT conversation_version FROM archive.conversations WHERE conversation_id='{rows.conversation}'"
        ).stdout.strip()
        == "2"
    )


@pytest.mark.asyncio
async def test_t10_foreign_resources_and_nonvisible_revision_denied(conversation_cases):
    rows = conversation_cases
    other = ArchiveRows(rows.database)
    other.seed()
    root = uuid.UUID(rows.conversation)
    async with rows.archive.transaction(rows.session, write=True) as unit:
        service = rows.service(unit)
        for identity in (uuid.UUID(other.conversation), uuid.uuid7()):
            for operation in (
                lambda identity=identity: service.get(identity),
                lambda identity=identity: service.history(identity, 501, 0),
                lambda identity=identity: service.patch(
                    identity,
                    ConversationPatch(expected_conversation_version=1, title="no"),
                ),
                lambda identity=identity: service.branch(
                    identity,
                    BranchCreate(
                        mode="after_revision",
                        source_revision_id=uuid.UUID(rows.revision),
                        expected_conversation_version=1,
                        title="no",
                    ),
                ),
            ):
                with pytest.raises(ArchiveNotFound):
                    await operation()
        with pytest.raises(ArchiveNotFound):
            await rows.projects(unit).get(uuid.UUID(other.project))
        with pytest.raises(ArchiveNotFound):
            await service.patch(
                root,
                ConversationPatch(
                    expected_conversation_version=1, project_id=uuid.UUID(other.project)
                ),
            )
        with pytest.raises(ArchiveNotFound):
            await service.create(
                ConversationCreate(title="no", project_id=uuid.UUID(other.project))
            )
        for source in (uuid.UUID(other.revision), uuid.uuid7()):
            with pytest.raises(InvalidBranchPoint):
                await service.branch(
                    root,
                    BranchCreate(
                        mode="after_revision",
                        source_revision_id=source,
                        expected_conversation_version=1,
                        title="no",
                    ),
                )
    assert (
        rows.actor("SELECT count(*) FROM archive.conversations").stdout.strip() == "1"
    )


@pytest.mark.asyncio
async def test_t10_direct_inherited_fences_conceal_all_operations(conversation_cases):
    rows = conversation_cases
    child = await rows.branch()
    nested = await rows.branch(child.conversation_id)
    sibling = await rows.branch()
    rows.actor(
        rows.run_sql() + ";UPDATE runtime.model_runs SET cancellation_requested=true"
    )
    rows.fence(child.conversation_id)
    async with rows.archive.transaction(rows.session, write=True) as unit:
        service = rows.service(unit)
        for identity in (child.conversation_id, nested.conversation_id):
            for operation in (
                lambda identity=identity: service.get(identity),
                lambda identity=identity: service.history(identity),
                lambda identity=identity: service.patch(
                    identity,
                    ConversationPatch(expected_conversation_version=1, project_id=None),
                ),
                lambda identity=identity: service.branch(
                    identity,
                    BranchCreate(
                        mode="after_revision",
                        source_revision_id=uuid.UUID(rows.revision),
                        expected_conversation_version=1,
                        title="no",
                    ),
                ),
            ):
                with pytest.raises(ArchiveNotFound):
                    await operation()
        assert (
            await service.get(uuid.UUID(rows.conversation))
        ).active_run_id == uuid.UUID(rows.run)
        assert (await service.get(sibling.conversation_id)).active_run_id is None
        assert {c.conversation_id for c in (await service.list()).items} == {
            uuid.UUID(rows.conversation),
            sibling.conversation_id,
        }
    rows.fence(rows.conversation)
    async with rows.archive.transaction(rows.session) as unit:
        service = rows.service(unit)
        with pytest.raises(ArchiveNotFound):
            await service.get(uuid.UUID(rows.conversation))
        assert (await service.list()).items == ()
        assert await service.latest_active() is None


@pytest.mark.asyncio
async def test_t10_fence_integrity_rls_and_pool_reuse(conversation_cases):
    rows = conversation_cases
    other = ArchiveRows(rows.database)
    other.seed()
    rows.fence(rows.conversation)
    assert (
        rows.owner(
            "INSERT INTO runtime.conversation_deletion_fences(user_id,root_conversation_id) "
            + f"VALUES ('{rows.user}','{rows.conversation}')",
            check=False,
        ).returncode
        != 0
    )
    assert (
        other.actor(
            "SELECT count(*) FROM runtime.conversation_deletion_fences"
        ).stdout.strip()
        == "0"
    )
    insert = "INSERT INTO runtime.conversation_deletion_fences(user_id,root_conversation_id) "
    assert (
        rows.database.sql(
            insert + f"VALUES ('{other.user}','{rows.conversation}')", check=False
        ).returncode
        != 0
    )
    assert (
        rows.owner(
            insert + f"VALUES ('{rows.user}','{uuid.uuid7()}')", check=False
        ).returncode
        != 0
    )
    assert (
        rows.owner(
            "UPDATE runtime.conversation_deletion_fences SET fenced_at=clock_timestamp()",
            check=False,
        ).returncode
        != 0
    )
    assert (
        rows.owner(
            insert + f"VALUES ('{rows.user}','{other.conversation}')", check=False
        ).returncode
        != 0
    )
    for role in ("api", "worker"):
        assert (
            rows.database.sql(
                "SELECT count(*) FROM runtime.conversation_deletion_fences",
                f"mimir_{role}",
            ).stdout.strip()
            == "0"
        )
        assert (
            rows.actor(
                "SET LOCAL row_security=off; SELECT * FROM runtime.conversation_deletion_fences",
                role,
                check=False,
            ).returncode
            != 0
        )
        for sql in (
            insert + f"VALUES ('{rows.user}','{rows.conversation}')",
            "UPDATE runtime.conversation_deletion_fences SET fenced_at=clock_timestamp()",
            "DELETE FROM runtime.conversation_deletion_fences",
            "TRUNCATE runtime.conversation_deletion_fences",
        ):
            assert rows.actor(sql, role, check=False).returncode != 0
    async with rows.archive.transaction(rows.session) as unit:
        assert (await rows.service(unit).list()).items == ()
    # A single checked-out connection is explicitly reused across actors and
    # commits: transaction-local scope must not leak to subsequent pool callers.
    async with rows.archive.engine.connect() as conn:
        async with conn.begin():
            await conn.execute(
                text("SELECT set_config('app.current_user_id', :actor, true)"),
                {"actor": rows.user},
            )
            assert (
                await conn.execute(
                    text("SELECT count(*) FROM runtime.conversation_deletion_fences")
                )
            ).scalar_one() == 1
        async with conn.begin():
            assert (
                await conn.execute(
                    text("SELECT count(*) FROM runtime.conversation_deletion_fences")
                )
            ).scalar_one() == 0
            await conn.execute(
                text("SELECT set_config('app.current_user_id', :actor, true)"),
                {"actor": other.user},
            )
            assert (
                await conn.execute(
                    text("SELECT count(*) FROM archive.visible_conversations")
                )
            ).scalar_one() == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "state", ["requested", "fenced", "purging", "verification_required", "complete"]
)
async def test_t10_account_control_lifecycle_auth_failure(conversation_cases, state):
    rows = conversation_cases
    rows.account_fence(state)
    for write in (False, True):
        if state == "requested":
            async with rows.archive.transaction(rows.session, write=write) as unit:
                assert (
                    await rows.service(unit).get(uuid.UUID(rows.conversation))
                ).active_run_id is None
        else:
            with pytest.raises(AuthenticationRejected):
                async with rows.archive.transaction(rows.session, write=write):
                    pytest.fail("Established account fence allowed a transaction")
    count = rows.actor(
        "SELECT count(*) FROM archive.visible_conversations"
    ).stdout.strip()
    assert count == ("1" if state == "requested" else "0")


@pytest.mark.asyncio
async def test_t10_disabled_missing_expired_and_revoked_principals(conversation_cases):
    rows = conversation_cases
    for session in (
        replace(rows.session, user_id=uuid.uuid7()),
        replace(rows.session, expires_at=datetime.now(UTC) - timedelta(seconds=1)),
        replace(rows.session, revoked_at=datetime.now(UTC)),
        replace(rows.session, account_status="disabled"),
    ):
        with pytest.raises(AuthenticationRejected):
            async with rows.archive.transaction(session):
                pytest.fail("Invalid principal allowed a transaction")
    rows.database.sql(
        f"UPDATE archive.users SET status='disabled' WHERE user_id='{rows.user}'"
    )
    with pytest.raises(AuthenticationRejected):
        async with rows.archive.transaction(rows.session):
            pytest.fail("Stale principal bypassed current disabled account")


@pytest.mark.asyncio
async def test_t10_detail_metadata_run_and_fence_share_snapshot(conversation_cases):
    rows = conversation_cases
    root = uuid.UUID(rows.conversation)
    rows.actor(rows.run_sql())
    async with rows.archive.transaction(rows.session) as old:
        initial = await rows.service(old).get(root)
        rows.actor(rows.running_sql(), role="worker")
        rows.actor(rows.finish_sql(), role="worker")
        async with rows.archive.transaction(rows.session, write=True) as writer:
            await rows.service(writer).patch(
                root,
                ConversationPatch(
                    expected_conversation_version=1, title="new metadata"
                ),
            )
        assert await rows.service(old).get(root) == initial
        assert initial.active_run_id == uuid.UUID(rows.run)
        async with rows.archive.transaction(rows.session) as current:
            detail = await rows.service(current).get(root)
            assert detail.title == "new metadata" and detail.conversation_version == 2
            assert detail.active_run_id is None
        rows.fence(root)
        assert await rows.service(old).get(root) == initial
        assert (await rows.service(old).list()).items[0].conversation_id == root
    async with rows.archive.transaction(rows.session) as current:
        with pytest.raises(ArchiveNotFound):
            await rows.service(current).get(root)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "outcome", ["pending", "running", "cancelled", "failed", "interrupted"]
)
async def test_t10_discovery_run_eligibility_without_metadata_change(
    conversation_cases, outcome
):
    rows = conversation_cases
    root = uuid.UUID(rows.conversation)
    before = rows.actor(
        "SELECT conversation_version,updated_at FROM archive.conversations"
    ).stdout
    rows.actor(
        rows.run_sql() + ";UPDATE runtime.model_runs SET cancellation_requested=true"
    )
    rows.actor(rows.run_sql(str(uuid.uuid7()), "standalone"))
    if outcome == "running":
        rows.actor(rows.running_sql(), role="worker")
    elif outcome != "pending":
        rows.actor(rows.finish_sql(outcome), role="worker")
    async with rows.archive.transaction(rows.session) as unit:
        detail = await rows.service(unit).get(root)
        assert detail.active_run_id == (
            uuid.UUID(rows.run) if outcome in ("pending", "running") else None
        )
        assert (await rows.service(unit).latest_active()).conversation_id == root
    assert (
        rows.actor(
            "SELECT conversation_version,updated_at FROM archive.conversations"
        ).stdout
        == before
    )


@pytest.mark.asyncio
async def test_t10_keysets_history_append_and_fence_pagination(conversation_cases):
    rows = conversation_cases
    roots = []
    async with rows.archive.transaction(rows.session, write=True) as unit:
        fixed = ConversationService(
            unit.conversations,
            unit.projects,
            FixedArchiveClock(datetime.now(UTC) + timedelta(days=1)),
            UUID7IDs(),
        )
        for i in range(5):
            roots.append(await fixed.create(ConversationCreate(title=f"synthetic {i}")))
        for i in range(3):
            await rows.projects(unit).create(ProjectCreate(name=f"synthetic {i}"))
    rows.fence(roots[2].conversation_id)
    async with rows.archive.transaction(rows.session) as unit:
        service = rows.service(unit)
        page = await service.list(2)
        seen = list(page.items)
        while page.next_boundary is not None:
            page = await service.list(1, page.next_boundary)
            seen.extend(page.items)
        assert len(seen) == 5 and len({c.conversation_id for c in seen}) == 5
        assert roots[2].conversation_id not in {c.conversation_id for c in seen}
        assert seen == sorted(
            seen, key=lambda c: (c.updated_at, c.conversation_id), reverse=True
        )
        assert len({c.updated_at for c in seen[:-1]}) == 1
        assert [c.conversation_id for c in seen[:-1]] == sorted(
            [c.conversation_id for c in seen[:-1]], reverse=True
        )
        boundary = ListingBoundary(seen[-1].updated_at, seen[-1].conversation_id)
        assert (await service.list(2, boundary)).items == ()
        assert (
            await service.list(
                2, ListingBoundary(datetime(2099, 1, 1, tzinfo=UTC), uuid.uuid7())
            )
        ).items
        projects = await rows.projects(unit).list(2)
        rest = await rows.projects(unit).list(200, projects.next_boundary)
        assert len(projects.items) + len(rest.items) == 4
        assert [p.project_id for p in (*projects.items, *rest.items)] == [
            p.project_id
            for p in sorted(
                (*projects.items, *rest.items),
                key=lambda p: (p.created_at, p.project_id),
                reverse=True,
            )
        ]
        removed_boundary = (await service.list(2)).next_boundary
    rows.database.sql(
        f"DELETE FROM archive.conversations WHERE conversation_id='{removed_boundary.identity}'"
    )
    async with rows.archive.transaction(rows.session) as unit:
        assert (await rows.service(unit).list(200, removed_boundary)).items
    for ordinal in range(2, 7):
        rows.actor(rows.message_sql(ordinal))
    async with rows.archive.transaction(rows.session) as unit:
        recent = await rows.service(unit).history(uuid.UUID(rows.conversation), 2)
        assert [m.ordinal for m in recent.items] == [5, 6] and recent.next_boundary == 5
    rows.actor(rows.message_sql(7))
    async with rows.archive.transaction(rows.session) as unit:
        older = await rows.service(unit).history(
            uuid.UUID(rows.conversation), 3, recent.next_boundary
        )
        assert [m.ordinal for m in older.items] == [
            2,
            3,
            4,
        ] and older.next_boundary == 2
        oldest = await rows.service(unit).history(
            uuid.UUID(rows.conversation), 500, older.next_boundary
        )
        assert [m.ordinal for m in oldest.items] == [1] and oldest.next_boundary is None
        assert (
            await rows.service(unit).history(uuid.UUID(rows.conversation), 1, 1)
        ).items == ()


@pytest.mark.asyncio
async def test_t10_failure_rollback_and_missing_visibility_dependency(
    conversation_cases,
):
    rows = conversation_cases
    root = uuid.UUID(rows.conversation)
    with pytest.raises(RuntimeError):
        async with rows.archive.transaction(rows.session, write=True) as unit:
            await rows.service(unit).branch(
                root,
                BranchCreate(
                    mode="after_revision",
                    source_revision_id=uuid.UUID(rows.revision),
                    expected_conversation_version=1,
                    title="must roll back",
                ),
            )
            await rows.service(unit).patch(
                root,
                ConversationPatch(
                    expected_conversation_version=1, title="must roll back"
                ),
            )
            raise RuntimeError("synthetic failure")
    assert (
        rows.actor(
            "SELECT conversation_version FROM archive.conversations"
        ).stdout.strip()
        == "1"
    )
    assert rows.actor(
        "SELECT count(*) FROM archive.conversations; SELECT count(*) FROM archive.conversation_branch_revisions"
    ).stdout.splitlines() == ["1", "0"]
    # Read-only transactions reject attempted business writes, with redacted errors.
    with pytest.raises(ArchiveStorageError) as caught:
        async with rows.archive.transaction(rows.session) as unit:
            await rows.service(unit).create(
                ConversationCreate(title="synthetic private text")
            )
    assert "synthetic private text" not in str(caught.value)
    # Revoke a required SELECT inside a privileged disposable fixture; absent
    # runtime visibility access must be an error, never null/empty success.
    for table in ("conversation_deletion_fences", "deletion_controls", "model_runs"):
        rows.database.sql(f"REVOKE SELECT ON runtime.{table} FROM mimir_api")
        try:
            with pytest.raises(ArchiveStorageError):
                async with rows.archive.transaction(rows.session) as unit:
                    await rows.service(unit).get(root)
        finally:
            rows.database.sql(f"GRANT SELECT ON runtime.{table} TO mimir_api")


@pytest.mark.asyncio
async def test_t10_waiting_branch_uses_post_lock_parent_project_and_history(
    conversation_cases,
):
    rows = conversation_cases
    root = uuid.UUID(rows.conversation)
    revision = uuid.uuid7()
    pending = None
    try:
        async with rows.archive.transaction(rows.session, write=True) as writer:
            project = await rows.projects(writer).create(
                ProjectCreate(name="new parent project")
            )
            await rows.service(writer).patch(
                root,
                ConversationPatch(
                    expected_conversation_version=1, project_id=project.project_id
                ),
            )
            for statement in rows.message_sql(2, revision=str(revision)).split(";"):
                await writer.connection.exec_driver_sql(statement)

            async def create_waiting_branch():
                async with rows.archive.transaction(rows.session, write=True) as unit:
                    return await rows.service(unit).branch(
                        root,
                        BranchCreate(
                            mode="after_revision",
                            source_revision_id=revision,
                            expected_conversation_version=2,
                            title="waited branch",
                        ),
                    )

            pending = asyncio.create_task(create_waiting_branch())
            await rows.wait_for_api_lock()
        branch = await asyncio.wait_for(pending, timeout=10)
        assert branch.project_id == project.project_id
        async with rows.archive.transaction(rows.session) as unit:
            history = await rows.service(unit).history(branch.conversation_id)
            assert [m.revision_id for m in history.items] == [
                uuid.UUID(rows.revision),
                revision,
            ]
    finally:
        if pending is not None and not pending.done():
            pending.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await pending


@pytest.mark.asyncio
async def test_t10_archive_selection_project_metadata_and_monotonic_clock(
    conversation_cases,
):
    rows = conversation_cases
    root = uuid.UUID(rows.conversation)
    async with rows.archive.transaction(rows.session, write=True) as unit:
        service = rows.service(unit)
        project = await rows.projects(unit).patch(
            uuid.UUID(rows.project),
            ProjectPatch(
                name="renamed", description="synthetic description", status="archived"
            ),
        )
        assert project.name == "renamed" and project.status == "archived"
        project = await rows.projects(unit).patch(
            project.project_id, ProjectPatch(description=None)
        )
        assert project.description is None
        assert (
            await rows.projects(unit).patch(project.project_id, ProjectPatch())
            == project
        )
        archived = await service.patch(
            root, ConversationPatch(expected_conversation_version=1, status="archived")
        )
        assert await service.latest_active() is None
        assert (await service.get(root)).status == "archived"
        assert len((await service.history(root)).items) == 1
        assert (await service.list()).items[0] == archived
        old_clock = ConversationService(
            unit.conversations,
            unit.projects,
            FixedArchiveClock(archived.updated_at - timedelta(days=1)),
            UUID7IDs(),
        )
        restored = await old_clock.patch(
            root, ConversationPatch(expected_conversation_version=2, status="active")
        )
        assert (
            restored.updated_at == archived.updated_at
            and restored.conversation_version == 3
        )
        assert (await service.latest_active()).conversation_id == root
        assert (
            await service.patch(
                root, ConversationPatch(expected_conversation_version=3)
            )
            == restored
        )


# T11 HTTP producers and atomic accepted project/conversation/branch operations.
V009 = "V009__project_create_operations.sql"


@pytest.fixture(scope="module")
def t11_database(tmp_path_factory):
    stack = DatabaseStack(tmp_path_factory.mktemp("t11-http"), through_version=9)
    try:
        stack.start()
        stack.migrate()
        yield stack
    finally:
        stack.cleanup()


@pytest_asyncio.fixture
async def t11_cases(t11_database):
    cases = ConversationCases(t11_database)
    cases.seed()
    try:
        yield cases
    finally:
        await cases.archive.close()


def test_t11_schema_fresh_validate_restart_and_privileges(t11_database):
    stack = t11_database
    history = "SELECT version,checksum,success FROM public.flyway_schema_history ORDER BY installed_rank"
    before = stack.sql(history).stdout
    assert [line.split("|")[0] for line in before.splitlines()] == [
        f"{i:03}" for i in range(1, 10)
    ]
    stack.migrate()
    stack.flyway("validate")
    stack.compose("restart", "postgres")
    stack.compose("up", "-d", "--wait", "postgres")
    stack.flyway("validate")
    assert stack.sql(history).stdout == before
    assert (
        stack.sql(
            "SELECT pg_get_userbyid(relowner),relrowsecurity,relforcerowsecurity FROM pg_class WHERE oid='runtime.operation_ledger'::regclass"
        ).stdout.strip()
        == "mimir_owner|t|t"
    )
    for role in RUNTIME:
        assert stack.sql(
            f"SELECT has_table_privilege('mimir_{role}','runtime.operation_ledger','INSERT')"
        ).stdout.strip() == ("t" if role == "api" else "f")
        assert (
            stack.sql(
                f"SELECT has_column_privilege('mimir_{role}','runtime.operation_ledger','project_id','UPDATE')"
            ).stdout.strip()
            == "f"
        )
        assert (
            stack.sql(
                f"SELECT has_table_privilege('mimir_{role}','runtime.operation_ledger','DELETE,TRUNCATE')"
            ).stdout.strip()
            == "f"
        )


@pytest_asyncio.fixture
async def t11_http(t11_database):
    async with _archive_http_harness(t11_database) as harness:
        yield harness


@contextlib.asynccontextmanager
async def _archive_http_harness(stack):
    from types import SimpleNamespace

    services = SessionServices(stack)
    cases = ConversationCases(stack)
    app = None
    try:
        await services.seed()
        cases.user = str(services.user)
        issued = await services.login()
        cases.session = issued.session
        cases.actor(f"""
            INSERT INTO archive.projects(project_id,user_id,name,instructions)
                VALUES ('{cases.project}','{cases.user}','synthetic project','internal instructions');
            INSERT INTO archive.conversations(conversation_id,user_id,project_id,title)
                VALUES ('{cases.conversation}','{cases.user}','{cases.project}','Immediate parent');
            {cases.message_sql(1, cases.message, cases.revision)}
        """)
        # Use a separately provisioned username, never impersonate an HTTP owner.
        other_name = f"foreign-{uuid.uuid7()}"
        await services.admin.provision(other_name, services.password)
        other_token = await services.auth.login(
            other_name, services.password, ClientType.CLI
        )
        url = services.auth_database.engine.url
        app = create_app(
            auth_url=url,
            api_url=url.set(
                username="mimir_api",
                password=stack.passwords["mimir_api"].read_text().strip(),
            ),
            cli_authority="127.0.0.1:8000",
            default_model_config_id="synthetic-t12-model",
            enabled_model_config_ids=frozenset(
                {"synthetic-t12-model", "synthetic-override"}
            ),
            browser_origin="https://browser.invalid",
        )
        transport = httpx.ASGITransport(app=app)
        async with (
            app.router.lifespan_context(app),
            httpx.AsyncClient(
                base_url="http://127.0.0.1:8000/api/v1/",
                transport=transport,
                headers={"Authorization": f"Bearer {issued.token}"},
            ) as client,
            httpx.AsyncClient(
                base_url="http://127.0.0.1:8000/api/v1/",
                transport=transport,
                headers={"Authorization": f"Bearer {other_token.token}"},
            ) as foreign,
            httpx.AsyncClient(
                base_url="https://browser.invalid/api/v1/", transport=transport
            ) as web,
        ):
            yield SimpleNamespace(
                client=client,
                foreign=foreign,
                foreign_session=other_token.session,
                web=web,
                cases=cases,
                services=services,
                app=app,
            )
    finally:
        await cases.archive.close()
        await services.close()


def t11_validate(name, body):
    import jsonschema
    import yaml

    schemas = yaml.safe_load((ROOT / "contracts/openapi.yaml").read_text())[
        "components"
    ]["schemas"]
    jsonschema.Draft202012Validator(
        {"$ref": f"#/components/schemas/{name}", "components": {"schemas": schemas}},
        format_checker=jsonschema.Draft202012Validator.FORMAT_CHECKER,
    ).validate(body)


@pytest.mark.asyncio
async def test_t11_http_atomic_creates_concurrent_replay_conflict_and_owner_scope(
    t11_http,
):
    h = t11_http
    for path, body, field, schema in (
        ("projects", {"name": "Concurrent project"}, "project_id", "Project"),
        (
            "conversations",
            {"project_id": h.cases.project},
            "conversation_id",
            "Conversation",
        ),
    ):
        headers = {"Idempotency-Key": f"concurrent-{path}"}
        responses = await asyncio.gather(
            *(h.client.post(path, json=body, headers=headers) for _ in range(8))
        )
        assert [r.status_code for r in responses] == [201] * 8
        identities = {r.json()[field] for r in responses}
        assert len(identities) == 1
        identity = identities.pop()
        for response in responses:
            t11_validate(schema, response.json())
        if path == "conversations":
            assert responses[0].json()["title"] == "New conversation"
        else:
            assert "instructions" not in responses[0].json()
        changed = {**body, "name" if path == "projects" else "title": "Different"}
        conflict = await h.client.post(path, json=changed, headers=headers)
        assert conflict.status_code == 409
        assert conflict.json()["error"]["code"] == "idempotency_key_conflict"
        assert (await h.foreign.get(f"{path}/{identity}")).status_code == 404
        foreign_body = {"name": "Foreign"} if path == "projects" else {}
        accepted = await h.foreign.post(path, json=foreign_body, headers=headers)
        assert accepted.status_code == 201 and accepted.json()[field] != identity
        ledger = h.cases.database.sql(
            f"SELECT count(*) FROM runtime.operation_ledger WHERE user_id='{h.cases.user}' AND idempotency_key='concurrent-{path}'"
        )
        assert ledger.stdout.strip() == "1"
    # Failed foreign-project validation creates neither conversation nor ledger.
    missing = await h.client.post(
        "conversations",
        json={"project_id": str(uuid.uuid7())},
        headers={"Idempotency-Key": "missing-project"},
    )
    assert missing.status_code == 404
    assert (
        h.cases.database.sql(
            f"SELECT count(*) FROM runtime.operation_ledger WHERE user_id='{h.cases.user}' AND idempotency_key='missing-project'"
        ).stdout.strip()
        == "0"
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("mode", ["after_revision", "replace_message"])
async def test_t11_http_title_inheritance_nested_replay_and_independent_renames(
    t11_http, mode
):
    h, rows = t11_http, t11_http.cases
    path = f"conversations/{rows.conversation}"
    original = (await h.client.get(path)).json()
    command = {
        "mode": mode,
        "source_revision_id": rows.revision,
        "expected_conversation_version": original["conversation_version"],
    }
    headers = {"Idempotency-Key": "branch-inheritance"}
    responses = await asyncio.gather(
        *(
            h.client.post(path + "/branches", json=command, headers=headers)
            for _ in range(5)
        )
    )
    assert [r.status_code for r in responses] == [201] * 5
    assert len({r.json()["conversation_id"] for r in responses}) == 1
    child = responses[0].json()
    t11_validate("Conversation", child)
    assert child["title"] == "Immediate parent"
    renamed = await h.client.patch(
        path,
        json={
            "title": "Parent renamed",
            "expected_conversation_version": original["conversation_version"],
        },
    )
    assert renamed.status_code == 200
    replay = await h.client.post(path + "/branches", json=command, headers=headers)
    assert replay.status_code == 201
    assert replay.json()["conversation_id"] == child["conversation_id"]
    assert replay.json()["title"] == "Immediate parent"
    explicit = await h.client.post(
        path + "/branches",
        json={
            **command,
            "expected_conversation_version": renamed.json()["conversation_version"],
            "title": "Explicit",
        },
        headers={"Idempotency-Key": "branch-explicit"},
    )
    assert explicit.status_code == 201 and explicit.json()["title"] == "Explicit"
    # The null case inherits even when parent already differs from its ancestor.
    null_child = await h.client.post(
        path + "/branches",
        json={
            **command,
            "expected_conversation_version": renamed.json()["conversation_version"],
            "title": None,
        },
        headers={"Idempotency-Key": "branch-null"},
    )
    assert (
        null_child.status_code == 201 and null_child.json()["title"] == "Parent renamed"
    )
    child_path = f"conversations/{child['conversation_id']}"
    renamed_child = await h.client.patch(
        child_path,
        json={
            "title": "Child renamed",
            "expected_conversation_version": child["conversation_version"],
        },
    )
    assert renamed_child.status_code == 200
    assert (await h.client.get(path)).json()["title"] == "Parent renamed"
    assert (
        await h.client.get(f"conversations/{null_child.json()['conversation_id']}")
    ).json()["title"] == "Parent renamed"
    # replace_message at ordinal 1 has an empty prefix; seed one child-local message.
    if mode == "replace_message":
        previous = rows.conversation
        rows.conversation = child["conversation_id"]
        revision = str(uuid.uuid7())
        rows.actor(rows.message_sql(1, revision=revision))
        rows.conversation = previous
    else:
        revision = rows.revision
    nested = await h.client.post(
        child_path + "/branches",
        json={
            "mode": "after_revision",
            "source_revision_id": revision,
            "expected_conversation_version": renamed_child.json()[
                "conversation_version"
            ],
        },
        headers={"Idempotency-Key": "branch-nested"},
    )
    assert nested.status_code == 201 and nested.json()["title"] == "Child renamed"
    assert (
        await h.foreign.post(path + "/branches", json=command, headers=headers)
    ).status_code == 404
    changed = await h.client.post(
        path + "/branches", json={**command, "title": "Conflicting"}, headers=headers
    )
    assert (
        changed.status_code == 409
        and changed.json()["error"]["code"] == "idempotency_key_conflict"
    )


@pytest.mark.asyncio
async def test_t11_http_title_boundaries_project_patch_and_browser_security(t11_http):
    h, rows = t11_http, t11_http.cases
    path = f"conversations/{rows.conversation}"
    for title in ("", "x" * 201, None):
        for endpoint, body in (
            ("conversations", {"title": title}),
            (path, {"title": title, "expected_conversation_version": 1}),
        ):
            request = h.client.patch if endpoint == path else h.client.post
            response = await request(
                endpoint, json=body, headers={"Idempotency-Key": "invalid-title"}
            )
            assert response.status_code == 422
            assert response.json()["error"]["code"] == "invalid_request"
    for title in ("", "x" * 201):
        response = await h.client.post(
            path + "/branches",
            json={
                "mode": "after_revision",
                "source_revision_id": rows.revision,
                "expected_conversation_version": 1,
                "title": title,
            },
            headers={"Idempotency-Key": "invalid-branch-title"},
        )
        assert response.status_code == 422
    for title in ("X", "é" * 200):
        response = await h.client.post(
            "conversations",
            json={"title": title},
            headers={"Idempotency-Key": f"explicit-title-{len(title)}"},
        )
        assert response.status_code == 201 and response.json()["title"] == title
    project = (
        await h.client.post(
            "projects",
            json={"name": "Other"},
            headers={"Idempotency-Key": "other-project"},
        )
    ).json()
    assert (
        await h.client.patch(
            f"projects/{project['project_id']}",
            json={"description": "Updated", "status": "archived"},
        )
    ).status_code == 200
    moved = await h.client.patch(
        path,
        json={"expected_conversation_version": 1, "project_id": project["project_id"]},
    )
    assert moved.status_code == 200 and moved.json()["conversation_version"] == 2
    stale = await h.client.patch(
        path, json={"expected_conversation_version": 1, "project_id": None}
    )
    assert stale.status_code == 409
    removed = await h.client.patch(
        path, json={"expected_conversation_version": 2, "project_id": None}
    )
    assert removed.status_code == 200 and removed.json()["project_id"] is None
    noop = await h.client.patch(
        path, json={"expected_conversation_version": 3, "project_id": None}
    )
    assert noop.json() == removed.json()
    browser = {"Origin": "https://browser.invalid", "X-Mimir-CSRF": "1"}
    login = await h.web.post(
        "auth/login",
        json={
            "username": h.services.username,
            "password": h.services.password,
            "client_type": "web",
        },
        headers=browser,
    )
    assert login.status_code == 201
    assert (await h.web.get(path)).status_code == 200
    assert (
        await h.web.patch(
            path, json={"expected_conversation_version": 3, "title": "Forbidden"}
        )
    ).status_code == 403
    assert (
        await h.web.patch(
            path,
            json={"expected_conversation_version": 3, "title": "Browser"},
            headers=browser,
        )
    ).status_code == 200
    assert (
        await h.web.get(path, headers={"Origin": "https://foreign.invalid"})
    ).status_code == 403


def t11_commands(rows, unit):
    from mimir_backend.archive_operations import (
        IdempotentArchiveService,
        PostgresOperations,
    )

    return IdempotentArchiveService(
        rows.projects(unit),
        rows.service(unit),
        PostgresOperations(unit.connection, rows.session.user_id, SystemClock()),
    )


@pytest.mark.asyncio
async def test_t11_domain_rollback_ledger_failure_and_acceptance_integrity(t11_cases):
    rows = t11_cases
    before = rows.actor("SELECT count(*) FROM archive.projects").stdout.strip()
    # Force acceptance failure after INSERT project. The entire caller transaction rolls back.
    from mimir_backend.archive_operations import PostgresOperations

    original = PostgresOperations.accept

    async def fail_after_accept(self, *args):
        await original(self, *args)
        raise RuntimeError("synthetic failure after acceptance")

    with patch.object(PostgresOperations, "accept", fail_after_accept):
        with pytest.raises(RuntimeError):
            async with rows.archive.transaction(rows.session, write=True) as unit:
                await t11_commands(rows, unit).project(
                    "rollback-project", ProjectCreate(name="Rolled back")
                )
    assert rows.actor("SELECT count(*) FROM archive.projects").stdout.strip() == before
    assert (
        rows.actor("SELECT count(*) FROM runtime.operation_ledger").stdout.strip()
        == "0"
    )
    async with rows.archive.transaction(rows.session, write=True) as unit:
        created = await t11_commands(rows, unit).project(
            "rollback-project", ProjectCreate(name="Retry")
        )
    assert created.name == "Retry"

    def acceptance(project, kind="project_create", extra=""):
        return f"""
            INSERT INTO runtime.operation_ledger(user_id,operation_type,idempotency_key,
                request_fingerprint,project_id,retained_until,tombstone_until {extra})
            VALUES ('{rows.user}','{kind}','integrity-{uuid.uuid7()}',
                sha256('synthetic'::bytea),'{project}',
                now()+interval '720 hours',now()+interval '1440 hours')
        """

    foreign = ArchiveRows(rows.database)
    foreign.seed()
    for project in (foreign.project, str(uuid.uuid7())):
        assert rows.actor(acceptance(project), check=False).returncode != 0
    # Existing operation shapes cannot acquire project identities.
    assert (
        rows.actor(
            acceptance(created.project_id, "conversation_create"), check=False
        ).returncode
        != 0
    )
    assert (
        rows.actor(
            f"UPDATE runtime.operation_ledger SET project_id='{rows.project}'",
            check=False,
        ).returncode
        != 0
    )
    assert (
        rows.owner(
            f"UPDATE runtime.operation_ledger SET project_id='{rows.project}'",
            check=False,
        ).returncode
        != 0
    )
    assert (
        rows.database.sql(
            "SELECT project_id FROM runtime.operation_ledger", "mimir_api"
        ).stdout.strip()
        == ""
    )
    assert (
        rows.database.sql(
            "SET row_security=off; SELECT project_id FROM runtime.operation_ledger",
            "mimir_api",
            check=False,
        ).returncode
        != 0
    )
    assert (
        foreign.actor("SELECT project_id FROM runtime.operation_ledger").stdout.strip()
        == ""
    )


@pytest.mark.asyncio
async def test_t11_http_pages_owner_resource_parent_binding_and_history_append(
    t11_http,
):
    h, rows = t11_http, t11_http.cases
    # Same-transaction timestamps exercise the UUID tie breaker.
    projects = [str(uuid.uuid7()) for _ in range(5)]
    conversations = [str(uuid.uuid7()) for _ in range(5)]
    rows.actor(
        ";".join(
            [
                f"INSERT INTO archive.projects(project_id,user_id,name) VALUES ('{p}','{rows.user}','Page')"
                for p in projects
            ]
            + [
                f"INSERT INTO archive.conversations(conversation_id,user_id,title) VALUES ('{c}','{rows.user}','Page')"
                for c in conversations
            ]
        )
    )
    for resource, identity in (
        ("projects", "project_id"),
        ("conversations", "conversation_id"),
    ):
        order = (
            "created_at,project_id"
            if resource == "projects"
            else "updated_at,conversation_id"
        )
        columns = order.split(",")
        expected = (
            rows.actor(
                f"SELECT {identity} FROM archive.{resource} ORDER BY {columns[0]} DESC,{columns[1]} DESC"
            )
            .stdout.strip()
            .splitlines()
        )
        page = (await h.client.get(resource, params={"limit": 2})).json()
        assert page["next_cursor"] is not None
        seen = [x[identity] for x in page["items"]]
        token = page["next_cursor"]
        # Privileged fixture removes the boundary row; runtime has no DELETE grant.
        rows.owner(f"DELETE FROM archive.{resource} WHERE {identity}='{seen[-1]}'")
        assert (
            await h.foreign.get(resource, params={"cursor": token})
        ).status_code == 422
        alternate = "conversations" if resource == "projects" else "projects"
        assert (
            await h.client.get(alternate, params={"cursor": token})
        ).status_code == 422
        cursor = token
        while cursor is not None:
            response = await h.client.get(
                resource, params={"cursor": cursor, "limit": 1}
            )
            assert response.status_code == 200
            page = response.json()
            seen.extend(x[identity] for x in page["items"])
            cursor = page["next_cursor"]
        assert seen == expected and len(seen) == 6

    for ordinal in range(2, 7):
        rows.actor(rows.message_sql(ordinal))
    path = f"conversations/{rows.conversation}/messages"
    first = (await h.client.get(path, params={"limit": 2})).json()
    t11_validate("ListMessages", first)
    assert [m["ordinal"] for m in first["items"]] == [5, 6]
    cursor = first["next_cursor"]
    rows.actor(
        rows.message_sql(7)
        + f"; UPDATE archive.conversations SET conversation_version=2 WHERE conversation_id='{rows.conversation}'"
    )
    older = (await h.client.get(path, params={"cursor": cursor, "limit": 3})).json()
    assert [m["ordinal"] for m in older["items"]] == [2, 3, 4]
    oldest = (await h.client.get(path, params={"cursor": older["next_cursor"]})).json()
    assert [m["ordinal"] for m in oldest["items"]] == [1]
    assert oldest["next_cursor"] is None
    assert (
        await h.client.get(
            f"conversations/{conversations[0]}/messages", params={"cursor": cursor}
        )
    ).status_code == 422
    assert (await h.foreign.get(path, params={"cursor": cursor})).status_code == 404
    assert (
        await h.client.get(
            f"conversations/{uuid.uuid7()}/messages", params={"cursor": "bad"}
        )
    ).status_code == 404


@pytest.mark.asyncio
async def test_t20_project_patch_produces_closed_owner_scoped_resource(t11_http):
    h = t11_http
    path = f"projects/{h.cases.project}"
    before = await h.client.get(path)
    assert before.status_code == 200
    t11_validate("Project", before.json())
    assert (
        await h.foreign.patch(path, json={"name": "Foreign write"})
    ).status_code == 404
    assert (await h.client.get(path)).json() == before.json()

    changed = await h.client.patch(
        path, json={"name": "Renamed project", "description": None}
    )
    assert changed.status_code == 200
    t11_validate("Project", changed.json())
    assert changed.json() == before.json() | {
        "name": "Renamed project",
        "description": None,
    }
    assert (await h.client.get(path)).json() == changed.json()


@pytest.mark.asyncio
async def test_t20_discovery_run_status_sse_and_canonical_history(t11_http):
    h, rows = t11_http, t11_http.cases
    path = f"conversations/{rows.conversation}"
    detail = await h.client.get(path)
    assert detail.status_code == 200
    t11_validate("ConversationDetail", detail.json())
    assert detail.json()["active_run_id"] is None

    # Standalone runs never become conversation attachments.
    rows.actor(rows.run_sql(run=str(uuid.uuid7()), kind="standalone"))
    assert (await h.client.get(path)).json()["active_run_id"] is None
    rows.actor(rows.run_sql())
    rows.actor(rows.running_sql(), role="worker")
    rows.actor(
        f"UPDATE runtime.model_runs SET cancellation_requested=true WHERE run_id='{rows.run}'"
    )

    discovered = (await h.client.get(path)).json()
    t11_validate("ConversationDetail", discovered)
    run_path = f"runs/{discovered['active_run_id']}"
    status = await h.client.get(run_path)
    assert status.status_code == 200
    t11_validate("Run", status.json())
    assert status.json()["run_id"] == discovered["active_run_id"] == rows.run
    assert status.json()["cancellation_requested"] is True
    assert (await h.foreign.get(path)).status_code == 404
    assert (await h.foreign.get(run_path)).status_code == 404
    assert (await h.foreign.get(run_path + "/events")).status_code == 404

    # Simulate the terminal commit winning before attachment. A terminal
    # producer clears the cancellation flag in the same transaction.
    sql, revision = rows.success_sql()
    rows.owner(
        f"UPDATE runtime.model_runs SET cancellation_requested=false WHERE run_id='{rows.run}';"
        + sql
    )
    attached = await h.client.get(run_path + "/events")
    frames = t18_frames(attached, RunTarget(uuid.UUID(rows.user), uuid.UUID(rows.run)))
    assert frames[0]["event"] == "run.snapshot"
    assert frames[0]["status"] == "completed"
    settled = await h.client.get(run_path)
    assert settled.status_code == 200
    t11_validate("Run", settled.json())
    assert settled.json()["status"] == "completed"
    assert (await h.client.get(path)).json()["active_run_id"] is None

    history = await h.client.get(path + "/messages")
    assert history.status_code == 200
    t11_validate("ListMessages", history.json())
    assistant = history.json()["items"][-1]
    assert (assistant["role"], assistant["revision_id"]) == ("assistant", revision)
    assert assistant["content"]["text"] == settled.json()["final_text"]


@pytest.mark.asyncio
async def test_t11_http_discovery_snapshot_completion_fences_and_dependency_failure(
    t11_http,
):
    from mimir_backend.conversation_postgres import PostgresConversations

    h, rows = t11_http, t11_http.cases
    path = f"conversations/{rows.conversation}"
    initial = (await h.client.get(path)).json()
    assert initial["active_run_id"] is None
    rows.actor(rows.run_sql())
    rows.actor(rows.running_sql(), role="worker")
    rows.actor(
        f"UPDATE runtime.model_runs SET cancellation_requested=true WHERE run_id='{rows.run}'"
    )
    active = (await h.client.get(path)).json()
    assert active["active_run_id"] == rows.run
    assert {k: v for k, v in active.items() if k != "active_run_id"} == {
        k: v for k, v in initial.items() if k != "active_run_id"
    }
    assert (await h.foreign.get(path)).status_code == 404

    selected, release = asyncio.Event(), asyncio.Event()
    original = PostgresConversations.get

    async def pause_after_snapshot(self, identity):
        result = await original(self, identity)
        selected.set()
        await release.wait()
        return result

    with patch.object(PostgresConversations, "get", pause_after_snapshot):
        pending = asyncio.create_task(h.client.get(path))
        await asyncio.wait_for(selected.wait(), 10)
        try:
            sql, _ = rows.success_sql()
            rows.owner(sql)
        finally:
            release.set()
            response = await asyncio.wait_for(pending, 10)
    assert response.json()["active_run_id"] == rows.run
    assert (await h.client.get(path)).json()["active_run_id"] is None
    history = (await h.client.get(path + "/messages")).json()
    assert [m["role"] for m in history["items"]] == ["user", "assistant"]

    # A runtime dependency error must not look like successful absence.
    rows.database.sql("REVOKE SELECT ON runtime.model_runs FROM mimir_api")
    try:
        response = await h.client.get(path)
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "dependency_unavailable"
    finally:
        rows.database.sql("GRANT SELECT ON runtime.model_runs TO mimir_api")
    rows.fence(rows.conversation)
    assert (await h.client.get(path)).status_code == 404
    assert (
        await h.client.get(path + "/messages", params={"cursor": "bad"})
    ).status_code == 404
    assert (await h.client.get("conversations")).json()["items"] == []
    assert (
        await h.client.patch(
            path, json={"expected_conversation_version": 1, "title": "Hidden"}
        )
    ).status_code == 404


def test_t11_v008_upgrade_failure_recovery_and_drift(tmp_path):
    stack = DatabaseStack(tmp_path, through_version=8)
    try:
        stack.start()
        stack.migrate()
        rows = RuntimeRows(stack)
        rows.seed()
        rows.actor(rows.run_sql() + ";" + rows.operation_sql())
        before = stack.sql(
            "SELECT count(*) FROM runtime.operation_ledger"
        ).stdout.strip()
        unchanged_checks = """
            SELECT conname,pg_get_constraintdef(oid) FROM pg_constraint
            WHERE conrelid='runtime.operation_ledger'::regclass
                AND conname NOT IN ('operation_ledger_check3','operation_ledger_operation_type_check',
                    'operation_ledger_identity_check')
            ORDER BY conname
        """
        checks_before = stack.sql(unchanged_checks).stdout
        migration = stack.migrations / V009
        original = (ROOT / "backend/migrations" / V009).read_bytes()
        migration.write_bytes(
            original + b"\nSELECT t11_deliberate_missing_function();\n"
        )
        assert stack.flyway("migrate", check=False).returncode != 0
        assert (
            stack.sql(
                "SELECT count(*) FROM information_schema.columns WHERE table_schema='runtime' AND table_name='operation_ledger' AND column_name='project_id'"
            ).stdout.strip()
            == "0"
        )
        assert (
            stack.sql("SELECT count(*) FROM runtime.operation_ledger").stdout.strip()
            == before
        )
        migration.write_bytes(original)
        stack.migrate()
        stack.flyway("validate")
        assert stack.sql(unchanged_checks).stdout == checks_before
        assert (
            stack.sql(
                "SELECT project_id IS NULL FROM runtime.operation_ledger"
            ).stdout.strip()
            == "t"
        )
        # Preserve the original operation type's shape and owner/immutable guard.
        assert (
            rows.actor(
                f"UPDATE runtime.operation_ledger SET conversation_id='{uuid.uuid7()}'",
                check=False,
            ).returncode
            != 0
        )
        migration.write_bytes(original + b"\n-- drift probe\n")
        assert stack.flyway("validate", check=False).returncode != 0
        migration.write_bytes(original)
        stack.flyway("validate")
    finally:
        stack.cleanup()


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", ["conversation", "branch"])
async def test_t11_archive_acceptance_failure_rolls_back_all_branch_artifacts(
    t11_cases, kind
):
    from mimir_backend.archive_operations import PostgresOperations

    rows = t11_cases
    before = rows.actor("SELECT count(*) FROM archive.conversations").stdout.strip()
    original = PostgresOperations.accept

    async def fail(self, *args):
        await original(self, *args)
        raise RuntimeError("synthetic acceptance failure")

    async def create(unit):
        commands = t11_commands(rows, unit)
        if kind == "conversation":
            return await commands.conversation("rollback-create", ConversationCreate())
        return await commands.branch(
            "rollback-create",
            uuid.UUID(rows.conversation),
            BranchCreate(
                mode="after_revision",
                source_revision_id=uuid.UUID(rows.revision),
                expected_conversation_version=1,
            ),
        )

    with patch.object(PostgresOperations, "accept", fail):
        with pytest.raises(RuntimeError):
            async with rows.archive.transaction(rows.session, write=True) as unit:
                await create(unit)
    assert (
        rows.actor("SELECT count(*) FROM archive.conversations").stdout.strip()
        == before
    )
    assert (
        rows.actor(
            "SELECT count(*) FROM archive.conversation_branch_revisions"
        ).stdout.strip()
        == "0"
    )
    assert (
        rows.actor("SELECT count(*) FROM runtime.operation_ledger").stdout.strip()
        == "0"
    )
    async with rows.archive.transaction(rows.session, write=True) as unit:
        result = await create(unit)
    assert result.title == (
        "New conversation" if kind == "conversation" else "synthetic conversation"
    )


@pytest.mark.asyncio
async def test_t11_branch_inherits_post_lock_parent_title(t11_cases):
    rows = t11_cases

    async def branch():
        async with rows.archive.transaction(rows.session, write=True) as unit:
            return await t11_commands(rows, unit).branch(
                "post-lock-title",
                uuid.UUID(rows.conversation),
                BranchCreate(
                    mode="after_revision",
                    source_revision_id=uuid.UUID(rows.revision),
                    expected_conversation_version=2,
                ),
            )

    async with rows.archive.transaction(rows.session, write=True) as unit:
        await unit.connection.execute(
            text(
                "UPDATE archive.conversations SET title='Committed during wait',conversation_version=2 "
                "WHERE user_id=:owner AND conversation_id=:conversation"
            ),
            {
                "owner": rows.session.user_id,
                "conversation": uuid.UUID(rows.conversation),
            },
        )
        pending = asyncio.create_task(branch())
        try:
            await rows.wait_for_api_lock()
        except BaseException:
            pending.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await pending
            raise
    result = await asyncio.wait_for(pending, 10)
    assert result.title == "Committed during wait"


@pytest.mark.asyncio
async def test_t11_http_expired_replay_preserves_evidence_without_replacement(t11_http):
    from mimir_backend.archive_operations import PostgresOperations

    h, rows = t11_http, t11_http.cases
    requests = [
        ("projects", {"name": "Retained project"}, "expiry-project"),
        ("conversations", {}, "expiry-conversation"),
        (
            f"conversations/{rows.conversation}/branches",
            {
                "mode": "after_revision",
                "source_revision_id": rows.revision,
                "expected_conversation_version": 1,
            },
            "expiry-branch",
        ),
    ]
    for path, body, key in requests:
        response = await h.client.post(
            path, json=body, headers={"Idempotency-Key": key}
        )
        assert response.status_code == 201
    evidence_sql = (
        "SELECT operation_type,status,project_id,conversation_id,request_fingerprint,"
        "accepted_at,retained_until,tombstone_until,resolved_at FROM runtime.operation_ledger "
        f"WHERE user_id='{rows.user}' ORDER BY operation_type"
    )
    before = rows.database.sql(evidence_sql).stdout
    before_count = rows.actor(
        "SELECT count(*) FROM archive.conversations"
    ).stdout.strip()

    def expired_repository(connection, owner, clock):
        return PostgresOperations(
            connection, owner, FixedArchiveClock(datetime.now(UTC) + timedelta(days=61))
        )

    with patch(
        "mimir_backend.archive_http.PostgresOperations", side_effect=expired_repository
    ):
        for path, body, key in requests:
            response = await h.client.post(
                path, json=body, headers={"Idempotency-Key": key}
            )
            assert response.status_code == 410
            t11_validate("Error", response.json())
            assert response.json()["error"]["code"] == "operation_expired"
        conflict = await h.client.post(
            "projects",
            json={"name": "Changed"},
            headers={"Idempotency-Key": "expiry-project"},
        )
        assert conflict.status_code == 409
    assert rows.database.sql(evidence_sql).stdout == before
    assert (
        rows.actor("SELECT count(*) FROM archive.conversations").stdout.strip()
        == before_count
    )
    assert rows.actor("""
        SELECT operation_type,status,resolved_at=accepted_at
        FROM runtime.operation_ledger ORDER BY operation_type
    """).stdout.strip().splitlines() == [
        "branch_create|accepted|t",
        "conversation_create|accepted|t",
        "project_create|accepted|t",
    ]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "method,resource,field,mode",
    [
        ("post", "projects", "name", None),
        ("post", "projects", "description", None),
        ("patch", "project", "name", None),
        ("patch", "project", "description", None),
        ("post", "conversations", "title", None),
        ("patch", "conversation", "title", None),
        ("post", "branch", "title", "after_revision"),
        ("post", "branch", "title", "replace_message"),
    ],
)
async def test_t11_http_null_text_rejected_without_domain_or_ledger_changes(
    t11_http,
    method,
    resource,
    field,
    mode,
):
    h, rows = t11_http, t11_http.cases
    state_sql = """
        SELECT jsonb_agg(to_jsonb(p) ORDER BY project_id) FROM archive.projects p;
        SELECT jsonb_agg(to_jsonb(c) ORDER BY conversation_id) FROM archive.conversations c;
        SELECT count(*) FROM archive.messages;
        SELECT count(*) FROM archive.message_revisions;
        SELECT count(*) FROM archive.conversation_branch_revisions;
        SELECT jsonb_agg(to_jsonb(o) ORDER BY operation_type,idempotency_key)
            FROM runtime.operation_ledger o;
    """
    before = rows.actor(state_sql).stdout
    body = {"name": "Synthetic"} if resource == "projects" else {}
    if resource in ("conversation", "branch"):
        body["expected_conversation_version"] = 1
    if resource == "branch":
        body.update(mode=mode, source_revision_id=rows.revision)
    body[field] = "invalid\x00synthetic"
    path = {
        "project": f"projects/{rows.project}",
        "conversation": f"conversations/{rows.conversation}",
        "branch": f"conversations/{rows.conversation}/branches",
    }.get(resource, resource)
    headers = {"Idempotency-Key": "null-text-boundary"}
    response = await getattr(h.client, method)(path, json=body, headers=headers)
    assert response.status_code == 422
    t11_validate("Error", response.json())
    assert response.json()["error"]["code"] == "invalid_request"
    assert response.json()["error"]["details"] == {}
    assert "synthetic" not in response.text
    assert rows.actor(state_sql).stdout == before

    # A healthy storage boundary still accepts other controls and Unicode,
    # preserving exact text. Reusing a rejected create key is safe: no acceptance
    # was written for the invalid request.
    body[field] = "Valid\n\t\ré🌿"
    valid = await getattr(h.client, method)(path, json=body, headers=headers)
    assert valid.status_code == (201 if method == "post" else 200)
    assert valid.json()[field] == body[field]
    assert rows.actor(
        "SELECT count(*) FROM runtime.operation_ledger"
    ).stdout.strip() == ("1" if method == "post" else "0")


# T12 uses the same migrated disposable stack and real T09 authenticated owners.
@pytest_asyncio.fixture
async def t12_http(t11_http):
    return t11_http


def t12_body(text="Synthetic é e\u0301 中文 🌿\t\r\n", version=1, **extra):
    return {
        "content": {"format": "text/v1", "text": text},
        "expected_conversation_version": version,
        **extra,
    }


def t12_state(rows):
    # Metadata only: no prompt, credential or personal-content evidence artifact.
    return rows.actor("""
        SELECT conversation_id,conversation_version,updated_at FROM archive.conversations
            ORDER BY conversation_id;
        SELECT count(*) FROM archive.messages;
        SELECT count(*) FROM archive.message_revisions;
        SELECT count(*) FROM runtime.model_runs;
        SELECT to_jsonb(l) FROM runtime.operation_ledger l ORDER BY operation_type,idempotency_key;
    """).stdout


async def t12_post(h, body=None, key="synthetic-t12-key", conversation=None):
    return await h.client.post(
        f"conversations/{conversation or h.cases.conversation}/messages",
        content=json.dumps(
            t12_body() if body is None else body, ensure_ascii=True
        ).encode("utf-8"),
        headers={"Idempotency-Key": key, "Content-Type": "application/json"},
    )


@pytest.mark.asyncio
async def test_t12_http_atomic_unicode_submission_and_durable_replay(t12_http):
    h, rows = t12_http, t12_http.cases
    assert rows.database.sql(
        "SHOW server_encoding; SHOW client_encoding"
    ).stdout.splitlines() == ["UTF8", "UTF8"]
    response = await t12_post(h)
    assert response.status_code == 201, response.text
    body = response.json()
    t11_validate("AcceptedRun", body)
    assert body["conversation_version"] == 2
    assert (
        uuid.UUID(body["run_id"]).version == uuid.UUID(body["message_id"]).version == 7
    )
    async with rows.archive.transaction(rows.session) as unit:
        history = await rows.service(unit).history(uuid.UUID(rows.conversation))
        message = history.items[-1]
        assert message.content_text == t12_body()["content"]["text"]
        assert message.ordinal == 2 and message.role == "user"
        assert message.revision_id.version == 7
        assert (
            await unit.conversations.get(uuid.UUID(rows.conversation))
        ).active_run_id == uuid.UUID(body["run_id"])
        run = (
            (
                await unit.connection.execute(
                    text(
                        "SELECT status,model_config_id,input_message_id FROM runtime.model_runs WHERE run_id=:run"
                    ),
                    {"run": uuid.UUID(body["run_id"])},
                )
            )
            .mappings()
            .one()
        )
        assert run == {
            "status": "pending",
            "model_config_id": "synthetic-t12-model",
            "input_message_id": uuid.UUID(body["message_id"]),
        }
        assert (
            await unit.connection.execute(text("SELECT count(*) FROM runtime.jobs"))
        ).scalar_one() == 0
    before = t12_state(rows)
    # A separately composed application owns new pools and different model
    # configuration. Recovery must use only the durable original acceptance.
    restarted = create_app(
        auth_url=h.services.auth_database.engine.url,
        api_url=rows.archive.engine.url,
        cli_authority="127.0.0.1:8000",
        default_model_config_id="replacement-default",
        enabled_model_config_ids=frozenset({"replacement-default"}),
    )
    async with (
        restarted.router.lifespan_context(restarted),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=restarted),
            base_url="http://127.0.0.1:8000/api/v1/",
            headers=h.client.headers,
        ) as recovered,
    ):
        replay = await recovered.post(
            f"conversations/{rows.conversation}/messages",
            json=t12_body(),
            headers={"Idempotency-Key": "synthetic-t12-key"},
        )
        assert replay.status_code == 201 and replay.json() == body
    for _ in range(2):
        replay = await t12_post(h)
        assert replay.status_code == 201 and replay.json() == body
    assert t12_state(rows) == before
    for changed in (
        t12_body("Different"),
        t12_body(version=2),
        t12_body(model_config_id="other"),
    ):
        conflict = await t12_post(h, changed)
        assert conflict.status_code == 409
        assert conflict.json()["error"]["code"] == "idempotency_key_conflict"
    assert t12_state(rows) == before


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "value,status",
    [
        ("\x00", 422),
        ("a\x00b", 422),
        ("\ud800", 422),
        ("\udfff", 422),
        ("x" * 1048577, 413),
        ("é" * 524289, 413),
        ("🌿" * 262145, 413),
    ],
    ids=[
        "nul",
        "embedded-nul",
        "high-surrogate",
        "low-surrogate",
        "ascii-overflow",
        "unicode-overflow",
        "astral-overflow",
    ],
)
async def test_t12_http_rejected_text_has_no_archive_or_ledger_side_effects(
    t12_http, value, status
):
    h, rows = t12_http, t12_http.cases
    before = t12_state(rows)
    response = await t12_post(h, t12_body(value))
    assert response.status_code == status
    t11_validate("Error", response.json())
    assert response.json()["error"]["code"] == (
        "invalid_request" if status == 422 else "payload_too_large"
    )
    assert t12_state(rows) == before
    # Rejected requests never reserve the key or alter the original expected version.
    assert (await t12_post(h)).status_code == 201


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "value",
    ["", "\t\r\n", "\x01\x1f\x7f", "e\u0301 é 中文 🌿", "x" * 1048576, "🌿" * 262144],
    ids=["empty", "whitespace", "controls", "unicode", "ascii-limit", "astral-limit"],
)
async def test_t12_http_preserves_canonical_unicode_and_exact_byte_boundary(
    t12_http, value
):
    h, rows = t12_http, t12_http.cases
    response = await t12_post(h, t12_body(value))
    assert response.status_code == 201, response.text
    async with rows.archive.transaction(rows.session) as unit:
        record = (
            await unit.connection.execute(
                text(
                    "SELECT r.content_text,octet_length(r.content_text),r.content_hash="
                    "sha256(convert_to(r.content_text,'UTF8')) FROM archive.message_revisions r "
                    "WHERE message_id=:message"
                ),
                {"message": uuid.UUID(response.json()["message_id"])},
            )
        ).one()
        assert record == (value, len(value.encode("utf-8")), True)


@pytest.mark.asyncio
@pytest.mark.parametrize("mode", ["duplicate", "different-payload", "different-key"])
async def test_t12_competing_submissions_commit_one_atomic_identity(t12_http, mode):
    h, rows = t12_http, t12_http.cases
    first, second = await asyncio.gather(
        t12_post(h),
        t12_post(
            h,
            t12_body("Changed") if mode == "different-payload" else None,
            key="different-key" if mode == "different-key" else "synthetic-t12-key",
        ),
    )
    if mode == "duplicate":
        assert first.status_code == second.status_code == 201
        assert first.json() == second.json()
    else:
        assert sorted([first.status_code, second.status_code]) == [201, 409]
        conflict = next(r for r in (first, second) if r.status_code == 409)
        assert conflict.json()["error"]["code"] == (
            "idempotency_key_conflict"
            if mode == "different-payload"
            else "conversation_version_conflict"
        )
    assert rows.actor(
        "SELECT count(*) FROM archive.messages; SELECT count(*) FROM archive.message_revisions; SELECT count(*) FROM runtime.model_runs; SELECT count(*) FROM runtime.operation_ledger"
    ).stdout.splitlines() == ["2", "2", "1", "1"]
    assert (
        rows.actor(
            f"SELECT conversation_version FROM archive.conversations WHERE conversation_id='{rows.conversation}'"
        ).stdout.strip()
        == "2"
    )


@pytest.mark.asyncio
async def test_t12_active_run_stale_version_and_consecutive_user_messages(t12_http):
    from mimir_backend.message_postgres import PostgresMessageSubmissions

    h, rows = t12_http, t12_http.cases
    accepted = await t12_post(h)
    assert accepted.status_code == 201
    before = t12_state(rows)
    for version, code in (
        (1, "conversation_version_conflict"),
        (2, "active_run_conflict"),
    ):
        conflict = await t12_post(h, t12_body(version=version), key="new-request-key")
        assert conflict.status_code == 409 and conflict.json()["error"]["code"] == code
        assert t12_state(rows) == before
    # Even if an uncoordinated runtime writer wins after the precheck, the SQL
    # unique index is authoritative and its conflict rolls back the new message.
    with patch.object(PostgresMessageSubmissions, "has_active_run", return_value=False):
        conflict = await t12_post(h, t12_body(version=2), key="new-request-key")
        assert conflict.status_code == 409
        assert conflict.json()["error"]["code"] == "active_run_conflict"
    assert t12_state(rows) == before
    rows.owner(
        f"UPDATE runtime.model_runs SET cancellation_requested=true WHERE run_id='{accepted.json()['run_id']}'"
    )
    assert (await t12_post(h, t12_body(version=2), key="new-request-key")).json()[
        "error"
    ]["code"] == "active_run_conflict"
    rows.owner(rows.finish_sql("failed", run=accepted.json()["run_id"]))
    again = await t12_post(h, t12_body(version=2), key="new-request-key")
    assert again.status_code == 201 and again.json()["conversation_version"] == 3
    assert rows.actor(
        "SELECT role,ordinal FROM archive.messages ORDER BY ordinal"
    ).stdout.splitlines() == ["user|1", "user|2", "user|3"]


@pytest.mark.asyncio
async def test_t12_owner_isolation_path_fingerprint_and_established_fences(t12_http):
    h, rows = t12_http, t12_http.cases
    accepted = await t12_post(h)
    assert accepted.status_code == 201
    target = f"conversations/{rows.conversation}/messages"
    foreign = await h.foreign.post(
        target, json=t12_body(), headers={"Idempotency-Key": "synthetic-t12-key"}
    )
    assert foreign.status_code == 404
    assert (await t12_post(h, conversation=uuid.uuid7())).status_code == 404
    other = (
        await h.client.post(
            "conversations", json={}, headers={"Idempotency-Key": "other-conversation"}
        )
    ).json()
    conflict = await t12_post(h, conversation=other["conversation_id"])
    assert (
        conflict.status_code == 409
        and conflict.json()["error"]["code"] == "idempotency_key_conflict"
    )
    foreign_conversation = (
        await h.foreign.post(
            "conversations", json={}, headers={"Idempotency-Key": "other-conversation"}
        )
    ).json()
    independent = await h.foreign.post(
        f"conversations/{foreign_conversation['conversation_id']}/messages",
        json=t12_body(),
        headers={"Idempotency-Key": "synthetic-t12-key"},
    )
    assert (
        independent.status_code == 201
        and independent.json()["run_id"] != accepted.json()["run_id"]
    )
    child = await rows.branch()
    rows.fence(rows.conversation)
    before = t12_state(rows)
    for conversation in (rows.conversation, child.conversation_id):
        assert (await t12_post(h, conversation=conversation)).status_code == 404
    assert t12_state(rows) == before
    assert (
        rows.database.sql(
            "SELECT run_id FROM runtime.model_runs; SELECT run_id FROM runtime.operation_ledger",
            "mimir_api",
        ).stdout.strip()
        == ""
    )
    assert (
        rows.database.sql(
            "SET row_security=off; SELECT run_id FROM runtime.operation_ledger",
            "mimir_api",
            check=False,
        ).returncode
        != 0
    )


@pytest.mark.asyncio
async def test_t12_branch_append_uses_dense_local_and_visible_ordinals(t12_http):
    h, rows = t12_http, t12_http.cases
    child = await rows.branch()
    response = await t12_post(h, conversation=child.conversation_id)
    assert response.status_code == 201
    async with rows.archive.transaction(rows.session) as unit:
        history = await rows.service(unit).history(child.conversation_id)
        assert [m.ordinal for m in history.items] == [1, 2]
        assert history.items[0].revision_id == uuid.UUID(rows.revision)
        assert history.items[1].message_id == uuid.UUID(response.json()["message_id"])
    assert (
        rows.actor(
            f"SELECT ordinal FROM archive.messages WHERE conversation_id='{child.conversation_id}'"
        ).stdout.strip()
        == "1"
    )
    assert (
        rows.actor(
            f"SELECT conversation_version FROM archive.conversations WHERE conversation_id='{rows.conversation}'"
        ).stdout.strip()
        == "1"
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "table,deferred",
    [
        ("archive.message_revisions", False),
        ("runtime.model_runs", False),
        ("runtime.operation_ledger", False),
        ("runtime.operation_ledger", True),
    ],
)
async def test_t12_real_insert_and_commit_failures_rollback_every_artifact(
    t12_http, table, deferred
):
    h, rows = t12_http, t12_http.cases
    before = t12_state(rows)
    function = "runtime.t12_reject_" + uuid.uuid4().hex
    trigger = "t12_reject_insert"
    rows.database.sql(f"""
        CREATE FUNCTION {function}() RETURNS trigger LANGUAGE plpgsql AS $body$
        BEGIN IF NEW.user_id='{rows.user}' THEN RAISE EXCEPTION 'synthetic T12 rollback' USING ERRCODE='23514'; END IF; RETURN NEW; END $body$;
        CREATE {"CONSTRAINT" if deferred else ""} TRIGGER {trigger}
        {"AFTER" if deferred else "BEFORE"} INSERT ON {table}
        {"DEFERRABLE INITIALLY DEFERRED" if deferred else ""}
        FOR EACH ROW EXECUTE FUNCTION {function}();
    """)
    try:
        response = await t12_post(h)
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "dependency_unavailable"
        assert t12_state(rows) == before
    finally:
        rows.database.sql(
            f"DROP TRIGGER {trigger} ON {table}; DROP FUNCTION {function}()"
        )
    assert (await t12_post(h)).status_code == 201


@pytest.mark.asyncio
async def test_t12_expiry_boundary_tombstone_unresolved_evidence_and_fingerprint_conflict(
    t12_http,
):
    from mimir_backend.message_postgres import PostgresMessageSubmissions

    h, rows = t12_http, t12_http.cases
    accepted = await t12_post(h)
    assert accepted.status_code == 201
    expiry = datetime.fromisoformat(
        rows.actor(
            "SELECT retained_until FROM runtime.operation_ledger WHERE operation_type='message_submit'"
        ).stdout.strip()
    )
    before = t12_state(rows)
    for instant in (
        expiry - timedelta(microseconds=1),
        expiry,
        expiry + timedelta(days=15),
        expiry + timedelta(days=31),
    ):

        def repository(sql, clock, instant=instant):
            return PostgresMessageSubmissions(sql, FixedArchiveClock(instant))

        with patch(
            "mimir_backend.message_http.PostgresMessageSubmissions",
            side_effect=repository,
        ):
            response = await t12_post(h)
            assert response.status_code == (201 if instant < expiry else 410)
            if instant < expiry:
                assert response.json() == accepted.json()
            else:
                assert response.json()["error"]["code"] == "operation_expired"
            changed = await t12_post(h, t12_body("Changed"))
            assert (
                changed.status_code == 409
                and changed.json()["error"]["code"] == "idempotency_key_conflict"
            )
        assert t12_state(rows) == before


@pytest.mark.asyncio
async def test_t12_model_selection_rejection_override_and_replay_after_config_change(
    t12_http,
):
    from mimir_backend.message_submit import (
        ConfiguredSubmissionModels,
        InvalidSubmissionModel,
    )

    h, rows = t12_http, t12_http.cases
    before = t12_state(rows)
    for model in ("unknown", "disabled", "", "bad\x00id", "\ud800", None):
        response = await t12_post(h, t12_body(model_config_id=model))
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "invalid_request"
        assert t12_state(rows) == before
    body = t12_body(model_config_id="synthetic-override")
    accepted = await t12_post(h, body)
    assert accepted.status_code == 201
    assert (
        rows.actor("SELECT model_config_id FROM runtime.model_runs").stdout.strip()
        == "synthetic-override"
    )
    before = t12_state(rows)
    with patch.object(
        ConfiguredSubmissionModels, "resolve", side_effect=InvalidSubmissionModel
    ):
        replay = await t12_post(h, body)
        assert replay.status_code == 201 and replay.json() == accepted.json()
    assert t12_state(rows) == before


@pytest.mark.asyncio
@pytest.mark.parametrize("account_state", ["disabled", "fenced"])
async def test_t12_inactive_or_fenced_account_cannot_submit_or_replay(
    t12_http, account_state
):
    h, rows = t12_http, t12_http.cases
    assert (await t12_post(h)).status_code == 201
    if account_state == "disabled":
        rows.database.sql(
            f"UPDATE archive.users SET status='disabled' WHERE user_id='{rows.user}'"
        )
    else:
        rows.account_fence("fenced")
    before = t12_state(rows)
    assert (await t12_post(h)).status_code == 401
    assert t12_state(rows) == before


@pytest.mark.asyncio
async def test_t12_browser_mutations_require_csrf_and_origin_without_side_effects(
    t12_http,
):
    h, rows = t12_http, t12_http.cases
    login = await h.web.post(
        "auth/login",
        json={
            "username": h.services.username,
            "password": h.services.password,
            "client_type": "web",
        },
        headers={"Origin": "https://browser.invalid", "X-Mimir-CSRF": "1"},
    )
    assert login.status_code == 201
    path = f"conversations/{rows.conversation}/messages"
    before = t12_state(rows)
    for headers in (
        {},
        {"Origin": "https://foreign.invalid", "X-Mimir-CSRF": "1"},
        {"Origin": "https://browser.invalid"},
    ):
        response = await h.web.post(
            path,
            json=t12_body(),
            headers={"Idempotency-Key": "synthetic-t12-key", **headers},
        )
        assert response.status_code == 403
        assert t12_state(rows) == before
    response = await h.web.post(
        path,
        json=t12_body(),
        headers={
            "Origin": "https://browser.invalid",
            "X-Mimir-CSRF": "1",
            "Idempotency-Key": "synthetic-t12-key",
        },
    )
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_t12_distinct_conversations_accept_concurrently(t12_http):
    h = t12_http
    other = await h.client.post(
        "conversations", json={}, headers={"Idempotency-Key": "another-conversation"}
    )
    assert other.status_code == 201
    responses = await asyncio.gather(
        t12_post(h),
        t12_post(
            h, conversation=other.json()["conversation_id"], key="another-message-key"
        ),
    )
    assert all(r.status_code == 201 for r in responses)
    assert responses[0].json()["run_id"] != responses[1].json()["run_id"]


# T16 exercises the worker role and actual T12 durable submissions. Temporary
# standalone rows model already accepted work without adding T21 submission.
class T16Counter:
    def count(self, tokenizer_id, value):
        assert tokenizer_id == "synthetic-t16-tokenizer"
        return TokenCount(len(value), CountMode.EXACT)


class T16Provider:
    def __init__(self, *events, before_terminal=None):
        self.events = events
        self.before_terminal = before_terminal
        self.requests = []
        self.closed = 0

    async def stream(self, request, cancellation):
        self.requests.append(request)
        try:
            for event in self.events:
                yield event
            if self.before_terminal is not None:
                await self.before_terminal()
        finally:
            self.closed += 1


class T16Harness:
    def __init__(self, http, *, events=None):
        self.http = http
        self.rows = http.cases
        self.url = http.services.auth_database.engine.url.set(
            username="mimir_worker",
            password=self.rows.database.passwords["mimir_worker"].read_text().strip(),
        )
        self.events = events
        self.store = self.new_store()
        self.registry = ModelRegistry(
            (
                ProviderConfiguration(
                    provider_config_id="synthetic-inference", endpoint="synthetic"
                ),
            ),
            (
                ModelConfiguration(
                    model_config_id="synthetic-t12-model",
                    provider_config_id="synthetic-inference",
                    model_id="synthetic",
                    tokenizer_id="synthetic-t16-tokenizer",
                    context_tokens=2_000_000,
                    max_output_tokens=4,
                    capabilities=frozenset({Capability.STREAMING, Capability.USAGE}),
                ),
            ),
            "synthetic-t12-model",
        )
        self.assembler = WorkingContextAssembler(
            "Trusted synthetic guidance", ContextPolicy(1, 0, 0, 0, 0), T16Counter()
        )

    def new_store(self):
        return PostgresRunStore(
            self.url, UUID7IDs(), "synthetic-memory", events=self.events
        )

    def executor(self, provider, *, store=None, heartbeat=30):
        return RunExecutor(
            self.store if store is None else store,
            self.registry,
            InferenceService(self.registry, {"synthetic-inference": provider}),
            self.assembler,
            heartbeat_seconds=heartbeat,
        )

    async def submit(self, *, conversation=None, key="synthetic-t16-key"):
        result = await t12_post(self.http, conversation=conversation, key=key)
        assert result.status_code == 201, result.text
        body = result.json()
        return RunTarget(uuid.UUID(self.rows.user), uuid.UUID(body["run_id"])), body

    def standalone(self):
        target = RunTarget(uuid.UUID(self.rows.user), uuid.uuid7())
        self.rows.actor(f"""
            INSERT INTO runtime.model_runs (run_id,user_id,kind,model_config_id,input_text)
            VALUES ('{target.run_id}','{target.owner_id}','standalone','synthetic-t12-model','temporary synthetic');
            {self.rows.operation_sql(f"synthetic-t16-{target.run_id}", target.run_id, "standalone_submit")}
        """)
        return target

    def expire(self, target):
        self.rows.actor(
            "UPDATE runtime.model_runs SET lease_expires_at=clock_timestamp()-interval '1 second' "
            f"WHERE run_id='{target.run_id}'",
            role="worker",
        )

    def record(self, target):
        return json.loads(
            self.rows.actor(f"""
            SELECT row_to_json(r) FROM runtime.model_runs r WHERE run_id='{target.run_id}'
        """).stdout
        )

    def state(self):
        return self.rows.actor("""
            SELECT count(*) FROM archive.conversations;
            SELECT count(*) FROM archive.messages;
            SELECT count(*) FROM archive.message_revisions;
            SELECT count(*) FROM runtime.jobs;
            SELECT count(*) FROM runtime.memory_ingestions;
        """).stdout.splitlines()

    async def checkpointed_lease(self, target, delta="synthetic partial"):
        lease = await self.store.claim(target)
        assert not isinstance(lease, str)
        context = await self.store.load_context(lease)
        async with contextlib.aclosing(context.history) as history:
            diagnostics = (
                await self.assembler.assemble_run_history(
                    context.inputs,
                    self.registry.model(),
                    history,
                    reserved_output_tokens=4,
                )
            ).diagnostics
        assert not await self.store.begin_attempt(
            lease, "synthetic-inference", diagnostics
        )
        await self.store.checkpoint(lease, 0, delta)
        return lease


@pytest_asyncio.fixture
async def t16(t12_http):
    harness = T16Harness(t12_http)
    try:
        yield harness
    finally:
        await harness.store.close()


@pytest.mark.asyncio
async def test_t16_conversational_finalization_uses_exact_revision_pair_and_canonical_unicode(
    t16,
):
    rows = t16.rows
    child = await rows.branch()
    target, accepted = await t16.submit(conversation=child.conversation_id)
    provider = T16Provider(
        TextDelta(text="é e\u0301 "),
        TextDelta(text="中文 🌿\n\t"),
        Usage(input_tokens=9, output_tokens=2),
        Completed(),
    )
    assert await t16.executor(provider).execute(target) == "completed"
    assert await t16.executor(provider).execute(target) == "completed"
    assert len(provider.requests) == provider.closed == 1
    trusted, assembled = provider.requests[0].request.prompt.split("\n", 1)
    assert trusted == "Trusted synthetic guidance"
    blocks = json.loads(assembled)
    assert [block["kind"] for block in blocks] == ["project", "history", "user_input"]
    assert blocks[1]["source_id"] == rows.revision
    assert blocks[2]["text"] == t12_body()["content"]["text"]
    async with rows.archive.transaction(rows.session) as unit:
        history = (await rows.service(unit).history(child.conversation_id)).items
        detail = await unit.conversations.get(child.conversation_id)
        parent = await unit.conversations.get(uuid.UUID(rows.conversation))
    assert parent.conversation_version == 1
    assert detail.conversation_version == accepted["conversation_version"] + 1
    assert detail.active_run_id is None
    assert [item.ordinal for item in history] == [1, 2, 3]
    assert history[1].message_id == uuid.UUID(accepted["message_id"])
    assert history[2].role == "assistant"
    assert history[2].content_text == "é e\u0301 中文 🌿\n\t"
    assert history[2].message_id.version == history[2].revision_id.version == 7
    assert (run := t16.record(target))["checkpoint_text"] == history[2].content_text
    assert run["checkpoint_sequence"] == 2
    assert run["assistant_message_id"] == str(history[2].message_id)
    assert run["execution_token"] is run["lease_expires_at"] is None
    assert not run["cancellation_requested"]
    assert (
        rows.actor(
            f"SELECT outcome,output_visible,input_tokens,output_tokens FROM runtime.model_run_attempts WHERE run_id='{target.run_id}'"
        ).stdout.strip()
        == "completed|t|9|2"
    )
    ingestion_sql = f"""
        SELECT row_to_json(i), j.payload, j.status
        FROM runtime.memory_ingestions i JOIN runtime.jobs j USING (user_id,job_id)
        WHERE i.run_id='{target.run_id}' AND j.job_type='memory_ingest'
    """
    record, payload, job_status = rows.actor(ingestion_sql).stdout.strip().split("|")
    payload = json.loads(payload)
    assert job_status == "pending"
    assert payload == {
        "event_version": 1,
        "user_id": rows.user,
        "project_id": rows.project,
        "conversation_id": str(child.conversation_id),
        "user_revision_id": str(history[1].revision_id),
        "assistant_revision_id": str(history[2].revision_id),
        "run_id": str(target.run_id),
        "committed_at": datetime.fromisoformat(run["completed_at"])
        .isoformat()
        .replace("+00:00", "Z"),
        "provider_config_id": "synthetic-memory",
    }
    assert json.loads(record)["user_revision_id"] == payload["user_revision_id"]
    assert (
        json.loads(record)["assistant_revision_id"] == payload["assistant_revision_id"]
    )
    assert (
        rows.actor(
            f"SELECT status,conversation_version FROM runtime.operation_ledger WHERE run_id='{target.run_id}'"
        ).stdout.strip()
        == f"completed|{accepted['conversation_version']}"
    )
    diagnostic = json.loads(
        rows.actor(f"""
        SELECT row_to_json(d) FROM runtime.context_assembly_records d WHERE run_id='{target.run_id}'
    """).stdout
    )
    assert diagnostic["policy_version"] == "mimir-context-v1"
    assert diagnostic["selected_revision_ids"] == [rows.revision]
    assert "text" not in diagnostic and "prompt" not in diagnostic
    replay = await t12_post(
        t16.http, conversation=child.conversation_id, key="synthetic-t16-key"
    )
    assert replay.status_code == 201 and replay.json() == accepted


@pytest.mark.asyncio
async def test_t16_standalone_keeps_result_and_checkpoints_operational(t16):
    target = t16.standalone()
    before = t16.state()
    provider = T16Provider(TextDelta(text="résultat 🌿"), Completed())
    assert await t16.executor(provider).execute(target) == "completed"
    run = t16.record(target)
    assert run["final_text"] == run["checkpoint_text"] == "résultat 🌿"
    assert run["conversation_id"] is run["assistant_message_id"] is None
    assert datetime.fromisoformat(run["result_expires_at"]) - datetime.fromisoformat(
        run["completed_at"]
    ) == timedelta(hours=168)
    assert t16.state() == before
    assert json.loads(provider.requests[0].request.prompt.split("\n", 1)[1]) == [
        {
            "kind": "user_input",
            "source_id": "current",
            "text": "temporary synthetic",
            "trust": "untrusted",
        }
    ]
    assert (
        t16.rows.actor(
            f"SELECT status FROM runtime.operation_ledger WHERE run_id='{target.run_id}'"
        ).stdout.strip()
        == "completed"
    )


@pytest.mark.asyncio
async def test_t16_running_checkpoint_cancel_and_separate_owner_scoped_claim(t16):
    target, accepted = await t16.submit()
    entered = asyncio.Event()

    async def pause():
        entered.set()
        await asyncio.Event().wait()

    provider = T16Provider(
        TextDelta(text="visible synthetic partial"), before_terminal=pause
    )
    runner = asyncio.create_task(t16.executor(provider, heartbeat=1).execute(target))
    try:
        await asyncio.wait_for(entered.wait(), timeout=15)
        expected = t16.record(target)
        assert expected["status"] == "running"
        assert expected["checkpoint_text"] == "visible synthetic partial"
        assert expected["checkpoint_sequence"] == 1
        assert (
            t16.rows.database.sql("""
            SELECT count(*) FROM pg_stat_activity WHERE usename='mimir_worker'
            AND state='idle in transaction'
        """).stdout.strip()
            == "0"
        )
        other = T16Provider(Completed())
        second = t16.new_store()
        try:
            assert await t16.executor(other, store=second).execute(target) == "running"
        finally:
            await second.close()
        assert other.requests == []
        duplicate = await t12_post(
            t16.http,
            body=t12_body(version=accepted["conversation_version"]),
            key="second-t16-submit",
        )
        assert duplicate.status_code == 409
        assert duplicate.json()["error"]["code"] == "active_run_conflict"
        before = t16.state()
        # The API writer may briefly wait for a worker heartbeat row lock.
        # Keep the event loop running so that heartbeat can commit.
        await asyncio.to_thread(
            t16.rows.actor,
            f"UPDATE runtime.model_runs SET cancellation_requested=true WHERE run_id='{target.run_id}'",
        )
        assert await asyncio.wait_for(runner, timeout=15) == "cancelled"
    finally:
        runner.cancel()
        await asyncio.gather(runner, return_exceptions=True)
    assert provider.closed == 1
    run = t16.record(target)
    assert run["status"] == "cancelled"
    assert run["checkpoint_text"] == expected["checkpoint_text"]
    assert run["checkpoint_sequence"] == expected["checkpoint_sequence"]
    assert not run["cancellation_requested"]
    assert t16.state() == before
    assert (
        t16.rows.actor(
            f"SELECT outcome,output_visible FROM runtime.model_run_attempts WHERE run_id='{target.run_id}'"
        ).stdout.strip()
        == "cancelled|t"
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("standalone", (False, True))
async def test_t16_pending_cancellation_wins_without_creating_attempt(t16, standalone):
    target = t16.standalone() if standalone else (await t16.submit())[0]
    before = t16.state()
    t16.rows.actor(
        f"UPDATE runtime.model_runs SET cancellation_requested=true WHERE run_id='{target.run_id}'"
    )
    provider = T16Provider(Completed())
    assert await t16.executor(provider).execute(target) == "cancelled"
    assert await t16.executor(provider).execute(target) == "cancelled"
    run = t16.record(target)
    assert run["status"] == "cancelled" and not run["cancellation_requested"]
    assert run["started_at"] is run["execution_token"] is None
    assert (
        t16.rows.actor(
            f"SELECT count(*) FROM runtime.model_run_attempts WHERE run_id='{target.run_id}'"
        ).stdout.strip()
        == "0"
    )
    assert t16.state() == before
    assert provider.requests == []


@pytest.mark.asyncio
@pytest.mark.parametrize("standalone", (False, True))
async def test_t16_expired_executor_is_fenced_and_restart_never_replays(
    t16, standalone
):
    target = t16.standalone() if standalone else (await t16.submit())[0]
    lease = await t16.checkpointed_lease(target)
    before = t16.state()
    with pytest.raises(RunLeaseLost):
        await t16.store.checkpoint(
            replace(lease, token=uuid.uuid7()), 1, "mismatched token"
        )
    with pytest.raises(RunLeaseLost):
        await t16.store.finish(
            replace(lease, generation=lease.generation + 1), Completed()
        )
    t16.expire(target)
    with pytest.raises(RunLeaseLost):
        await t16.store.renew(lease)
    with pytest.raises(RunLeaseLost):
        await t16.store.checkpoint(lease, 1, "late synthetic delta")
    with pytest.raises(RunLeaseLost):
        await t16.store.finish(lease, Completed())
    provider = T16Provider(Completed())
    recovered = t16.new_store()
    try:
        assert (
            await t16.executor(provider, store=recovered).execute(target)
            == "interrupted"
        )
        assert (
            await t16.executor(provider, store=recovered).execute(target)
            == "interrupted"
        )
        with pytest.raises(RunSettled, match="interrupted"):
            await t16.store.finish(lease, Completed())
    finally:
        await recovered.close()
    assert provider.requests == []
    run = t16.record(target)
    assert run["status"] == "interrupted"
    assert (
        run["checkpoint_text"] == "synthetic partial"
        and run["checkpoint_sequence"] == 1
    )
    assert run["execution_generation"] == lease.generation
    assert run["execution_token"] is run["lease_expires_at"] is None
    assert (
        t16.rows.actor(
            f"SELECT outcome,output_visible FROM runtime.model_run_attempts WHERE run_id='{target.run_id}'"
        ).stdout.strip()
        == "interrupted|t"
    )
    assert t16.state() == before


@pytest.mark.asyncio
@pytest.mark.parametrize("first", ("race", "completed", "cancelled"))
async def test_t16_competing_completion_and_cancellation_have_one_terminal_commit(
    t16, first
):
    target, _ = await t16.submit()
    lease = await t16.checkpointed_lease(target)
    t16.rows.actor(
        f"UPDATE runtime.model_runs SET cancellation_requested=true WHERE run_id='{target.run_id}'"
    )
    before = list(map(int, t16.state()))
    second = t16.new_store()

    async def finish(store, terminal):
        try:
            return "winner", await store.finish(lease, terminal)
        except RunSettled as settled:
            return "settled", settled.state

    try:
        if first == "race":
            outcomes = await asyncio.wait_for(
                asyncio.gather(
                    finish(t16.store, Completed()), finish(second, Cancelled())
                ),
                timeout=15,
            )
        else:
            winner, loser = (
                (Completed(), Cancelled())
                if first == "completed"
                else (Cancelled(), Completed())
            )
            outcomes = [await finish(t16.store, winner), await finish(second, loser)]
    finally:
        await second.close()
    run = t16.record(target)
    winning_state = run["status"]
    assert sorted(outcomes) == [("settled", winning_state), ("winner", winning_state)]
    if first != "race":
        assert winning_state == first
    assert (
        winning_state in {"completed", "cancelled"}
        and not run["cancellation_requested"]
    )
    increments = [0, 1, 1, 1, 1] if winning_state == "completed" else [0] * 5
    assert list(map(int, t16.state())) == [
        value + delta for value, delta in zip(before, increments, strict=True)
    ]


@pytest.mark.asyncio
@pytest.mark.parametrize("deferred", (False, True))
async def test_t16_real_finalization_failure_rolls_back_entire_commit(t16, deferred):
    target, accepted = await t16.submit()
    lease = await t16.checkpointed_lease(target)
    before = t12_state(t16.rows)
    counts = t16.state()
    table = "runtime.memory_ingestions"
    function = "runtime.t16_reject_" + uuid.uuid4().hex
    trigger = "t16_reject_insert"
    t16.rows.database.sql(f"""
        CREATE FUNCTION {function}() RETURNS trigger LANGUAGE plpgsql AS $body$
        BEGIN IF NEW.user_id='{t16.rows.user}' THEN RAISE EXCEPTION 'synthetic T16 rollback' USING ERRCODE='23514'; END IF; RETURN NEW; END $body$;
        CREATE {"CONSTRAINT" if deferred else ""} TRIGGER {trigger}
        {"AFTER" if deferred else "BEFORE"} INSERT ON {table}
        {"DEFERRABLE INITIALLY DEFERRED" if deferred else ""}
        FOR EACH ROW EXECUTE FUNCTION {function}();
    """)
    try:
        with pytest.raises(RunStorageError, match="^Run storage unavailable$"):
            await t16.store.finish(lease, Completed())
        assert t16.state() == counts and t12_state(t16.rows) == before
        run = t16.record(target)
        assert run["status"] == "running"
        assert run["checkpoint_text"] == "synthetic partial"
        assert run["assistant_message_id"] is None
        assert (
            t16.rows.actor(
                f"SELECT completed_at IS NULL FROM runtime.model_run_attempts WHERE run_id='{target.run_id}'"
            ).stdout.strip()
            == "t"
        )
        assert (
            t16.rows.actor(
                f"SELECT status,resolved_at IS NULL,conversation_version FROM runtime.operation_ledger WHERE run_id='{target.run_id}'"
            ).stdout.strip()
            == f"accepted|t|{accepted['conversation_version']}"
        )
    finally:
        t16.rows.database.sql(
            f"DROP TRIGGER {trigger} ON {table}; DROP FUNCTION {function}()"
        )
    # An active executor can retry the same durable transaction without new inference.
    assert await t16.store.finish(lease, Completed()) == "completed"


@pytest.mark.asyncio
@pytest.mark.parametrize("fence", ("ancestor", "account", "inactive"))
async def test_t16_owner_scope_and_established_fences_prevent_execution_and_finalization(
    t16, fence
):
    child = await t16.rows.branch()
    target, _ = await t16.submit(conversation=child.conversation_id)
    standalone = t16.standalone()
    before = t16.state()
    foreign = await t16.http.foreign.get("users/me")
    assert foreign.status_code == 200
    foreign_id = uuid.UUID(foreign.json()["user_id"])
    provider = T16Provider(Completed())
    for candidate in (target, standalone):
        with pytest.raises(RunUnavailable):
            await t16.executor(provider).execute(
                RunTarget(foreign_id, candidate.run_id)
            )
    lease = await t16.checkpointed_lease(target)
    if fence == "ancestor":
        t16.rows.fence(t16.rows.conversation)
    elif fence == "account":
        t16.rows.account_fence("fenced")
    else:
        t16.rows.database.sql(
            f"UPDATE archive.users SET status='disabled' WHERE user_id='{target.owner_id}'"
        )
    with pytest.raises(RunUnavailable):
        await t16.executor(provider).execute(target)
    with pytest.raises(RunUnavailable):
        await t16.store.checkpoint(lease, 1, "fenced synthetic output")
    with pytest.raises(RunUnavailable):
        await t16.store.finish(lease, Completed())
    if fence != "ancestor":
        with pytest.raises(RunUnavailable):
            await t16.executor(provider).execute(standalone)
    assert t16.state() == before
    assert provider.requests == []


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "outputs,expected,error",
    (
        (("é" * 524288,), "completed", None),
        (("é" * 524288, "a"), "failed", "payload_too_large"),
        (("prefix", "bad\x00"), "failed", "dependency_unavailable"),
    ),
)
async def test_t16_utf8_output_limit_and_invalid_scalar_leave_no_failed_assistant(
    t16, outputs, expected, error
):
    target, _ = await t16.submit()
    before = list(map(int, t16.state()))
    provider = T16Provider(*(TextDelta(text=value) for value in outputs), Completed())
    assert await t16.executor(provider).execute(target) == expected
    run = t16.record(target)
    assert run["error_code"] == error
    assert run["checkpoint_text"] == outputs[0]
    assert run["checkpoint_sequence"] == 1
    if expected == "completed":
        assert run["assistant_message_id"] is not None
        assert (
            t16.rows.actor(f"""
            SELECT octet_length(content_text) FROM archive.message_revisions
            WHERE message_id='{run["assistant_message_id"]}'
        """).stdout.strip()
            == "1048576"
        )
        assert list(map(int, t16.state())) == [
            value + delta for value, delta in zip(before, [0, 1, 1, 1, 1], strict=True)
        ]
    else:
        assert run["assistant_message_id"] is None
        assert list(map(int, t16.state())) == before


@pytest.mark.asyncio
async def test_t16_interrupted_provider_preserves_only_operational_partial_state(t16):
    target, _ = await t16.submit()
    before = t16.state()
    provider = T16Provider(
        TextDelta(text="interrupted synthetic partial"), Interrupted()
    )
    assert await t16.executor(provider).execute(target) == "interrupted"
    assert await t16.executor(provider).execute(target) == "interrupted"
    assert len(provider.requests) == provider.closed == 1
    assert t16.record(target)["checkpoint_text"] == "interrupted synthetic partial"
    assert t16.state() == before


@pytest.mark.asyncio
async def test_t16_history_reads_are_bounded_per_transaction_and_preserve_whole_branch_turns(
    t16, monkeypatch
):
    rows = t16.rows
    older_reply = str(uuid.uuid7())
    branch_tip = str(uuid.uuid7())
    oversized_text = "repeat('é',65536)"
    rows.actor(
        ";".join(
            [
                rows.message_sql(
                    2, revision=older_reply, role="assistant", text="'older reply'"
                ),
                *(
                    rows.message_sql(ordinal, text=oversized_text)
                    for ordinal in range(3, 12)
                ),
                rows.message_sql(12, revision=branch_tip, text=oversized_text),
            ]
        )
    )
    child = await rows.branch(source=branch_tip)
    rows.actor(rows.message_sql(13, text="'outside the frozen prefix'"))
    with patch.object(rows, "conversation", str(child.conversation_id)):
        rows.actor(
            ";".join(
                [
                    *(
                        rows.message_sql(ordinal, text=oversized_text)
                        for ordinal in range(1, 20)
                    ),
                    rows.message_sql(20, text="'short start of a large turn'"),
                    *(
                        rows.message_sql(ordinal, role="assistant", text=oversized_text)
                        for ordinal in range(21, 29)
                    ),
                ]
            )
        )
    target, accepted = await t16.submit(conversation=child.conversation_id)
    with patch.object(rows, "conversation", str(child.conversation_id)):
        rows.actor(rows.message_sql(30, text="'after the admitted input'"))
    current_revision = rows.actor(
        f"SELECT current_revision_id FROM archive.messages WHERE message_id='{accepted['message_id']}'"
    ).stdout.strip()
    model = t16.registry.model().model_copy(update={"context_tokens": 512})
    t16.registry = ModelRegistry(
        (t16.registry.provider(model.provider_config_id),),
        (model,),
        model.model_config_id,
    )

    original = ArchiveSQL.rows
    work_by_transaction = {}

    async def observe(sql, statement, params):
        result = await original(sql, statement, params)
        if "r.content_text" in statement and "ORDER BY" in statement:
            transaction = sql.connection.get_transaction()
            assert transaction is not None
            count, size = work_by_transaction.get(transaction, (0, 0))
            work_by_transaction[transaction] = (
                count + len(result),
                size + sum(len(row["content_text"].encode("utf-8")) for row in result),
            )
        return result

    class OutsideTransactionCounter(T16Counter):
        def count(self, tokenizer_id, value):
            assert all(not transaction.is_active for transaction in work_by_transaction)
            return super().count(tokenizer_id, value)

    monkeypatch.setattr(ArchiveSQL, "rows", observe)
    t16.assembler = WorkingContextAssembler(
        "Trusted synthetic guidance",
        ContextPolicy(1, 0, 0, 0, 0),
        OutsideTransactionCounter(),
    )
    provider = T16Provider(TextDelta(text="synthetic result"), Completed())
    assert await t16.executor(provider).execute(target) == "completed"

    observed = list(work_by_transaction.values())
    assert len(observed) > 1
    assert sum(count for count, _ in observed) == 40
    assert sum(size for _, size in observed) >= 4 * 1024 * 1024
    assert max(count for count, _ in observed) <= 8
    assert max(size for _, size in observed) <= 1024 * 1024
    assert [count for count, _ in observed][:2] == [8, 8]
    prompt = provider.requests[0].request.prompt
    assert len(prompt) + model.max_output_tokens <= model.context_tokens
    blocks = json.loads(prompt.split("\n", 1)[1])
    assert [block["kind"] for block in blocks] == [
        "project",
        "history",
        "history",
        "user_input",
    ]
    assert [block["source_id"] for block in blocks[1:-1]] == [
        rows.revision,
        older_reply,
    ]
    assert blocks[-1]["source_id"] == current_revision
    assert blocks[-1]["text"] == t12_body()["content"]["text"]


@pytest.mark.asyncio
async def test_t16_history_refreshes_established_ancestor_fence_between_pages(t16):
    rows = t16.rows
    tip = str(uuid.uuid7())
    rows.actor(
        ";".join(
            [
                *(rows.message_sql(ordinal) for ordinal in range(2, 12)),
                rows.message_sql(12, revision=tip),
            ]
        )
    )
    child = await rows.branch(source=tip)
    target, _ = await t16.submit(conversation=child.conversation_id)
    lease = await t16.store.claim(target)
    assert not isinstance(lease, str)
    context = await t16.store.load_context(lease)
    async with contextlib.aclosing(context.history) as history:
        for ordinal in range(12, 4, -1):
            turn = await anext(history)
            assert turn.messages[0].ordinal == ordinal
        rows.fence(rows.conversation)
        with pytest.raises(RunUnavailable):
            await anext(history)


@pytest_asyncio.fixture
async def t18(t12_http):
    harness = T16Harness(t12_http, events=t12_http.app.state.run_events)
    try:
        yield harness
    finally:
        await harness.store.close()


def t18_frames(response, target):
    import jsonschema

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    validator = jsonschema.Draft202012Validator(
        json.loads((ROOT / "contracts/sse.schema.json").read_text()),
        format_checker=jsonschema.Draft202012Validator.FORMAT_CHECKER,
    )
    frames = []
    for frame in response.content.decode().strip().split("\n\n"):
        if frame == ": heartbeat":
            continue
        event, data = frame.split("\n")
        fields = json.loads(data.removeprefix("data: "))
        validator.validate(fields)
        assert event == f"event: {fields['event']}"
        assert fields["run_id"] == str(target.run_id)
        frames.append(fields)
    return frames


@pytest.mark.asyncio
@pytest.mark.parametrize("standalone", (False, True))
@pytest.mark.parametrize(
    "outcome",
    [
        Completed(),
        Failed(error_code=FailureCode.BACKEND_TIMEOUT),
        Cancelled(),
        Interrupted(),
    ],
    ids=["completed", "failed", "cancelled", "interrupted"],
)
async def test_t18_durable_overlap_live_terminal_and_reconnect(
    t18, standalone, outcome
):
    target = t18.standalone() if standalone else (await t18.submit())[0]
    subscribed = asyncio.Event()
    first_checkpoint_committed = asyncio.Event()
    captured = asyncio.Event()
    first = "é e\u0301 🌿\r\n"
    tail = "界\t!"
    read_snapshot = PostgresRunSnapshots.read

    async def overlap(snapshot_store, session, run_id):
        subscribed.set()
        await first_checkpoint_committed.wait()
        snapshot = await read_snapshot(snapshot_store, session, run_id)
        assert snapshot.text == first and snapshot.sequence == 1
        captured.set()
        return snapshot

    class ControlledProvider:
        async def stream(self, request, cancellation):
            yield TextDelta(text=first)
            # The executor only requests another item after its last checkpoint
            # call and transaction-backed publication complete.
            first_checkpoint_committed.set()
            await captured.wait()
            yield TextDelta(text=tail)
            yield Usage(input_tokens=4, output_tokens=2)
            yield outcome

    path = f"runs/{target.run_id}/events"
    async with asyncio.timeout(20), asyncio.TaskGroup() as tasks:
        with patch.object(PostgresRunSnapshots, "read", overlap):
            stream = tasks.create_task(t18.http.client.get(path))
            await subscribed.wait()
            worker = tasks.create_task(
                t18.executor(ControlledProvider()).execute(target)
            )
            response = await stream
            assert await worker == outcome.kind
    snapshot, delta, usage, terminal = t18_frames(response, target)
    assert (snapshot["event"], snapshot["status"], snapshot["snapshot_sequence"]) == (
        "run.snapshot",
        "running",
        1,
    )
    assert snapshot["text"] == first
    assert (delta["event"], delta["sequence"], delta["text"]) == (
        "message.delta",
        2,
        tail,
    )
    assert usage["event"] == "run.usage"
    assert terminal["event"] == f"run.{outcome.kind}"
    if outcome.kind == "completed":
        assert terminal["final_text"] == first + tail
    if outcome.kind == "failed":
        assert terminal["error_code"] == "backend_timeout"
    row = t18.record(target)
    assert row["status"] == outcome.kind
    assert row["checkpoint_text"] == snapshot["text"] + delta["text"]
    if outcome.kind == "completed":
        if standalone:
            assert row["final_text"] == first + tail
        else:
            async with t18.rows.archive.transaction(t18.rows.session) as unit:
                history = await t18.rows.service(unit).history(
                    uuid.UUID(t18.rows.conversation)
                )
                assert str(history.items[-1].message_id) == row["assistant_message_id"]
                assert history.items[-1].content_text == first + tail
    [reconnect] = t18_frames(
        await t18.http.client.get(path, headers={"Last-Event-ID": "1"}), target
    )
    assert reconnect["text"] == first + tail
    assert reconnect["status"] == outcome.kind
    assert reconnect["snapshot_sequence"] == 2


@pytest.mark.asyncio
@pytest.mark.parametrize("standalone", (False, True))
async def test_t18_pending_cancel_and_expired_executor_publish_committed_terminal(
    t18, standalone
):
    if standalone:
        target = t18.standalone()
        t18.rows.actor(
            f"UPDATE runtime.model_runs SET cancellation_requested=true WHERE run_id='{target.run_id}'"
        )
    else:
        target = (await t18.submit())[0]
        await t18.checkpointed_lease(target)
        t18.expire(target)

    # Verify both an unassociated run and a dispatch that supplies a job ID.
    target = replace(
        target,
        correlation_id=uuid.uuid7(),
        job_id=None if standalone else uuid.uuid7(),
    )
    async with (
        asyncio.timeout(15),
        t18.events.subscribe(user_id=target.owner_id, run_id=target.run_id) as events,
    ):
        expected = "cancelled" if standalone else "interrupted"
        provider = T16Provider(Completed())
        assert await t18.executor(provider).execute(target) == expected
        update = await anext(events)
        assert update.event.payload.kind == expected
        assert update.correlation_id == target.correlation_id
        assert update.job_id == target.job_id
        assert t18.record(target)["status"] == expected
        assert not provider.requests


@pytest.mark.asyncio
async def test_t18_absent_foreign_fenced_and_expired_runs_conceal_existence(t18):
    child = await t18.rows.branch()
    conversation, _ = await t18.submit(conversation=child.conversation_id)
    standalone = t18.standalone()
    provider = T16Provider(TextDelta(text="retained synthetic"), Completed())
    assert await t18.executor(provider).execute(standalone) == "completed"
    expiry = datetime.fromisoformat(t18.record(standalone)["result_expires_at"])
    t18.rows.fence(t18.rows.conversation)
    h = t18.http
    absent = await h.client.get(f"runs/{uuid.uuid7()}/events")
    expected = absent.json()["error"]
    assert absent.status_code == 404 and expected["code"] == "not_found"
    for client, target in (
        (h.client, conversation),
        (h.foreign, conversation),
        (h.foreign, standalone),
    ):
        response = await client.get(f"runs/{target.run_id}/events")
        assert response.status_code == 404 and response.json()["error"] == expected
        t11_validate("Error", response.json())
    path = f"runs/{standalone.run_id}/events"
    with patch.object(
        SystemClock, "now", return_value=expiry - timedelta(microseconds=1)
    ):
        [snapshot] = t18_frames(await h.client.get(path), standalone)
        assert snapshot["text"] == "retained synthetic"

    clock = expiry - timedelta(microseconds=1)
    real_read = PostgresRunSnapshots.read

    async def expire_after_capture(store, session, run_id):
        nonlocal clock
        snapshot = await real_read(store, session, run_id)
        assert snapshot.status == "completed"
        assert snapshot.text == "retained synthetic"
        clock = expiry
        return snapshot

    with (
        patch.object(SystemClock, "now", lambda _: clock),
        patch.object(PostgresRunSnapshots, "read", expire_after_capture),
    ):
        expired_during_attachment = await h.client.get(path)
    assert expired_during_attachment.status_code == 404
    assert expired_during_attachment.json()["error"] == expected
    assert b"retained synthetic" not in expired_during_attachment.content
    assert not t18.events._subscriptions

    with patch.object(SystemClock, "now", return_value=expiry):
        expired = await h.client.get(path)
    assert expired.status_code == 404 and expired.json()["error"] == expected
    t11_validate("Error", expired.json())
    assert (
        t18.rows.actor(
            f"SELECT retained_until>result_expires_at FROM runtime.operation_ledger JOIN runtime.model_runs USING (user_id,run_id) WHERE run_id='{standalone.run_id}'"
        ).stdout.strip()
        == "t"
    )
    malformed = await h.client.get("runs/not-a-uuid/events")
    assert (
        malformed.status_code == 422
        and malformed.json()["error"]["code"] == "invalid_request"
    )
    assert (await h.web.get("runs/not-a-uuid/events")).status_code == 401


@pytest.mark.asyncio
async def test_t18_commit_failure_closes_live_subscription_without_terminal(t18):
    target, _ = await t18.submit()
    lease = await t18.checkpointed_lease(target)
    table = "runtime.memory_ingestions"
    function = "runtime.t18_reject_" + uuid.uuid4().hex
    trigger = "t18_reject_insert"
    t18.rows.database.sql(f"""
        CREATE FUNCTION {function}() RETURNS trigger LANGUAGE plpgsql AS $body$
        BEGIN IF NEW.user_id='{t18.rows.user}' THEN RAISE EXCEPTION 'synthetic T18 rollback' USING ERRCODE='23514'; END IF; RETURN NEW; END $body$;
        CREATE CONSTRAINT TRIGGER {trigger} AFTER INSERT ON {table}
        DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION {function}();
    """)
    try:
        async with (
            asyncio.timeout(15),
            t18.events.subscribe(
                user_id=target.owner_id, run_id=target.run_id
            ) as events,
        ):
            with pytest.raises(RunStorageError):
                await t18.store.finish(
                    lease, Completed(), Usage(input_tokens=4, output_tokens=1)
                )
            with pytest.raises(StopAsyncIteration):
                await anext(events)
        assert t18.record(target)["status"] == "running"
    finally:
        t18.rows.database.sql(
            f"DROP TRIGGER {trigger} ON {table}; DROP FUNCTION {function}()"
        )
    assert await t18.store.finish(lease, Completed()) == "completed"
    [snapshot] = t18_frames(
        await t18.http.client.get(f"runs/{target.run_id}/events"), target
    )
    assert snapshot["text"] == "synthetic partial" and snapshot["status"] == "completed"


def t19_resource(response, target, status, *, http_status=200):
    assert response.status_code == http_status, response.json()
    resource = response.json()
    t11_validate("Run", resource)
    assert resource["run_id"] == str(target.run_id)
    assert resource["status"] == status
    return resource


@pytest.mark.asyncio
@pytest.mark.parametrize("standalone", (False, True))
async def test_t19_pending_cancellation_is_durable_idempotent_and_prevents_claim(
    t18, standalone
):
    target = t18.standalone() if standalone else (await t18.submit())[0]
    client = t18.http.client
    path = f"runs/{target.run_id}"
    pending = t19_resource(await client.get(path), target, "pending")
    assert pending["kind"] == ("standalone" if standalone else "conversation")
    assert pending["checkpoint_text"] == "" and pending["checkpoint_sequence"] == 0
    assert (
        pending["final_text"]
        is pending["completed_at"]
        is pending["error_code"]
        is None
    )
    assert not pending["cancellation_requested"]
    before = t18.state()

    async with (
        asyncio.timeout(15),
        t18.events.subscribe(user_id=target.owner_id, run_id=target.run_id) as events,
    ):
        one, two = await asyncio.gather(
            client.post(f"{path}/cancel"), client.post(f"{path}/cancel")
        )
        requested = {**pending, "cancellation_requested": True}
        assert t19_resource(one, target, "pending", http_status=202) == requested
        assert t19_resource(two, target, "pending", http_status=202) == requested
        assert t18.record(target)["cancellation_requested"]
        assert t19_resource(await client.get(path), target, "pending") == requested

        provider = T16Provider(Completed())
        assert await t18.executor(provider).execute(target) == "cancelled"
        assert not provider.requests
        update = await anext(events)
        assert update.event.payload.kind == "cancelled"
        assert t18.record(target)["execution_generation"] == 0
        terminal = t19_resource(await client.get(path), target, "cancelled")
        assert not terminal["cancellation_requested"]
        assert terminal["final_text"] is None and terminal["completed_at"] is not None
        assert (
            t19_resource(await client.post(f"{path}/cancel"), target, "cancelled")
            == terminal
        )
        assert t18.state() == before


@pytest.mark.asyncio
@pytest.mark.parametrize("standalone", (False, True))
async def test_t19_completion_winning_http_cancellation_race_uses_terminal_snapshot(
    t18, standalone, monkeypatch
):
    target = t18.standalone() if standalone else (await t18.submit())[0]
    partial = "é e\u0301 🌿\r\n"
    lease = await t18.checkpointed_lease(target, partial)
    worker_wrote = asyncio.Event()
    cancellation_entered = asyncio.Event()
    real_rows = ArchiveSQL.rows

    async def observe(sql, statement, parameters):
        if statement.startswith("UPDATE runtime.model_runs SET status=:status"):
            result = await real_rows(sql, statement, parameters)
            worker_wrote.set()
            await cancellation_entered.wait()
            return result
        if statement.startswith(
            "UPDATE runtime.model_runs r SET cancellation_requested"
        ):
            cancellation_entered.set()
        return await real_rows(sql, statement, parameters)

    monkeypatch.setattr(ArchiveSQL, "rows", observe)
    path = f"runs/{target.run_id}"
    async with asyncio.timeout(15), asyncio.TaskGroup() as tasks:
        completion = tasks.create_task(t18.store.finish(lease, Completed()))
        await worker_wrote.wait()
        response = await t18.http.client.post(f"{path}/cancel")
        assert await completion == "completed"
    completed = t19_resource(response, target, "completed")
    assert not completed["cancellation_requested"]
    assert completed["final_text"] == completed["checkpoint_text"] == partial
    assert completed["checkpoint_sequence"] == 1
    assert completed == t19_resource(
        await t18.http.client.get(path), target, "completed"
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("standalone", (False, True))
async def test_t19_running_request_returns_before_provider_cancels_and_fences_late_result(
    t18, standalone, monkeypatch
):
    target = t18.standalone() if standalone else (await t18.submit())[0]
    provider_waiting = asyncio.Event()
    permit_renewal = asyncio.Event()
    wait_forever = asyncio.Event()
    closed = asyncio.Event()
    renew = t18.store.renew
    leases = []

    async def renew_after_http_response(lease):
        leases.append(lease)
        await permit_renewal.wait()
        return await renew(lease)

    class PausedProvider:
        async def stream(self, request, cancellation):
            try:
                yield TextDelta(text="synthetic partial")
                provider_waiting.set()
                await wait_forever.wait()
                yield Completed()
            finally:
                closed.set()

    monkeypatch.setattr(t18.store, "renew", renew_after_http_response)
    path = f"runs/{target.run_id}"
    before = t18.state()
    async with asyncio.timeout(15), asyncio.TaskGroup() as tasks:
        worker = tasks.create_task(
            t18.executor(PausedProvider(), heartbeat=0.01).execute(target)
        )
        await provider_waiting.wait()
        requested = t19_resource(
            await t18.http.client.post(f"{path}/cancel"),
            target,
            "running",
            http_status=202,
        )
        assert requested["cancellation_requested"] and not closed.is_set()
        assert requested["checkpoint_text"] == "synthetic partial"
        assert requested["checkpoint_sequence"] == 1
        assert requested == t19_resource(
            await t18.http.client.get(path), target, "running"
        )
        permit_renewal.set()
        assert await worker == "cancelled"

    assert closed.is_set()
    with pytest.raises(RunSettled, match="cancelled"):
        await t18.store.finish(leases[0], Completed())
    cancelled = t19_resource(
        await t18.http.client.post(f"{path}/cancel"), target, "cancelled"
    )
    assert not cancelled["cancellation_requested"] and cancelled["final_text"] is None
    assert cancelled["checkpoint_sequence"] == 1
    assert t18.state() == before


@pytest.mark.asyncio
async def test_t19_status_and_cancel_conceal_fences_foreign_and_unpurged_expiry(t18):
    child = await t18.rows.branch()
    conversation, _ = await t18.submit(conversation=child.conversation_id)
    standalone = t18.standalone()
    assert (
        await t18.executor(
            T16Provider(TextDelta(text="retained synthetic"), Completed())
        ).execute(standalone)
        == "completed"
    )
    retained = t18.record(standalone)
    expiry = datetime.fromisoformat(retained["result_expires_at"])
    t18.rows.fence(t18.rows.conversation)
    h = t18.http
    for method, suffix in (("GET", ""), ("POST", "/cancel")):
        absent = await h.client.request(method, f"runs/{uuid.uuid7()}{suffix}")
        expected = absent.json()["error"]
        assert absent.status_code == 404 and expected["code"] == "not_found"
        for client, target in (
            (h.client, conversation),
            (h.foreign, conversation),
            (h.foreign, standalone),
        ):
            inaccessible = await client.request(method, f"runs/{target.run_id}{suffix}")
            assert (
                inaccessible.status_code == 404
                and inaccessible.json()["error"] == expected
            )
        path = f"runs/{standalone.run_id}{suffix}"
        with patch.object(
            SystemClock, "now", return_value=expiry - timedelta(microseconds=1)
        ):
            visible = t19_resource(
                await h.client.request(method, path), standalone, "completed"
            )
            assert visible["final_text"] == "retained synthetic"
        with patch.object(SystemClock, "now", return_value=expiry):
            expired = await h.client.request(method, path)
        assert expired.status_code == 404 and expired.json()["error"] == expected
        t11_validate("Error", expired.json())
        assert b"retained synthetic" not in expired.content
    assert not t18.record(conversation)["cancellation_requested"]
    assert (
        t18.record(standalone) == retained and retained["artifacts_purged_at"] is None
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("standalone", (False, True))
async def test_t19_interruption_recovers_checkpoint_without_replaying_started_work(
    t18, standalone
):
    target = t18.standalone() if standalone else (await t18.submit())[0]
    lease = await t18.checkpointed_lease(target, "recoverable synthetic")
    path = f"runs/{target.run_id}"
    t18.expire(target)
    recovered_store = t18.new_store()
    provider = T16Provider(Completed())
    try:
        assert (
            await t18.executor(provider, store=recovered_store).execute(target)
            == "interrupted"
        )
    finally:
        await recovered_store.close()
    assert not provider.requests
    response = await t18.http.client.get(path)
    state = t19_resource(response, target, "interrupted")
    assert (
        state["checkpoint_text"] == "recoverable synthetic"
        and state["checkpoint_sequence"] == 1
    )
    assert not state["cancellation_requested"] and state["final_text"] is None
    assert (
        t19_resource(
            await t18.http.client.post(f"{path}/cancel"), target, "interrupted"
        )
        == state
    )
    with pytest.raises(RunSettled, match="interrupted"):
        await t18.store.finish(lease, Completed())


@pytest.mark.asyncio
async def test_t19_client_disconnect_keeps_run_active_then_get_recovers_result(t18):
    target, _ = await t18.submit()
    path = f"runs/{target.run_id}"
    h = t18.http
    lease = await t18.checkpointed_lease(target)
    disconnected = asyncio.Event()
    frames = []
    request = h.client.build_request("GET", f"{path}/events")

    async def receive():
        await disconnected.wait()
        return {"type": "http.disconnect"}

    async def send(message):
        if message["type"] == "http.response.start":
            assert message["status"] == 200
        elif message.get("body"):
            frames.append(message["body"])
            disconnected.set()

    async with asyncio.timeout(15):
        await h.app(
            {
                "type": "http",
                "asgi": {"version": "3.0", "spec_version": "2.0"},
                "http_version": "1.1",
                "method": "GET",
                "scheme": request.url.scheme,
                "path": request.url.path,
                "raw_path": request.url.raw_path,
                "root_path": "",
                "query_string": b"",
                "headers": [(key.lower(), value) for key, value in request.headers.raw],
            },
            receive,
            send,
        )
    assert len(frames) == 1 and b"run.snapshot" in frames[0]
    assert not t18.events._subscriptions
    status = t19_resource(await h.client.get(path), target, "running")
    assert (
        not status["cancellation_requested"]
        and status["checkpoint_text"] == "synthetic partial"
    )
    assert await t18.store.finish(lease, Completed()) == "completed"
    completed = t19_resource(await h.client.get(path), target, "completed")
    assert completed["final_text"] == status["checkpoint_text"]


@pytest.mark.asyncio
async def test_t19_failed_status_preserves_only_checkpoint_and_stable_error(t18):
    target, _ = await t18.submit()
    provider = T16Provider(
        TextDelta(text="synthetic partial"),
        Failed(error_code=FailureCode.BACKEND_TIMEOUT),
    )
    before = t18.state()
    assert await t18.executor(provider).execute(target) == "failed"
    path = f"runs/{target.run_id}"
    status = t19_resource(await t18.http.client.get(path), target, "failed")
    assert status["checkpoint_text"] == "synthetic partial"
    assert status["checkpoint_sequence"] == 1
    assert status["error_code"] == "backend_timeout"
    assert not status["cancellation_requested"] and status["final_text"] is None
    assert (
        t19_resource(await t18.http.client.post(f"{path}/cancel"), target, "failed")
        == status
    )
    assert t18.state() == before


@pytest.mark.asyncio
async def test_t19_cancellation_commit_failure_is_redacted_and_rolls_back(t18):
    target, _ = await t18.submit()
    function = "runtime.t19_reject_" + uuid.uuid4().hex
    t18.rows.database.sql(f"""
        CREATE FUNCTION {function}() RETURNS trigger LANGUAGE plpgsql AS $body$
        BEGIN IF NEW.run_id='{target.run_id}' AND NEW.cancellation_requested
        THEN RAISE EXCEPTION 'synthetic sensitive detail' USING ERRCODE='23514';
        END IF; RETURN NEW; END $body$;
        CREATE CONSTRAINT TRIGGER t19_reject_update AFTER UPDATE ON runtime.model_runs
        DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION {function}();
    """)
    path = f"runs/{target.run_id}"
    try:
        denied = await t18.http.client.post(f"{path}/cancel")
        assert denied.status_code == 503
        t11_validate("Error", denied.json())
        assert denied.json()["error"]["code"] == "dependency_unavailable"
        assert b"synthetic sensitive detail" not in denied.content
        assert not t18.record(target)["cancellation_requested"]
    finally:
        t18.rows.database.sql(
            f"DROP TRIGGER t19_reject_update ON runtime.model_runs; DROP FUNCTION {function}()"
        )
    requested = t19_resource(
        await t18.http.client.post(f"{path}/cancel"), target, "pending", http_status=202
    )
    assert requested["cancellation_requested"]


# T21 verifies the standalone domain and the shared GET/SSE/cancel producers.
V010 = "V010__standalone_runtime.sql"


@pytest.fixture(scope="module")
def t21_database(tmp_path_factory):
    stack = DatabaseStack(tmp_path_factory.mktemp("t21-runtime"), through_version=10)
    try:
        stack.start()
        stack.migrate()
        yield stack
    finally:
        stack.cleanup()


def test_t21_fresh_restart_migration_and_cleanup_privileges(t21_database):
    stack = t21_database
    history = "SELECT version,checksum,success FROM public.flyway_schema_history ORDER BY installed_rank"
    before = stack.sql(history).stdout
    assert [line.split("|")[0] for line in before.splitlines()] == [
        f"{n:03}" for n in range(1, 11)
    ]
    stack.migrate()
    stack.flyway("validate")
    stack.compose("restart", "postgres")
    stack.compose("up", "-d", "--wait", "postgres")
    stack.flyway("validate")
    assert stack.sql(history).stdout == before
    for role in RUNTIME:
        who = f"mimir_{role}"
        assert stack.sql(f"""
            SELECT has_function_privilege('{who}','runtime.purge_standalone_artifacts(uuid,uuid)','EXECUTE'),
                has_column_privilege('{who}','runtime.model_runs','input_text','UPDATE'),
                has_column_privilege('{who}','runtime.model_runs','artifacts_purged_at','UPDATE'),
                has_table_privilege('{who}','runtime.model_runs','DELETE')
        """).stdout.strip() == ("t|f|f|f" if role == "maintenance" else "f|f|f|f")
    assert (
        stack.sql("""
        SELECT relrowsecurity,relforcerowsecurity FROM pg_class
        WHERE oid='runtime.model_runs'::regclass
    """).stdout.strip()
        == "t|t"
    )
    assert (
        stack.sql("""
        SELECT pg_get_userbyid(proowner),prosecdef,proconfig
        FROM pg_proc WHERE oid='runtime.purge_standalone_artifacts(uuid,uuid)'::regprocedure
    """).stdout.strip()
        == 'mimir_owner|t|{"search_path=pg_catalog, pg_temp",row_security=on}'
    )


def test_t21_v009_upgrade_rollback_validate_and_drift(tmp_path):
    stack = DatabaseStack(tmp_path, through_version=9)
    try:
        stack.start()
        stack.migrate()
        rows = RuntimeRows(stack)
        rows.seed()
        rows.actor(rows.run_sql() + ";" + rows.operation_sql())
        legacy = str(uuid.uuid7())
        rows.actor(rows.run_sql(legacy, "standalone", ",input_text", ",'synthetic'"))
        state = "SELECT run_id,kind,status,input_text FROM runtime.model_runs ORDER BY run_id"
        before = stack.sql(state).stdout
        history = "SELECT version,checksum FROM public.flyway_schema_history WHERE version<>'010' ORDER BY installed_rank"
        history_before = stack.sql(history).stdout
        migration = stack.migrations / V010
        original = (ROOT / "backend/migrations" / V010).read_bytes()
        migration.write_bytes(
            original + b"\nSELECT t21_deliberate_missing_function();\n"
        )
        assert stack.flyway("migrate", check=False).returncode != 0
        assert (
            stack.sql("""
            SELECT to_regprocedure('runtime.purge_standalone_artifacts(uuid,uuid)') IS NULL,
                count(*) FILTER (WHERE column_name='memory_project_hint')
            FROM information_schema.columns WHERE table_schema='runtime' AND table_name='model_runs'
        """).stdout.strip()
            == "t|0"
        )
        assert stack.sql(state).stdout == before
        migration.write_bytes(original)
        stack.migrate()
        stack.flyway("validate")
        assert stack.sql(state).stdout == before
        assert stack.sql(history).stdout == history_before
        assert (
            stack.sql(
                "SELECT count(memory_project_hint) FROM runtime.model_runs"
            ).stdout.strip()
            == "0"
        )
        migration.write_bytes(original + b"\n-- changed checksum\n")
        assert stack.flyway("validate", check=False).returncode != 0
        migration.write_bytes(original)
        stack.flyway("validate")
    finally:
        stack.cleanup()


class T21Memory:
    def __init__(self, *hits, failure=None):
        self.hits = hits
        self.failure = failure
        self.calls = []

    async def search(self, *, owner_id, prompt, project_hint):
        self.calls.append((owner_id, prompt, project_hint))
        if self.failure is not None:
            raise self.failure
        return self.hits


class T21Harness(T16Harness):
    def __init__(self, http):
        super().__init__(http, events=http.app.state.run_events)
        self.runs = self.admissions(1)
        self.cleanup = PostgresStandaloneCleanup(
            http.services.maintenance_database.engine.url
        )
        self.assembler = WorkingContextAssembler(
            "Trusted synthetic guidance", ContextPolicy(1, 8, 4096, 0, 0), T16Counter()
        )

    def admissions(self, cap, clock=None):
        return PostgresStandaloneRuns(
            self.rows.archive,
            ConfiguredSubmissionModels(
                "synthetic-t12-model",
                frozenset({"synthetic-t12-model", "synthetic-override"}),
            ),
            clock or SystemClock(),
            UUID7IDs(),
            max_outstanding=cap,
        )

    def with_memory(self, memory):
        return PostgresRunStore(
            self.url,
            UUID7IDs(),
            "synthetic-memory",
            events=self.events,
            standalone_memory=memory,
        )

    async def admit(
        self, key="synthetic-t21-key", prompt="synthetic prompt", hint=None
    ):
        run_id = await self.runs.submit(
            self.rows.session,
            key,
            StandaloneSubmission(prompt, memory_project_hint=hint),
        )
        return RunTarget(self.rows.session.user_id, run_id)

    def finalized(self, status, *, age="8 days", unresolved=False):
        rows = self.rows
        identity = str(uuid.uuid7())
        rows.actor(
            rows.run_sql(
                identity,
                "standalone",
                ",input_text,created_at",
                f",'synthetic prompt',clock_timestamp()-interval '{age}'",
            )
        )
        rows.actor(
            rows.operation_sql(
                f"synthetic-t21-{identity}", identity, "standalone_submit"
            )
        )
        rows.actor(rows.running_sql(identity), role="worker")
        # Retain the real guard and grants. Move between legal states at a
        # synthetic terminal timestamp instead of weakening retention controls.
        success = (
            ",final_text='synthetic output',result_expires_at=created_at+interval '168 hours'"
            if status == "completed"
            else ""
        )
        rows.actor(
            f"""
            UPDATE runtime.model_runs SET
                status='{status}',execution_token=NULL,lease_expires_at=NULL,
                completed_at=created_at,checkpoint_text='synthetic partial',checkpoint_sequence=1{success}
            WHERE run_id='{identity}'
        """,
            role="worker",
        )
        if not unresolved:
            rows.actor(
                f"""
                UPDATE runtime.operation_ledger SET status='{status}',resolved_at=accepted_at
                WHERE run_id='{identity}'
            """,
                role="worker",
            )
        return RunTarget(self.rows.session.user_id, uuid.UUID(identity))


@pytest_asyncio.fixture
async def t21(t21_database):
    async with _archive_http_harness(t21_database) as http:
        harness = T21Harness(http)
        try:
            yield harness
        finally:
            await harness.cleanup.close()
            await harness.store.close()


@pytest.mark.asyncio
async def test_t21_durable_hint_shared_executor_no_archive_or_ingestion(t21):
    rows = t21.rows
    before = t21.state()
    prompt = "Synthetic e\u0301 中文 🌿\t\r\n"
    project = uuid.UUID(rows.project)
    target = await t21.admit(prompt=prompt, hint=project)
    run = t21.record(target)
    assert run["input_text"] == prompt
    assert run["memory_project_hint"] == rows.project
    assert (
        run["conversation_id"]
        is run["input_message_id"]
        is run["assistant_message_id"]
        is None
    )
    assert target.run_id.version == 7
    assert run["status"] == "pending"

    # Dispatch the persisted identity using a fresh worker store.
    hit = MemoryResult(
        "synthetic-memory-hit",
        "synthetic-memory-revision",
        "Synthetic recalled text",
        0.9,
        (uuid.UUID(rows.revision),),
        "synthetic-memory",
        project,
    )
    memory = T21Memory(hit)
    store = t21.with_memory(memory)
    provider = T16Provider(TextDelta(text="Synthetic result"), Completed())
    try:
        assert await t21.executor(provider, store=store).execute(target) == "completed"
        assert await t21.executor(provider, store=store).execute(target) == "completed"
    finally:
        await store.close()

    assert memory.calls == [(target.owner_id, prompt, project)]
    assert len(provider.requests) == 1
    blocks = json.loads(provider.requests[0].request.prompt.split("\n", 1)[1])
    assert [block["kind"] for block in blocks] == ["memory", "user_input"]
    assert [block["text"] for block in blocks] == [hit.text, prompt]
    assert t21.state() == before
    diagnostic_sql = f"SELECT selected_memory_ids,memory_degraded FROM runtime.context_assembly_records WHERE run_id='{target.run_id}'"
    assert rows.actor(diagnostic_sql).stdout.strip() == "{synthetic-memory-hit}|f"
    run = t21.record(target)
    assert run["final_text"] == run["checkpoint_text"] == "Synthetic result"
    assert (
        datetime.fromisoformat(run["result_expires_at"])
        - datetime.fromisoformat(run["completed_at"])
    ) == timedelta(hours=168)
    path = f"runs/{target.run_id}"
    owner = await t21.http.client.get(path)
    assert owner.status_code == 200
    assert owner.json()["final_text"] == "Synthetic result"
    assert (await t21.http.foreign.get(path)).status_code == 404
    assert (await t21.http.foreign.post(path + "/cancel")).status_code == 404
    assert (await t21.http.foreign.get(path + "/events")).status_code == 404
    assert (
        t18_frames(await t21.http.client.get(path + "/events"), target)[0]["text"]
        == "Synthetic result"
    )
    assert await t21.cleanup.purge(target.owner_id, target.run_id)
    cleaned = t21.record(target)
    assert cleaned["input_text"] is cleaned["memory_project_hint"] is None
    assert cleaned["final_text"] == "Synthetic result"


@pytest.mark.asyncio
async def test_t21_atomic_owner_quota_concurrent_replay_and_rollback(t21, monkeypatch):
    rows = t21.rows
    owner = rows.session
    other = t21.http.foreign_session
    another_service = t21.admissions(1)
    base = StandaloneSubmission("synthetic first")
    override = StandaloneSubmission("synthetic second", "synthetic-override")
    results = await asyncio.gather(
        t21.runs.submit(owner, "t21-contend-01", base),
        another_service.submit(owner, "t21-contend-02", override),
        t21.runs.submit(other, "t21-contend-01", base),
        return_exceptions=True,
    )
    assert sum(isinstance(item, StandaloneQuotaExceeded) for item in results[:2]) == 1
    winner = 0 if isinstance(results[0], uuid.UUID) else 1
    key = ("t21-contend-01", "t21-contend-02")[winner]
    command = (base, override)[winner]
    identity = results[winner]
    assert isinstance(identity, uuid.UUID)
    assert isinstance(results[2], uuid.UUID) and results[2] != identity
    assert await asyncio.gather(
        t21.runs.submit(owner, key, command),
        another_service.submit(owner, key, command),
    ) == [identity, identity]
    with pytest.raises(IdempotencyConflict):
        await t21.runs.submit(
            owner, key, StandaloneSubmission("changed synthetic prompt")
        )
    target = RunTarget(owner.user_id, identity)
    lease = await t21.store.claim(target)
    assert not isinstance(lease, str)
    with pytest.raises(StandaloneQuotaExceeded):
        await t21.runs.submit(owner, "t21-running-cap", base)
    await t21.store.finish(lease, Cancelled())

    original = ArchiveSQL.rows

    async def fail_ledger(sql, statement, params):
        if "INSERT INTO runtime.operation_ledger" in statement:
            raise ArchiveStorageError("Synthetic pre-commit acceptance fault")
        return await original(sql, statement, params)

    with monkeypatch.context() as faults:
        faults.setattr(ArchiveSQL, "rows", fail_ledger)
        with pytest.raises(ArchiveStorageError):
            await t21.runs.submit(owner, "t21-retry-fault", base)
    assert rows.actor("SELECT count(*) FROM runtime.model_runs").stdout.strip() == "1"
    assert (
        rows.actor("SELECT count(*) FROM runtime.operation_ledger").stdout.strip()
        == "1"
    )
    assert await t21.runs.submit(owner, "t21-retry-fault", base) != identity


@pytest.mark.asyncio
async def test_t21_invalid_input_project_scope_and_retained_expiry(t21):
    rows = t21.rows
    owner, foreign = rows.session, t21.http.foreign_session
    async with rows.archive.transaction(foreign, write=True) as unit:
        foreign_project = await unit.projects.create(
            uuid.uuid7(), ProjectCreate(name="Synthetic foreign project")
        )
    new_target = str(uuid.uuid7())
    direct_foreign_hint = rows.run_sql(
        new_target,
        "standalone",
        ",input_text,memory_project_hint",
        f",'synthetic','{foreign_project.project_id}'",
    )
    assert rows.actor(direct_foreign_hint, check=False).returncode != 0

    for value in ("", "\x00", "\ud800"):
        with pytest.raises(InvalidCanonicalText):
            StandaloneSubmission(value)
    with pytest.raises(CanonicalTextTooLarge):
        StandaloneSubmission("é" * 524289)
    with pytest.raises(InvalidStandaloneKey):
        await t21.runs.submit(owner, "too-lo", StandaloneSubmission("synthetic"))
    with pytest.raises(InvalidSubmissionModel):
        await t21.runs.submit(
            owner,
            "t21-invalid-model",
            StandaloneSubmission("synthetic", "unconfigured"),
        )
    with pytest.raises(ArchiveNotFound):
        await t21.admit(hint=foreign_project.project_id)
    rows.actor(
        f"UPDATE archive.projects SET status='archived' WHERE project_id='{rows.project}'"
    )
    with pytest.raises(ArchiveNotFound):
        await t21.admit(hint=uuid.UUID(rows.project))
    assert rows.actor("SELECT count(*) FROM runtime.model_runs").stdout.strip() == "0"
    assert (
        rows.actor("SELECT count(*) FROM runtime.operation_ledger").stdout.strip()
        == "0"
    )

    prompt = "é" * 524288
    command = StandaloneSubmission(prompt)
    key = "t21-encoded-boundary"
    run_id, replay_id = await asyncio.gather(
        t21.runs.submit(owner, key, command),
        t21.admissions(1).submit(owner, key, command),
    )
    assert run_id == replay_id
    assert (
        rows.actor(f"""
        SELECT octet_length(input_text),sha256(convert_to(input_text,'UTF8'))=
            decode('{hashlib.sha256(prompt.encode()).hexdigest()}','hex')
        FROM runtime.model_runs WHERE run_id='{run_id}'
    """).stdout.strip()
        == "1048576|t"
    )
    accepted = json.loads(
        rows.actor(f"""
        SELECT row_to_json(l) FROM runtime.operation_ledger l WHERE run_id='{run_id}'
    """).stdout
    )
    expiry = datetime.fromisoformat(accepted["retained_until"])
    expired = t21.admissions(1, FixedArchiveClock(expiry))
    with pytest.raises(OperationExpired):
        await expired.submit(owner, key, command)
    with pytest.raises(IdempotencyConflict):
        await expired.submit(owner, key, StandaloneSubmission("different"))
    assert (
        json.loads(
            rows.actor(f"""
        SELECT row_to_json(l) FROM runtime.operation_ledger l WHERE run_id='{run_id}'
    """).stdout
        )
        == accepted
    )


@pytest.mark.asyncio
async def test_t21_unavailable_project_uses_no_hint_and_memory_degrades(t21):
    rows = t21.rows
    target = await t21.admit(hint=uuid.UUID(rows.project))
    rows.actor(
        f"UPDATE archive.projects SET status='archived' WHERE project_id='{rows.project}'"
    )
    memory = T21Memory(failure=MemoryUnavailable())
    store = t21.with_memory(memory)
    provider = T16Provider(TextDelta(text="Synthetic result"), Completed())
    try:
        assert await t21.executor(provider, store=store).execute(target) == "completed"
    finally:
        await store.close()

    assert memory.calls == [(target.owner_id, "synthetic prompt", None)]
    assert len(provider.requests) == 1
    blocks = json.loads(provider.requests[0].request.prompt.split("\n", 1)[1])
    assert [block["kind"] for block in blocks] == ["user_input"]
    assert (
        rows.actor(f"""
        SELECT selected_memory_ids,memory_degraded FROM runtime.context_assembly_records
        WHERE run_id='{target.run_id}'
    """).stdout.strip()
        == "{}|t"
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "invalid", ["reported_isolation", "foreign_revision", "fenced_revision"]
)
async def test_t21_memory_isolation_fails_before_provider(t21, invalid):
    rows = t21.rows
    target = await t21.admit()
    if invalid == "reported_isolation":
        memory = T21Memory(failure=MemoryIsolationError())
    else:
        if invalid == "foreign_revision":
            foreign_rows = RuntimeRows(rows.database)
            foreign_rows.user = str(t21.http.foreign_session.user_id)
            foreign_rows.actor(f"""
                INSERT INTO archive.conversations(conversation_id,user_id,title)
                VALUES ('{foreign_rows.conversation}','{foreign_rows.user}','Synthetic foreign conversation');
                {foreign_rows.message_sql(1, foreign_rows.message, foreign_rows.revision)}
            """)
            source = foreign_rows.revision
        else:
            rows.fence(rows.conversation)
            source = rows.revision
        memory = T21Memory(
            MemoryResult(
                "unsafe-hit",
                "unsafe-hit-revision",
                "Synthetic memory that must stay private",
                0.9,
                (uuid.UUID(source),),
                "synthetic-memory",
                None,
            )
        )
    store = t21.with_memory(memory)
    provider = T16Provider(Completed())
    try:
        assert await t21.executor(provider, store=store).execute(target) == "failed"
    finally:
        await store.close()
    assert memory.calls == [(target.owner_id, "synthetic prompt", None)]
    assert provider.requests == []
    row = t21.record(target)
    assert row["error_code"] == "dependency_unavailable"
    assert row["checkpoint_sequence"] == 0 and row["checkpoint_text"] == ""
    assert (
        rows.actor(
            "SELECT count(*) FROM runtime.context_assembly_records"
        ).stdout.strip()
        == "0"
    )


@pytest.mark.asyncio
async def test_t21_cleanup_keeps_live_or_unresolved_and_scopes_erasure(t21):
    rows = t21.rows
    target = await t21.admit()
    other = t21.http.foreign_session.user_id
    cleanup = t21.cleanup
    assert not await cleanup.purge(target.owner_id, target.run_id)
    lease = await t21.store.claim(target)
    assert not isinstance(lease, str)
    assert not await cleanup.purge(target.owner_id, target.run_id)
    assert t21.record(target)["input_text"] == "synthetic prompt"
    await t21.store.finish(lease, Cancelled())

    unresolved = t21.finalized("interrupted", unresolved=True)
    assert not await cleanup.purge(unresolved.owner_id, unresolved.run_id)
    unpurged = t21.record(unresolved)
    assert unpurged["input_text"] and unpurged["checkpoint_text"]

    statement = f"SELECT runtime.purge_standalone_artifacts('{target.owner_id}','{target.run_id}')"
    assert rows.database.sql(statement, "mimir_maintenance").stdout.strip() == "f"
    assert (
        rows.database.sql(
            f"BEGIN; SET LOCAL app.current_user_id='{other}'; {statement}; COMMIT;",
            "mimir_maintenance",
        ).stdout.strip()
        == "f"
    )
    assert (
        rows.database.sql(
            f"SET row_security=off; {statement}", "mimir_maintenance"
        ).stdout.strip()
        == "f"
    )
    assert not await cleanup.purge(other, target.run_id)
    assert (
        rows.database.sql(
            "SELECT run_id FROM runtime.model_runs", "mimir_maintenance", check=False
        ).returncode
        != 0
    )
    assert rows.actor(statement, check=False).returncode != 0
    assert rows.actor(statement, role="worker", check=False).returncode != 0

    assert await cleanup.purge(target.owner_id, target.run_id)
    assert t21.record(target)["input_text"] is None
    assert not await cleanup.purge(target.owner_id, target.run_id)


@pytest.mark.asyncio
async def test_t21_cleanup_completed_prompt_then_expired_result(t21):
    near = t21.finalized("completed", age="1 hour")
    assert await t21.cleanup.purge(near.owner_id, near.run_id)
    row = t21.record(near)
    assert row["input_text"] is None
    assert row["final_text"] == "synthetic output"
    assert (
        row["checkpoint_text"] == "synthetic partial"
        and row["checkpoint_sequence"] == 1
    )
    assert row["artifacts_purged_at"] is None
    assert not await t21.cleanup.purge(near.owner_id, near.run_id)
    expiry = datetime.fromisoformat(row["result_expires_at"])
    snapshots = PostgresRunSnapshots(t21.rows.archive, FixedArchiveClock(expiry))
    with pytest.raises(ArchiveNotFound):
        await snapshots.get_run(t21.rows.session, near.run_id)

    expired = t21.finalized("completed")
    evidence_sql = f"""
        SELECT row_to_json(l) FROM runtime.operation_ledger l WHERE run_id='{expired.run_id}'
    """
    ledger = t21.rows.actor(evidence_sql).stdout
    assert (await t21.http.client.get(f"runs/{expired.run_id}")).status_code == 404
    assert sorted(
        await asyncio.gather(
            t21.cleanup.purge(expired.owner_id, expired.run_id),
            t21.cleanup.purge(expired.owner_id, expired.run_id),
        )
    ) == [False, True]
    row = t21.record(expired)
    assert row["status"] == "completed"
    assert row["input_text"] is row["final_text"] is None
    assert row["checkpoint_text"] == "" and row["checkpoint_sequence"] == 0
    assert datetime.fromisoformat(row["artifacts_purged_at"]) >= datetime.fromisoformat(
        row["result_expires_at"]
    )
    assert t21.rows.actor(evidence_sql).stdout == ledger


@pytest.mark.asyncio
@pytest.mark.parametrize("status", ["failed", "cancelled", "interrupted"])
async def test_t21_unsuccessful_checkpoint_expiry_keeps_terminal_identity(t21, status):
    near = t21.finalized(status, age="1 hour")
    assert await t21.cleanup.purge(near.owner_id, near.run_id)
    before = t21.record(near)
    assert (
        before["input_text"] is None
        and before["checkpoint_text"] == "synthetic partial"
    )
    clock = FixedArchiveClock(
        datetime.fromisoformat(before["completed_at"]) + timedelta(hours=168)
    )
    snapshots = PostgresRunSnapshots(t21.rows.archive, clock)
    clock.value -= timedelta(microseconds=1)
    visible = await snapshots.get_run(t21.rows.session, near.run_id)
    assert visible.checkpoint_text == "synthetic partial"
    clock.value += timedelta(microseconds=1)
    concealed = await snapshots.get_run(t21.rows.session, near.run_id)
    assert (concealed.run_id, concealed.status, concealed.checkpoint_text) == (
        near.run_id,
        status,
        "",
    )
    assert concealed.checkpoint_sequence == 1
    assert (await snapshots.read(t21.rows.session, near.run_id)).text == ""
    assert not await t21.cleanup.purge(near.owner_id, near.run_id)
    assert t21.record(near) == before

    expired = t21.finalized(status)
    assert (
        t21.rows.actor(
            f"UPDATE runtime.model_runs SET checkpoint_text='' WHERE run_id='{expired.run_id}'",
            role="worker",
            check=False,
        ).returncode
        != 0
    )
    assert await t21.cleanup.purge(expired.owner_id, expired.run_id)
    after = t21.record(expired)
    assert after["status"] == status and after["run_id"] == str(expired.run_id)
    assert after["input_text"] is after["artifacts_purged_at"] is None
    assert after["checkpoint_text"] == "" and after["checkpoint_sequence"] == 1
    assert not await t21.cleanup.purge(expired.owner_id, expired.run_id)
    path = f"runs/{expired.run_id}"
    attached = t18_frames(await t21.http.client.get(path + "/events"), expired)
    assert attached[0]["status"] == status and attached[0]["text"] == ""
    assert (await t21.http.client.post(path + "/cancel")).status_code == 200


@pytest.mark.asyncio
@pytest.mark.parametrize("status", ["failed", "cancelled", "interrupted"])
async def test_t21_sse_rechecks_unsuccessful_checkpoint_cutoff(t21, status):
    target = t21.finalized(status, age="1 hour")
    stored = t21.record(target)
    cutoff = datetime.fromisoformat(stored["completed_at"]) + timedelta(hours=168)
    clock = cutoff - timedelta(microseconds=1)
    path = f"runs/{target.run_id}/events"

    real_read = PostgresRunSnapshots.read

    async def advance_after_capture(store, session, run_id):
        nonlocal clock
        snapshot = await real_read(store, session, run_id)
        assert snapshot.text == "synthetic partial"
        clock = cutoff
        return snapshot

    with patch.object(SystemClock, "now", lambda _: clock):
        [unexpired] = t18_frames(await t21.http.client.get(path), target)
        assert unexpired["text"] == "synthetic partial"
        assert (await t21.http.foreign.get(path)).status_code == 404
        with patch.object(PostgresRunSnapshots, "read", advance_after_capture):
            response = await t21.http.client.get(path)

    [initial] = t18_frames(response, target)
    assert initial["event"] == "run.snapshot"
    assert initial["status"] == status
    assert initial["snapshot_sequence"] == stored["checkpoint_sequence"]
    assert initial["text"] == ""
    assert b"synthetic partial" not in response.content
    assert t21.record(target) == stored


async def t22_post(client, key, prompt="Synthetic standalone prompt", **fields):
    return await client.post(
        "runs/standalone",
        content=json.dumps({"prompt": prompt, **fields}, ensure_ascii=True),
        headers={"Content-Type": "application/json", "Idempotency-Key": key},
    )


def t22_error(response, status, code):
    assert response.status_code == status
    body = response.json()
    t11_validate("Error", body)
    assert body["error"]["code"] == code and body["error"]["details"] == {}
    assert response.headers["cache-control"] == "no-store"


@contextlib.asynccontextmanager
async def t22_app_client(h, **overrides):
    config = {
        "default_model_config_id": "synthetic-t12-model",
        "enabled_model_config_ids": frozenset({"synthetic-t12-model"}),
        **overrides,
    }
    app = create_app(
        auth_url=h.services.auth_database.engine.url,
        api_url=h.cases.archive.engine.url,
        cli_authority="127.0.0.1:8000",
        **config,
    )
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url=h.client.base_url,
            headers=h.client.headers,
        ) as client,
    ):
        yield client


@pytest.mark.asyncio
async def test_t22_lost_ack_replays_durable_receipt_through_terminal_run(t21):
    class LostAcknowledgment(httpx.ASGITransport):
        async def handle_async_request(self, request):
            response = await super().handle_async_request(request)
            await response.aclose()
            raise httpx.ReadError("Synthetic lost acknowledgment", request=request)

    h, rows = t21.http, t21.rows
    key = "t22-durable-acceptance"
    prompt = "Synthetic é e\u0301 中文 🌿\t\r\n"
    model = {"model_config_id": "synthetic-t12-model"}
    before = t21.state()
    async with httpx.AsyncClient(
        transport=LostAcknowledgment(app=h.app),
        base_url=h.client.base_url,
        headers=h.client.headers,
    ) as lost:
        with pytest.raises(httpx.ReadError, match="Synthetic lost acknowledgment"):
            await t22_post(lost, key, prompt, **model)

    run_id = uuid.UUID(
        rows.actor("SELECT run_id FROM runtime.operation_ledger").stdout.strip()
    )
    assert run_id.version == 7
    target = RunTarget(rows.session.user_id, run_id)
    receipt = {"run_id": str(run_id), "kind": "standalone", "status": "pending"}
    durable = t12_state(rows)
    async with t22_app_client(
        h,
        default_model_config_id="synthetic-replacement",
        enabled_model_config_ids=frozenset({"synthetic-replacement"}),
    ) as restarted:
        replay = await t22_post(restarted, key, prompt, **model)
    assert replay.status_code == 201 and replay.json() == receipt
    t11_validate("AcceptedStandaloneRun", replay.json())
    assert t12_state(rows) == durable
    run = t21.record(target)
    assert (
        run["input_text"] == prompt and run["model_config_id"] == "synthetic-t12-model"
    )
    assert run["conversation_id"] is run["input_message_id"] is None
    assert run["memory_project_hint"] is run["assistant_message_id"] is None

    path = f"runs/{run_id}"
    assert (
        t19_resource(await h.client.get(path), target, "pending")["kind"]
        == "standalone"
    )
    for denied in (
        h.foreign.get(path),
        h.foreign.get(path + "/events"),
        h.foreign.post(path + "/cancel"),
    ):
        t22_error(await denied, 404, "not_found")

    provider = T16Provider(TextDelta(text="Synthetic result"), Completed())
    assert await t21.executor(provider).execute(target) == "completed"
    completed = t19_resource(await h.client.get(path), target, "completed")
    assert completed["final_text"] == "Synthetic result"
    async with asyncio.timeout(15):
        [frame] = t18_frames(await h.client.get(path + "/events"), target)
    assert (frame["event"], frame["status"], frame["text"]) == (
        "run.snapshot",
        "completed",
        completed["final_text"],
    )
    assert (
        t19_resource(await h.client.post(path + "/cancel"), target, "completed")
        == completed
    )
    replay = await t22_post(h.client, key, prompt, **model)
    assert replay.status_code == 201 and replay.json() == receipt
    result_expiry = datetime.fromisoformat(t21.record(target)["result_expires_at"])
    with patch.object(SystemClock, "now", return_value=result_expiry):
        t22_error(await h.client.get(path), 404, "not_found")
        replay = await t22_post(h.client, key, prompt, **model)
        assert replay.status_code == 201 and replay.json() == receipt
    assert t21.state() == before


@pytest.mark.asyncio
async def test_t22_concurrent_quota_is_owner_scoped_and_replay_precedes_admission(t21):
    h, rows = t21.http, t21.rows
    commands = [
        ("t22-concurrent-one", {}),
        ("t22-concurrent-two", {"model_config_id": "synthetic-override"}),
    ]
    responses = await asyncio.gather(
        *(t22_post(h.client, key, **fields) for key, fields in commands)
    )
    assert sorted(response.status_code for response in responses) == [201, 429]
    winner = next(
        i for i, response in enumerate(responses) if response.status_code == 201
    )
    loser = 1 - winner
    t22_error(responses[loser], 429, "rate_limited")
    key, fields = commands[winner]
    receipt = responses[winner].json()
    run_id = uuid.UUID(receipt["run_id"])
    foreign = await t22_post(h.foreign, key, **fields)
    assert foreign.status_code == 201 and foreign.json()["run_id"] != str(run_id)
    assert rows.actor("SELECT count(*) FROM runtime.model_runs").stdout.strip() == "1"
    assert (
        rows.actor("SELECT count(*) FROM runtime.operation_ledger").stdout.strip()
        == "1"
    )
    replays = await asyncio.gather(
        *(t22_post(h.client, key, **fields) for _ in range(2))
    )
    assert all(
        replay.status_code == 201 and replay.json() == receipt for replay in replays
    )
    t22_error(
        await t22_post(h.client, key, "Different synthetic prompt", **fields),
        409,
        "idempotency_key_conflict",
    )

    lease = await t21.store.claim(RunTarget(rows.session.user_id, run_id))
    assert not isinstance(lease, str)
    other_key, other_fields = commands[loser]
    t22_error(await t22_post(h.client, other_key, **other_fields), 429, "rate_limited")
    path = f"runs/{run_id}"
    assert t19_resource(
        await h.client.post(path + "/cancel"), lease.target, "running", http_status=202
    )["cancellation_requested"]
    await t21.store.finish(lease, Cancelled())
    async with asyncio.timeout(15):
        [frame] = t18_frames(await h.client.get(path + "/events"), lease.target)
    assert frame["status"] == "cancelled"
    assert (await t22_post(h.client, other_key, **other_fields)).status_code == 201


@pytest.mark.asyncio
async def test_t22_applies_deployment_quota_override(t21):
    async with t22_app_client(t21.http, standalone_max_outstanding=2) as client:
        for key in ("t22-config-one", "t22-config-two"):
            assert (await t22_post(client, key)).status_code == 201
        t22_error(await t22_post(client, "t22-config-three"), 429, "rate_limited")


@pytest.mark.asyncio
async def test_t22_quota_above_postgres_offset_range_accepts_new_run(t21):
    key = "t22-config-large"
    async with t22_app_client(t21.http, standalone_max_outstanding=2**63 + 1) as client:
        accepted = await t22_post(client, key)
        assert accepted.status_code == 201
        replay = await t22_post(client, key)
    assert replay.status_code == 201 and replay.json() == accepted.json()
    assert (
        t21.rows.actor("SELECT run_id FROM runtime.operation_ledger").stdout.strip()
        == accepted.json()["run_id"]
    )


@pytest.mark.asyncio
async def test_t22_retained_expiry_preserves_evidence_and_fingerprint_precedence(t21):
    from mimir_backend.standalone_postgres import _Admissions

    client, rows = t21.http.client, t21.rows
    key = "t22-ledger-expiry"
    accepted = await t22_post(client, key)
    assert accepted.status_code == 201
    cutoff = datetime.fromisoformat(
        rows.actor("SELECT retained_until FROM runtime.operation_ledger").stdout.strip()
    )
    before = t12_state(rows)
    for instant, expected in ((cutoff - timedelta(microseconds=1), 201), (cutoff, 410)):
        with patch(
            "mimir_backend.standalone_postgres._Admissions",
            side_effect=lambda sql, _, instant=instant: _Admissions(
                sql, FixedArchiveClock(instant)
            ),
        ):
            replay = await t22_post(client, key)
            if expected == 201:
                assert replay.status_code == 201 and replay.json() == accepted.json()
            else:
                t22_error(replay, expected, "operation_expired")
            t22_error(
                await t22_post(client, key, "Changed synthetic prompt"),
                409,
                "idempotency_key_conflict",
            )
        assert t12_state(rows) == before


@pytest.mark.asyncio
async def test_t22_validation_and_browser_transport_preserve_acceptance_state(t21):
    h, rows = t21.http, t21.rows
    key = "t22-input-validation"
    before = t12_state(rows)
    for prompt, fields in (
        ("", {}),
        ("Synthetic\x00prompt", {}),
        ("\ud800", {}),
        ("Synthetic", {"model_config_id": None}),
        ("Synthetic", {"model_config_id": "synthetic-unknown"}),
        ("Synthetic", {"project_id": rows.project}),
        ("Synthetic", {"memory_project_hint": rows.project}),
        ("Synthetic", {"user_id": rows.user}),
    ):
        t22_error(
            await t22_post(h.client, key, prompt, **fields), 422, "invalid_request"
        )
    for prompt in ("x" * 1_048_577, "é" * 524_289):
        t22_error(await t22_post(h.client, key, prompt), 413, "payload_too_large")
    for headers in ({}, [("Idempotency-Key", key)] * 2, {"Idempotency-Key": "bad"}):
        rejected = await h.client.post(
            "runs/standalone", json={"prompt": "Synthetic"}, headers=headers
        )
        t22_error(rejected, 422, "invalid_request")
    t22_error(await t22_post(h.web, key), 401, "unauthenticated")
    origin = {"Origin": "https://browser.invalid", "X-Mimir-CSRF": "1"}
    login = await h.web.post(
        "auth/login",
        headers=origin,
        json={
            "username": h.services.username,
            "password": h.services.password,
            "client_type": "web",
        },
    )
    assert login.status_code == 201
    for headers in (
        {},
        {"Origin": "https://browser.invalid"},
        origin | {"Origin": "https://foreign.invalid"},
    ):
        rejected = await h.web.post(
            "runs/standalone",
            json={"prompt": "Synthetic"},
            headers=headers | {"Idempotency-Key": key},
        )
        t22_error(rejected, 403, "forbidden")
    assert t12_state(rows) == before
    prompt = "é" * 524_288
    accepted = await h.web.post(
        "runs/standalone",
        json={"prompt": prompt},
        headers=origin | {"Idempotency-Key": key},
    )
    assert accepted.status_code == 201
    target = RunTarget(rows.session.user_id, uuid.UUID(accepted.json()["run_id"]))
    assert t21.record(target)["input_text"] == prompt


@pytest.mark.asyncio
async def test_t22_rejects_model_integer_beyond_json_parser_limit_without_accepting(
    t21,
):
    h, rows = t21.http, t21.rows
    before = t12_state(rows)
    key = "t22-model-integer-limit"
    number = "1" * 4301
    raw = f'{{"prompt":"Synthetic","model_config_id":{number}}}'
    with pytest.raises(ValueError):
        json.loads(raw)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=h.app, raise_app_exceptions=False),
        base_url=h.client.base_url,
        headers=h.client.headers,
    ) as client:
        rejected = await client.post(
            "runs/standalone",
            content=raw,
            headers={"Content-Type": "application/json", "Idempotency-Key": key},
        )
    t22_error(rejected, 422, "invalid_request")
    assert number not in rejected.text
    assert t12_state(rows) == before
    assert (await t22_post(h.client, key)).status_code == 201


@pytest.mark.asyncio
async def test_t22_commit_failure_rolls_back_run_and_acceptance(t21):
    client, rows = t21.http.client, t21.rows
    key = "t22-rollback-retry"
    before = t12_state(rows)
    function = "runtime.t22_reject_" + uuid.uuid4().hex
    rows.database.sql(f"""
        CREATE FUNCTION {function}() RETURNS trigger LANGUAGE plpgsql AS $body$
        BEGIN
            IF NEW.user_id='{rows.user}' THEN
                RAISE EXCEPTION 'Synthetic T22 private detail' USING ERRCODE='23514';
            END IF;
            RETURN NEW;
        END $body$;
        CREATE CONSTRAINT TRIGGER t22_reject_insert AFTER INSERT ON runtime.operation_ledger
        DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION {function}();
    """)
    try:
        failed = await t22_post(client, key)
        t22_error(failed, 503, "dependency_unavailable")
        assert b"Synthetic T22 private detail" not in failed.content
        assert t12_state(rows) == before
    finally:
        rows.database.sql(
            f"DROP TRIGGER t22_reject_insert ON runtime.operation_ledger; DROP FUNCTION {function}()"
        )
    assert (await t22_post(client, key)).status_code == 201


# T23 operation recovery and bounded ledger maintenance on real PostgreSQL 18.
V011 = "V011__operation_ledger_cleanup.sql"
T23_PURGE = "runtime.purge_operation_ledger"


@pytest.fixture(scope="module")
def t23_database(tmp_path_factory):
    stack = DatabaseStack(tmp_path_factory.mktemp("t23-recovery"), through_version=11)
    try:
        stack.start()
        stack.migrate()
        yield stack
    finally:
        stack.cleanup()


@pytest_asyncio.fixture
async def t23_http(t23_database):
    async with _archive_http_harness(t23_database) as h:
        yield h


def t23_project_receipt(rows, project, key, days, *, resolved=False):
    resolved_column = ",resolved_at" if resolved else ""
    resolved_value = f",CURRENT_TIMESTAMP-interval '{days} days'" if resolved else ""
    return f"""
        INSERT INTO runtime.operation_ledger(user_id,operation_type,idempotency_key,
            request_fingerprint,project_id,accepted_at,retained_until,tombstone_until{resolved_column})
        VALUES ('{rows.user}','project_create','{key}',sha256('synthetic'::bytea),
            '{project}',CURRENT_TIMESTAMP-interval '{days} days',
            CURRENT_TIMESTAMP-interval '{days} days'+interval '720 hours',
            CURRENT_TIMESTAMP-interval '{days} days'+interval '1440 hours'{resolved_value})
    """


def t23_touch_cleanup(rows, batch=100):
    return rows.actor(
        f"SELECT {T23_PURGE}('{rows.user}',{batch})", role="maintenance"
    ).stdout.strip()


def test_t23_fresh_v011_migration_privileges_and_force_rls(t23_database):
    stack = t23_database
    history = "SELECT version,checksum,success FROM public.flyway_schema_history ORDER BY installed_rank"
    before = stack.sql(history).stdout
    assert [line.split("|")[0] for line in before.splitlines()] == [
        f"{n:03}" for n in range(1, 12)
    ]
    assert stack.sql("SHOW server_version_num").stdout.strip().startswith("18")
    stack.migrate()
    stack.flyway("validate")
    assert stack.sql(history).stdout == before
    assert (
        stack.sql("""
        SELECT relrowsecurity,relforcerowsecurity
        FROM pg_class WHERE oid='runtime.operation_ledger'::regclass
    """).stdout.strip()
        == "t|t"
    )
    assert (
        stack.sql(f"""
        SELECT pg_get_userbyid(proowner),prosecdef,proconfig
        FROM pg_proc WHERE oid='{T23_PURGE}(uuid,integer)'::regprocedure
    """).stdout.strip()
        == 'mimir_owner|t|{"search_path=pg_catalog, pg_temp",row_security=on}'
    )
    rows = ArchiveRows(stack)
    rows.seed()
    rows.actor(
        t23_project_receipt(rows, rows.project, "protected-row", 61, resolved=True)
    )
    for role in RUNTIME:
        assert stack.sql(f"""
            SELECT has_function_privilege('mimir_{role}','{T23_PURGE}(uuid,integer)','EXECUTE'),
                   has_table_privilege('mimir_{role}','runtime.operation_ledger','DELETE,TRUNCATE')
        """).stdout.strip() == ("t|f" if role == "maintenance" else "f|f")
        assert (
            rows.actor(
                "DELETE FROM runtime.operation_ledger", role=role, check=False
            ).returncode
            != 0
        )
        if role != "maintenance":
            assert (
                rows.actor(
                    f"SELECT {T23_PURGE}('{rows.user}',1)", role=role, check=False
                ).returncode
                != 0
            )
    assert (
        stack.sql(f"""
        SELECT NOT EXISTS (
            SELECT FROM pg_proc, LATERAL aclexplode(proacl) a
            WHERE oid='{T23_PURGE}(uuid,integer)'::regprocedure
                AND a.grantee=0 AND a.privilege_type='EXECUTE')
    """).stdout.strip()
        == "t"
    )
    assert (
        stack.sql(
            f"SELECT {T23_PURGE}('{rows.user}',1)", "mimir_maintenance", check=False
        ).returncode
        != 0
    )
    foreign = ArchiveRows(stack)
    foreign.seed()
    assert (
        foreign.actor(
            f"SELECT {T23_PURGE}('{rows.user}',1)", role="maintenance", check=False
        ).returncode
        != 0
    )
    for invalid in ("0", "-1", "101", "NULL"):
        assert (
            rows.actor(
                f"SELECT {T23_PURGE}('{rows.user}',{invalid})",
                role="maintenance",
                check=False,
            ).returncode
            != 0
        )
    assert (
        stack.sql(
            "SELECT idempotency_key FROM runtime.operation_ledger", "mimir_api"
        ).stdout.strip()
        == ""
    )
    assert (
        rows.actor(
            "SET row_security=off; SELECT idempotency_key FROM runtime.operation_ledger",
            check=False,
        ).returncode
        != 0
    )
    assert (
        rows.actor(
            "SELECT idempotency_key FROM runtime.operation_ledger"
        ).stdout.strip()
        == "protected-row"
    )


def t23_historical_conversation(rows, key, *, branch, resolved):
    identity = str(uuid.uuid7())
    accepted_at = "CURRENT_TIMESTAMP-interval '61 days'"
    # V010 used the application clock for the resource and transaction time
    # for the receipt. Model their offset without changing PostgreSQL's clock.
    created_at = f"{accepted_at}+interval '1 millisecond'"
    parent = f"'{rows.conversation}'" if branch else "NULL"
    revision = f"'{rows.revision}'" if branch else "NULL"
    mode = "'replace_message'" if branch else "NULL"
    kind = "branch_create" if branch else "conversation_create"
    resolution = accepted_at if resolved else "NULL"
    rows.actor(f"""
        INSERT INTO archive.conversations(conversation_id,user_id,project_id,title,
            parent_conversation_id,branch_point_revision_id,branch_mode,created_at,updated_at)
        VALUES ('{identity}','{rows.user}','{rows.project}','Synthetic historical conversation',
            {parent},{revision},{mode},{created_at},{created_at});
        INSERT INTO runtime.operation_ledger(user_id,operation_type,idempotency_key,
            request_fingerprint,conversation_id,conversation_version,accepted_at,retained_until,
            tombstone_until,resolved_at)
        VALUES ('{rows.user}','{kind}','{key}',sha256('synthetic'::bytea),
            '{identity}',1,{accepted_at},{accepted_at}+interval '720 hours',
            {accepted_at}+interval '1440 hours',{resolution})
    """)
    return identity


def test_t23_upgrade_preserves_recorded_and_ambiguous_historical_evidence(tmp_path):
    stack = DatabaseStack(tmp_path, through_version=10)
    try:
        stack.start()
        stack.migrate()
        rows, reloaded = ArchiveRows(stack), ArchiveRows(stack)
        # V010 has no enabled commit timestamp tracking or original-transaction
        # field. A reload can reproduce the same visible receipt and row values.
        assert stack.sql("SHOW track_commit_timestamp").stdout.strip() == "off"
        rows.owner(f"""
            INSERT INTO archive.users(user_id,status,created_at)
            VALUES ('{rows.user}','active',CURRENT_TIMESTAMP-interval '120 days')
        """)
        unproven, expired, retained = (str(uuid.uuid7()) for _ in range(3))
        rows.actor(f"""
            INSERT INTO archive.projects(project_id,user_id,name,created_at) VALUES
                ('{rows.project}','{rows.user}','Synthetic project',CURRENT_TIMESTAMP-interval '120 days'),
                ('{unproven}','{rows.user}','Synthetic legacy',CURRENT_TIMESTAMP-interval '61 days'),
                ('{expired}','{rows.user}','Synthetic expired',CURRENT_TIMESTAMP-interval '61 days'),
                ('{retained}','{rows.user}','Synthetic retained',CURRENT_TIMESTAMP-interval '20 days');
            INSERT INTO archive.conversations(conversation_id,user_id,project_id,title,created_at,updated_at)
                VALUES ('{rows.conversation}','{rows.user}','{rows.project}','Synthetic parent',
                    CURRENT_TIMESTAMP-interval '120 days',CURRENT_TIMESTAMP-interval '120 days');
            INSERT INTO archive.messages(message_id,user_id,conversation_id,ordinal,role,status,created_at)
                VALUES ('{rows.message}','{rows.user}','{rows.conversation}',1,'user','completed',
                    CURRENT_TIMESTAMP-interval '120 days');
            INSERT INTO archive.message_revisions(revision_id,user_id,message_id,
                revision_number,content_text,created_at)
                VALUES ('{rows.revision}','{rows.user}','{rows.message}',1,'Synthetic legacy revision',
                    CURRENT_TIMESTAMP-interval '120 days');
            UPDATE archive.messages SET current_revision_id='{rows.revision}'
                WHERE message_id='{rows.message}';
            {t23_project_receipt(rows, unproven, "project-unproven", 61)};
            {t23_project_receipt(rows, expired, "project-expired", 61, resolved=True)};
            {t23_project_receipt(rows, retained, "project-retained", 20, resolved=True)};
            {t23_project_receipt(rows, rows.project, "project-contradictory", 150)}
        """)
        reloaded.owner(f"""
            INSERT INTO archive.users(user_id,status,created_at)
                VALUES ('{reloaded.user}','active',CURRENT_TIMESTAMP-interval '120 days');
            INSERT INTO archive.projects(project_id,user_id,name,created_at)
                VALUES ('{reloaded.project}','{reloaded.user}','Synthetic legacy',
                    CURRENT_TIMESTAMP-interval '61 days');
            {t23_project_receipt(reloaded, reloaded.project, "project-bulk-reload", 61)}
        """)
        canonical_ids = []
        for kind in ("conversation", "branch"):
            for state in ("explicitly-resolved", "unresolved"):
                canonical_ids.append(
                    t23_historical_conversation(
                        rows,
                        f"{kind}-{state}",
                        branch=kind == "branch",
                        resolved=state == "explicitly-resolved",
                    )
                )

        history = "SELECT version,checksum FROM public.flyway_schema_history WHERE version<>'011' ORDER BY installed_rank"
        before = stack.sql(history).stdout
        evidence = """
            SELECT idempotency_key,accepted_at,retained_until,tombstone_until,resolved_at
            FROM runtime.operation_ledger ORDER BY idempotency_key
        """
        initial = {
            line.split("|")[0]: line
            for line in rows.actor(evidence).stdout.splitlines()
        }
        assert len(initial) == 8
        assert len([row for row in initial.values() if row.endswith("|")]) == 4
        reload_evidence = reloaded.actor(evidence).stdout.strip()
        assert reload_evidence.startswith(
            "project-bulk-reload|"
        ) and reload_evidence.endswith("|")
        for table in ("projects", "conversations", "users"):
            stack.sql(f"VACUUM (FREEZE) archive.{table}")
        stack.sql("VACUUM (FREEZE) runtime.operation_ledger")
        shutil.copy(ROOT / "backend/migrations" / V011, stack.migrations / V011)
        stack.migrate()
        stack.flyway("validate")
        assert stack.sql(history).stdout == before

        # The initial bulk transaction includes account provisioning. An
        # ordinary profile update rewrites only that account tuple. Afterward
        # both histories satisfy the previous physical-tuple heuristic.
        tuple_shape = """
            SELECT p.xmin=l.xmin,p.cmin::text::bigint<l.cmin::text::bigint,
                   p.created_at=l.accepted_at,u.xmin<>l.xmin
            FROM runtime.operation_ledger l
                JOIN archive.projects p USING (user_id,project_id)
                JOIN archive.users u USING (user_id)
            WHERE l.idempotency_key IN ('project-unproven','project-bulk-reload')
        """
        assert reloaded.actor(tuple_shape).stdout.strip() == "t|t|t|f"
        assert t23_touch_cleanup(reloaded) == "0"
        assert (
            reloaded.actor(f"""
            UPDATE archive.users SET display_name='Synthetic profile edit'
            WHERE user_id='{reloaded.user}' AND status='active'
            RETURNING display_name
        """).stdout.strip()
            == "Synthetic profile edit"
        )
        assert (
            reloaded.actor(tuple_shape).stdout.strip()
            == rows.actor(tuple_shape).stdout.strip()
            == "t|t|t|t"
        )
        assert t23_touch_cleanup(reloaded) == "0"
        assert reloaded.actor(evidence).stdout.strip() == reload_evidence

        assert t23_touch_cleanup(rows) == "3"
        deleted = {
            "project-expired",
            "conversation-explicitly-resolved",
            "branch-explicitly-resolved",
        }
        final = {
            line.split("|")[0]: line
            for line in rows.actor(evidence).stdout.splitlines()
        }
        assert final == {key: row for key, row in initial.items() if key not in deleted}
        assert t23_touch_cleanup(rows) == "0"
        for identity in canonical_ids:
            assert (
                rows.actor(
                    f"SELECT count(*) FROM archive.conversations WHERE conversation_id='{identity}'"
                ).stdout.strip()
                == "1"
            )
        assert (
            rows.actor(
                f"SELECT count(*) FROM archive.projects WHERE project_id IN ('{expired}','{retained}','{unproven}')"
            ).stdout.strip()
            == "3"
        )
    finally:
        stack.cleanup()


@pytest.mark.asyncio
async def test_t23_project_lost_ack_atomicity_and_concealed_expiry(t23_http):
    from mimir_backend.archive_operations import PostgresOperations

    h, rows = t23_http, t23_http.cases
    key = "lost-project-ack"
    path = f"operations/project_create/{key}"

    class LostAcknowledgment(httpx.ASGITransport):
        async def handle_async_request(self, request):
            response = await super().handle_async_request(request)
            assert response.status_code == 201
            await response.aclose()
            raise httpx.ReadError("Synthetic lost acknowledgment", request=request)

    async with httpx.AsyncClient(
        transport=LostAcknowledgment(app=h.app),
        base_url=h.client.base_url,
        headers=h.client.headers,
    ) as client:
        with pytest.raises(httpx.ReadError, match="Synthetic lost acknowledgment"):
            await client.post(
                "projects",
                json={"name": "Synthetic recovered project"},
                headers={"Idempotency-Key": key},
            )

    result = await h.client.get(path)
    assert result.status_code == 200 and result.headers["cache-control"] == "no-store"
    payload = result.json()
    t11_validate("Operation", payload)
    identity = payload["project_id"]
    assert payload == {
        "project_id": identity,
        "operation_type": "project_create",
        "status": "accepted",
        "idempotency_key": key,
        "run_id": None,
        "conversation_id": None,
        "accepted_at": payload["accepted_at"],
    }
    assert (
        rows.actor(
            f"SELECT project_id,resolved_at=accepted_at FROM runtime.operation_ledger WHERE idempotency_key='{key}'"
        ).stdout.strip()
        == f"{identity}|t"
    )
    assert (await h.client.get(f"projects/{identity}")).status_code == 200
    t22_error(await h.foreign.get(path), 404, "operation_unknown")

    original = PostgresOperations.accept

    async def rollback_after_receipt(self, *args):
        await original(self, *args)
        raise ArchiveStorageError("Synthetic failure after ledger insert")

    with patch.object(PostgresOperations, "accept", rollback_after_receipt):
        rejected = await h.client.post(
            "projects",
            json={"name": "Synthetic rolled back project"},
            headers={"Idempotency-Key": "rollback-t23-project"},
        )
        t22_error(rejected, 503, "dependency_unavailable")
    t22_error(
        await h.client.get("operations/project_create/rollback-t23-project"),
        404,
        "operation_unknown",
    )
    assert (
        rows.actor(
            "SELECT count(*) FROM archive.projects WHERE name='Synthetic rolled back project'"
        ).stdout.strip()
        == "0"
    )

    for age, expected, code in (
        (29, 200, None),
        (30, 410, "operation_expired"),
        (59, 410, "operation_expired"),
    ):
        age_key = f"project-age-{age}"
        rows.actor(t23_project_receipt(rows, identity, age_key, age, resolved=True))
        lookup = f"operations/project_create/{age_key}"
        response = await h.client.get(lookup)
        assert response.status_code == expected
        if code:
            t22_error(response, expected, code)
        t22_error(await h.foreign.get(lookup), 404, "operation_unknown")
    rows.owner(f"DELETE FROM archive.projects WHERE project_id='{identity}'")
    for item in (
        path,
        "operations/project_create/project-age-30",
        "operations/project_create/project-age-59",
        "operations/project_create/unseen-key",
        "operations/project_create/bad",
        "operations/unsupported/unseen-key",
    ):
        t22_error(await h.client.get(item), 404, "operation_unknown")
    t22_error(await h.web.get(path), 401, "unauthenticated")


@pytest.mark.asyncio
async def test_t23_legacy_lookup_shapes_ordering_and_fences(t23_http):
    h, rows = t23_http, t23_http.cases
    response = await h.client.post(
        "conversations",
        json={"title": "Synthetic created conversation", "project_id": rows.project},
        headers={"Idempotency-Key": "create-t23-legacy"},
    )
    assert response.status_code == 201
    branch_path = f"conversations/{rows.conversation}/branches"
    branch_command = {
        "mode": "after_revision",
        "source_revision_id": rows.revision,
        "expected_conversation_version": 1,
    }
    branch_headers = {"Idempotency-Key": "branch-t23-legacy"}
    branch = await h.client.post(
        branch_path, json=branch_command, headers=branch_headers
    )
    assert branch.status_code == 201
    assert rows.actor("""
        SELECT operation_type,resolved_at=accepted_at
        FROM runtime.operation_ledger
        WHERE idempotency_key IN ('create-t23-legacy','branch-t23-legacy')
        ORDER BY operation_type
    """).stdout.strip().splitlines() == [
        "branch_create|t",
        "conversation_create|t",
    ]
    message = await t12_post(h, key="message-t23-legacy")
    assert message.status_code == 201
    # Message submission advanced the parent version. The old version still
    # replays the original branch and accepted message while their receipts exist.
    replay = await h.client.post(
        branch_path, json=branch_command, headers=branch_headers
    )
    assert replay.status_code == 201 and replay.json() == branch.json()
    replay = await t12_post(h, key="message-t23-legacy")
    assert replay.status_code == 201 and replay.json() == message.json()
    conflict = await t12_post(
        h, t12_body(text="Synthetic conflicting request"), key="message-t23-legacy"
    )
    t22_error(conflict, 409, "idempotency_key_conflict")
    standalone = await t22_post(h.client, "run-t23-legacy", "Synthetic standalone")
    assert standalone.status_code == 201

    cases = (
        (
            "conversation_create",
            "create-t23-legacy",
            response.json()["conversation_id"],
            None,
        ),
        ("branch_create", "branch-t23-legacy", branch.json()["conversation_id"], None),
        (
            "message_submit",
            "message-t23-legacy",
            rows.conversation,
            message.json()["run_id"],
        ),
        ("standalone_submit", "run-t23-legacy", None, standalone.json()["run_id"]),
    )
    for kind, key, conversation, run in cases:
        path = f"operations/{kind}/{key}"
        receipt = await h.client.get(path)
        assert receipt.status_code == 200
        payload = receipt.json()
        t11_validate("Operation", payload)
        assert payload == {
            "operation_type": kind,
            "idempotency_key": key,
            "run_id": run,
            "conversation_id": conversation,
            "status": "accepted",
            "accepted_at": payload["accepted_at"],
        }
        t22_error(await h.foreign.get(path), 404, "operation_unknown")
    run_id = standalone.json()["run_id"]
    rows.actor(rows.running_sql(run_id), role="worker")
    rows.actor(
        f"""
        UPDATE runtime.model_runs SET status='completed',execution_token=NULL,
            lease_expires_at=NULL,completed_at=CURRENT_TIMESTAMP,final_text='Synthetic result',
            result_expires_at=CURRENT_TIMESTAMP+interval '168 hours' WHERE run_id='{run_id}';
        UPDATE runtime.operation_ledger SET status='completed',resolved_at=CURRENT_TIMESTAMP
            WHERE run_id='{run_id}'
        """,
        role="worker",
    )
    result_expiry = datetime.fromisoformat(
        rows.actor(
            f"SELECT result_expires_at FROM runtime.model_runs WHERE run_id='{run_id}'"
        ).stdout.strip()
    )
    with patch.object(SystemClock, "now", return_value=result_expiry):
        t22_error(await h.client.get(f"runs/{run_id}"), 404, "not_found")
        receipt = await h.client.get("operations/standalone_submit/run-t23-legacy")
        assert receipt.status_code == 200 and receipt.json()["run_id"] == run_id
        assert receipt.json()["status"] == "completed"
    rows.fence(rows.conversation)
    for kind, key, _, _ in cases[1:3]:
        t22_error(
            await h.client.get(f"operations/{kind}/{key}"), 404, "operation_unknown"
        )


def test_t23_cleanup_retention_batch_owner_isolation_and_late_terminal_resolution(
    t23_database,
):
    rows = RuntimeRows(t23_database)
    foreign = ArchiveRows(t23_database)
    rows.seed()
    foreign.seed()
    for age in (29, 30, 59, 60, 61):
        rows.actor(
            t23_project_receipt(
                rows, rows.project, f"deadline-project-{age}", age, resolved=True
            )
        )
    foreign.actor(
        t23_project_receipt(
            foreign, foreign.project, "foreign-deadline", 61, resolved=True
        )
    )

    rows.actor(rows.run_sql(kind="standalone"))
    aged = (
        rows.operation_sql("late-terminal-proof", kind="standalone_submit")
        .replace(
            "retained_until,tombstone_until",
            "accepted_at,retained_until,tombstone_until",
        )
        .replace(
            "CURRENT_TIMESTAMP+interval '720 hours'",
            "CURRENT_TIMESTAMP-interval '61 days',CURRENT_TIMESTAMP-interval '31 days'",
        )
        .replace(
            "CURRENT_TIMESTAMP+interval '1440 hours'",
            "CURRENT_TIMESTAMP-interval '1 day'",
        )
    )
    rows.actor(aged)
    timestamps = (
        "SELECT accepted_at,retained_until,tombstone_until FROM runtime.operation_ledger "
        "WHERE idempotency_key='late-terminal-proof'"
    )
    before = rows.actor(timestamps).stdout
    eligible = (
        "SELECT idempotency_key FROM runtime.operation_ledger ORDER BY idempotency_key"
    )
    assert t23_touch_cleanup(rows, batch=1) == "1"
    assert rows.actor(eligible).stdout.strip().splitlines() == [
        "deadline-project-29",
        "deadline-project-30",
        "deadline-project-59",
        "deadline-project-60",
        "late-terminal-proof",
    ]
    assert t23_touch_cleanup(rows, batch=1) == "1"
    assert t23_touch_cleanup(rows) == "0"
    assert foreign.actor(eligible).stdout.strip() == "foreign-deadline"

    # Run and receipt terminal resolution are recorded together in the worker
    # transaction. The original deadlines are already in the past.
    rows.actor(rows.running_sql(), role="worker")
    rows.actor(
        rows.finish_sql()
        + f""";
        UPDATE runtime.operation_ledger SET status='cancelled',resolved_at=clock_timestamp()
        WHERE run_id='{rows.run}'
        """,
        role="worker",
    )
    assert rows.actor(timestamps).stdout == before
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(t23_touch_cleanup, rows, 1) for _ in range(2)]
        assert sorted(job.result(timeout=15) for job in jobs) == ["0", "1"]
    assert rows.actor(eligible).stdout.strip().splitlines() == [
        "deadline-project-29",
        "deadline-project-30",
        "deadline-project-59",
    ]
    assert (
        rows.actor(
            f"SELECT status FROM runtime.model_runs WHERE run_id='{rows.run}'"
        ).stdout.strip()
        == "cancelled"
    )
    assert (
        rows.actor(
            f"SELECT count(*) FROM archive.projects WHERE project_id='{rows.project}'"
        ).stdout.strip()
        == "1"
    )
    assert (
        rows.actor(
            f"SELECT count(*) FROM archive.conversations WHERE conversation_id='{rows.conversation}'"
        ).stdout.strip()
        == "1"
    )


@pytest.mark.asyncio
async def test_t23_cleanup_skips_concurrent_http_replay(t23_http):
    from mimir_backend.archive_operations import PostgresOperations
    from mimir_backend.operation_recovery import PostgresOperationCleanup

    h, rows = t23_http, t23_http.cases
    key = "cleanup-replay-race"
    headers = {"Idempotency-Key": key}
    command = {"name": "Synthetic project"}
    acknowledgement = asyncio.Event()
    release = asyncio.Event()
    original = PostgresOperations.replay

    async def hold_resolved_replay(self, kind, request_key, fingerprint):
        try:
            return await original(self, kind, request_key, fingerprint)
        except OperationExpired:
            acknowledgement.set()
            await release.wait()
            raise

    # Use the original producer fingerprint and acceptance trigger. An aged
    # receipt is a synthetic import with the same fingerprint and owner identity.
    created = await h.client.post("projects", json=command, headers=headers)
    assert created.status_code == 201
    identity = created.json()["project_id"]
    rows.owner(f"""
        WITH seed AS (
            DELETE FROM runtime.operation_ledger WHERE idempotency_key='{key}'
            RETURNING user_id,operation_type,idempotency_key,request_fingerprint,project_id
        )
        INSERT INTO runtime.operation_ledger(user_id,operation_type,idempotency_key,
            request_fingerprint,project_id,accepted_at,retained_until,tombstone_until,resolved_at)
        SELECT user_id,operation_type,idempotency_key,request_fingerprint,project_id,
            CURRENT_TIMESTAMP-interval '61 days',CURRENT_TIMESTAMP-interval '31 days',
            CURRENT_TIMESTAMP-interval '1 day',CURRENT_TIMESTAMP-interval '61 days'
        FROM seed
    """)
    cleanup = PostgresOperationCleanup(h.services.maintenance_database.engine.url)
    try:
        with patch.object(PostgresOperations, "replay", hold_resolved_replay):
            pending = asyncio.create_task(
                h.client.post("projects", json=command, headers=headers)
            )
            try:
                await asyncio.wait_for(acknowledgement.wait(), 10)
                assert (
                    await asyncio.wait_for(cleanup.purge(rows.session.user_id, 1), 10)
                    == 0
                )
            finally:
                release.set()
                reply = await asyncio.wait_for(pending, 10)
            t22_error(reply, 410, "operation_expired")
        assert await cleanup.purge(rows.session.user_id, 1) == 1
        t22_error(
            await h.client.get(f"operations/project_create/{key}"),
            404,
            "operation_unknown",
        )
        assert (await h.client.get(f"projects/{identity}")).status_code == 200
        assert rows.actor("SELECT count(*) FROM archive.projects").stdout.strip() == "2"
    finally:
        await cleanup.close()


# T24 uses independent HTTP clients and the production auth and archive roles.
@pytest.fixture(scope="module")
def t24_database(tmp_path_factory):
    stack = DatabaseStack(tmp_path_factory.mktemp("t24-sessions"), through_version=11)
    try:
        stack.start()
        stack.migrate()
        yield stack
    finally:
        stack.cleanup()


@pytest_asyncio.fixture
async def t24_http(t24_database):
    async with _archive_http_harness(t24_database) as harness:
        yield harness


def t24_metadata(response, user_id):
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert "set-cookie" not in response.headers
    body = response.json()
    t11_validate("Session", body)
    assert body["user_id"] == str(user_id)
    assert body["client_type"] == "cli"
    return (
        datetime.fromisoformat(body["expires_at"]),
        datetime.fromisoformat(body["absolute_expires_at"]),
    )


async def t24_login(client, services, *, client_type="cli", headers=None):
    return await client.post(
        "auth/login",
        json={
            "username": services.username,
            "password": services.password,
            "client_type": client_type,
        },
        headers=headers,
    )


@pytest.mark.asyncio
async def test_t24_http_concurrent_clients_renew_the_same_bearer(t24_http):
    h = t24_http
    services = h.services
    token = services.seed_session(
        created="-20 days", used="-2 days", idle="+10 days", absolute="+70 days"
    )
    digest = services.tokens.digest(token)
    original = await services.repository.lookup_session(digest)
    assert original is not None
    count_sql = f"SELECT count(*) FROM auth.sessions WHERE user_id='{services.user}'"
    count_before = services.stack.sql(count_sql).stdout
    client_options = {
        "base_url": h.client.base_url,
        "headers": {"Authorization": f"Bearer {token}"},
    }
    blocker = create_async_engine(
        services.auth_database.engine.url.set(
            username="postgres",
            password=services.stack.passwords["postgres_bootstrap"].read_text().strip(),
        ),
        hide_parameters=True,
    )
    try:
        async with (
            httpx.AsyncClient(
                **client_options, transport=httpx.ASGITransport(app=h.app)
            ) as first,
            httpx.AsyncClient(
                **client_options, transport=httpx.ASGITransport(app=h.app)
            ) as second,
            asyncio.TaskGroup() as requests,
        ):
            async with blocker.begin() as connection:
                # Both renewals must reach the database before either can commit.
                await connection.execute(
                    text("SELECT FROM archive.users WHERE user_id=:user FOR UPDATE"),
                    {"user": services.user},
                )
                first_read = requests.create_task(first.get("auth/session"))
                second_read = requests.create_task(second.get("auth/session"))
                await services.wait_for_auth_lock(minimum=2)

            responses = await asyncio.wait_for(
                asyncio.gather(first_read, second_read), timeout=10
            )
            deadlines = []
            for response in responses:
                idle, absolute = t24_metadata(response, services.user)
                assert idle > original.expires_at
                assert absolute == original.absolute_expires_at
                deadlines.append(idle)
            renewed = await services.repository.lookup_session(digest)
            assert renewed is not None and renewed.revoked_at is None
            assert renewed.last_used_at > original.last_used_at
            assert renewed.expires_at == renewed.last_used_at + timedelta(days=30)
            assert renewed.expires_at == max(deadlines)
            assert renewed.absolute_expires_at == original.absolute_expires_at

            # Both clients still use their original bearer for an ordinary request.
            for client in (first, second):
                profile = await client.get("users/me")
                assert profile.status_code == 200
                assert profile.json()["user_id"] == str(services.user)
                assert "set-cookie" not in profile.headers

        after_profile = await services.repository.lookup_session(digest)
        assert after_profile is not None
        assert after_profile.last_used_at > renewed.last_used_at
        assert after_profile.expires_at == after_profile.last_used_at + timedelta(
            days=30
        )
        assert after_profile.absolute_expires_at == original.absolute_expires_at
        assert services.stack.sql(count_sql).stdout == count_before
    finally:
        await blocker.dispose()


@pytest.mark.asyncio
async def test_t24_http_expiry_ceiling_and_fresh_login_fallback(t24_http):
    h = t24_http
    services = h.services
    capped = services.seed_session(
        created="-89 days", used="-1 day", idle="+12 hours", absolute="+1 day"
    )
    capped_digest = services.tokens.digest(capped)
    capped_header = {"Authorization": f"Bearer {capped}"}
    original = await services.repository.lookup_session(capped_digest)
    assert original is not None
    assert original.expires_at < original.absolute_expires_at
    for _ in range(2):
        metadata = await h.client.get("auth/session", headers=capped_header)
        idle, absolute = t24_metadata(metadata, services.user)
        assert idle == absolute == original.absolute_expires_at
    renewed = await services.repository.lookup_session(capped_digest)
    assert renewed is not None
    assert renewed.expires_at == renewed.absolute_expires_at

    # Observe the exact ceiling using the clock seam and the real persisted session.
    with patch.object(SystemClock, "now", return_value=renewed.absolute_expires_at):
        denied = await h.client.get("users/me", headers=capped_header)
    t22_error(denied, 401, "unauthenticated")
    assert await services.repository.lookup_session(capped_digest) == renewed

    # The idle deadline has passed in both PostgreSQL and the application clock.
    expired = services.seed_session(idle="0 seconds")
    expired_digest = services.tokens.digest(expired)
    expired_header = {"Authorization": f"Bearer {expired}"}
    expired_state = await services.repository.lookup_session(expired_digest)
    assert expired_state is not None
    assert expired_state.expires_at < expired_state.absolute_expires_at
    t22_error(
        await h.client.get("auth/session", headers=expired_header),
        401,
        "unauthenticated",
    )

    async with httpx.AsyncClient(
        base_url=h.client.base_url,
        transport=httpx.ASGITransport(app=h.app),
    ) as unauthenticated:
        assert (await unauthenticated.post("auth/refresh")).status_code == 404
        assert "/api/v1/auth/refresh" not in h.app.openapi()["paths"]
        login = await t24_login(unauthenticated, services)
        assert login.status_code == 201
        assert login.headers["cache-control"] == "no-store"
        assert "set-cookie" not in login.headers
        body = login.json()
        assert set(body) == {"access_token", "session"}
        t11_validate("Session", body["session"])
        assert body["session"]["user_id"] == str(services.user)
        assert body["session"]["client_type"] == "cli"
        fresh_token = body["access_token"]
        fresh_digest = services.tokens.digest(fresh_token)
        issued_fresh_token = fresh_digest not in (capped_digest, expired_digest)
        assert issued_fresh_token

        fresh_header = {"Authorization": f"Bearer {fresh_token}"}
        profile = await unauthenticated.get("users/me", headers=fresh_header)
        assert profile.status_code == 200
        assert profile.json()["user_id"] == str(services.user)
        t22_error(
            await unauthenticated.get("users/me", headers=expired_header),
            401,
            "unauthenticated",
        )
    assert await services.repository.lookup_session(expired_digest) == expired_state


@pytest.mark.asyncio
async def test_t24_http_logout_disable_and_bearer_owner_isolation(t24_http):
    h = t24_http
    services = h.services
    issued = await services.login()
    bearer = {"Authorization": f"Bearer {issued.token}"}
    digest = services.tokens.digest(issued.token)
    original = await services.repository.lookup_session(digest)
    assert original is not None

    # A bearer cannot be used as the browser credential, and an unknown bearer
    # cannot resolve to either authenticated owner.
    t22_error(
        await h.web.get(
            "auth/session", headers={"Cookie": f"__Host-mimir_session={issued.token}"}
        ),
        401,
        "unauthenticated",
    )
    t22_error(
        await h.client.get(
            "auth/session",
            headers={"Authorization": f"Bearer {services.tokens.generate()}"},
        ),
        401,
        "unauthenticated",
    )
    assert await services.repository.lookup_session(digest) == original

    web_login = await t24_login(
        h.web,
        services,
        client_type="web",
        headers={"Origin": "https://browser.invalid", "X-Mimir-CSRF": "1"},
    )
    assert web_login.status_code == 201
    browser_token = h.web.cookies["__Host-mimir_session"]
    browser_digest = services.tokens.digest(browser_token)
    browser_session = await services.repository.lookup_session(browser_digest)
    assert browser_session is not None and browser_session.client_type == ClientType.WEB
    t22_error(
        await h.client.get(
            "auth/session", headers={"Authorization": f"Bearer {browser_token}"}
        ),
        401,
        "unauthenticated",
    )
    assert await services.repository.lookup_session(browser_digest) == browser_session
    assert (await h.web.get("users/me")).status_code == 200

    logged_out = await h.client.post("auth/logout", headers=bearer)
    assert logged_out.status_code == 204 and not logged_out.content
    revoked = await services.repository.lookup_session(digest)
    assert revoked is not None and revoked.revoked_at is not None
    t22_error(
        await h.client.get("auth/session", headers=bearer), 401, "unauthenticated"
    )
    assert await services.repository.lookup_session(digest) == revoked

    # Logout affects only the presented token. A foreign valid bearer cannot
    # read the owning client's project or impersonate that client.
    project_path = f"projects/{h.cases.project}"
    assert (await h.client.get(project_path)).status_code == 200
    t22_error(await h.foreign.get(project_path), 404, "not_found")
    t24_metadata(await h.foreign.get("auth/session"), h.foreign_session.user_id)

    second = await services.login()
    second_header = {"Authorization": f"Bearer {second.token}"}
    t24_metadata(
        await h.client.get("auth/session", headers=second_header), services.user
    )
    assert await services.admin.disable(services.user)
    t22_error(await h.client.get(project_path), 401, "unauthenticated")
    t22_error(await h.web.get("auth/session"), 401, "unauthenticated")
    t22_error(
        await h.client.get("auth/session", headers=second_header),
        401,
        "unauthenticated",
    )
    async with httpx.AsyncClient(
        base_url=h.client.base_url,
        transport=httpx.ASGITransport(app=h.app),
    ) as unauthenticated:
        t22_error(await t24_login(unauthenticated, services), 401, "unauthenticated")
    t24_metadata(await h.foreign.get("auth/session"), h.foreign_session.user_id)


@pytest.mark.asyncio
async def test_t24_http_failed_renewal_preserves_state_and_recovers(t24_http):
    h = t24_http
    services = h.services
    token = services.seed_session()
    digest = services.tokens.digest(token)
    bearer = {"Authorization": f"Bearer {token}"}
    original = await services.repository.lookup_session(digest)
    assert original is not None
    services.stack.sql(
        "REVOKE EXECUTE ON FUNCTION auth.renew_session(bytea) FROM mimir_auth"
    )
    try:
        response = await h.client.get("users/me", headers=bearer)
        t22_error(response, 503, "dependency_unavailable")
        assert set(response.json()) == {"error", "request_id"}
        assert await services.repository.lookup_session(digest) == original
    finally:
        services.stack.sql(
            "GRANT EXECUTE ON FUNCTION auth.renew_session(bytea) TO mimir_auth"
        )
    idle, absolute = t24_metadata(
        await h.client.get("auth/session", headers=bearer), services.user
    )
    assert idle > original.expires_at
    assert absolute == original.absolute_expires_at


# T25 verifies the existing PATCH route on the current migration baseline.
@pytest.fixture(scope="module")
def t25_database(tmp_path_factory):
    stack = DatabaseStack(
        tmp_path_factory.mktemp("t25-project-move"), through_version=11
    )
    try:
        stack.start()
        stack.migrate()
        yield stack
    finally:
        stack.cleanup()


@pytest_asyncio.fixture
async def t25_http(t25_database):
    async with _archive_http_harness(t25_database) as harness:
        yield harness


async def t25_project(client, key):
    response = await client.post(
        "projects", json={"name": key}, headers={"Idempotency-Key": key}
    )
    assert response.status_code == 201
    return response.json()["project_id"]


@pytest.mark.asyncio
async def test_t25_http_move_unassign_and_reassign_preserve_history_and_provenance(
    t25_http,
):
    h, rows = t25_http, t25_http.cases
    path = f"conversations/{rows.conversation}"
    rows.actor(rows.run_sql() + ";" + rows.job_sql())
    rows.actor(rows.running_sql(), role="worker")
    completed, assistant_revision = rows.success_sql()
    rows.actor(completed + ";" + rows.ingestion_sql(assistant_revision), role="worker")

    initial = (await h.client.get(path)).json()
    t11_validate("ConversationDetail", initial)
    branch = await h.client.post(
        f"{path}/branches",
        json={
            "mode": "after_revision",
            "source_revision_id": rows.revision,
            "expected_conversation_version": initial["conversation_version"],
        },
        headers={"Idempotency-Key": "t25-frozen-branch"},
    )
    assert branch.status_code == 201
    child_path = f"conversations/{branch.json()['conversation_id']}"
    child = (await h.client.get(child_path)).json()
    assert child["project_id"] == initial["project_id"] == rows.project
    parent_history = (await h.client.get(f"{path}/messages")).json()
    child_history = (await h.client.get(f"{child_path}/messages")).json()
    for history in (parent_history, child_history):
        t11_validate("ListMessages", history)
    assert {item["revision_id"] for item in parent_history["items"]} == {
        rows.revision,
        assistant_revision,
    }
    assert [item["revision_id"] for item in child_history["items"]] == [rows.revision]
    destination = await t25_project(h.client, "t25-owned-destination")

    provenance_sql = f"""
        SELECT * FROM runtime.memory_ingestions
            WHERE user_id='{rows.user}' ORDER BY ingestion_id
    """
    provenance = rows.database.sql(provenance_sql).stdout.splitlines()
    assert len(provenance) == 1
    assert (
        f"|{rows.conversation}|{rows.project}|{rows.revision}|{assistant_revision}|"
        in provenance[0]
    )
    archive_sql = f"""
        SELECT * FROM archive.messages WHERE user_id='{rows.user}' ORDER BY message_id;
        SELECT * FROM archive.message_revisions WHERE user_id='{rows.user}' ORDER BY revision_id;
        SELECT * FROM archive.conversation_branch_revisions
            WHERE user_id='{rows.user}' ORDER BY conversation_id,ordinal;
        SELECT * FROM runtime.jobs WHERE user_id='{rows.user}' ORDER BY job_id;
        SELECT * FROM runtime.outbox_events WHERE user_id='{rows.user}' ORDER BY event_id
    """
    archive_before = rows.database.sql(archive_sql).stdout

    previous = {key: value for key, value in initial.items() if key != "active_run_id"}
    initial_update = datetime.fromisoformat(initial["updated_at"])
    stored_update_sql = (
        "SELECT updated_at FROM archive.conversations "
        f"WHERE conversation_id='{rows.conversation}'"
    )
    for step, project_id in enumerate((destination, None, rows.project), start=1):
        expected_update = initial_update + timedelta(seconds=step)
        command = {
            "expected_conversation_version": previous["conversation_version"],
            "project_id": project_id,
        }
        t11_validate("ConversationPatch", command)
        with patch.object(SystemClock, "now", return_value=expected_update):
            response = await h.client.patch(path, json=command)
        assert response.status_code == 200
        changed = response.json()
        t11_validate("Conversation", changed)
        committed = changed | {
            "updated_at": datetime.fromisoformat(changed["updated_at"])
        }
        assert committed == previous | {
            "project_id": project_id,
            "conversation_version": previous["conversation_version"] + 1,
            "updated_at": expected_update,
        }
        assert (
            datetime.fromisoformat(rows.actor(stored_update_sql).stdout.strip())
            == expected_update
        )
        detail = await h.client.get(path)
        assert detail.status_code == 200
        assert detail.json() == changed | {"active_run_id": None}
        listing = await h.client.get("conversations")
        assert listing.status_code == 200
        assert changed in listing.json()["items"]
        assert (await h.client.get(child_path)).json() == child
        assert (await h.client.get(f"{path}/messages")).json() == parent_history
        assert (await h.client.get(f"{child_path}/messages")).json() == child_history
        assert rows.database.sql(archive_sql).stdout == archive_before
        assert rows.database.sql(provenance_sql).stdout.splitlines() == provenance
        previous = changed

    with patch.object(
        SystemClock, "now", return_value=expected_update + timedelta(seconds=1)
    ):
        for noop in ({}, {"project_id": rows.project}):
            response = await h.client.patch(
                path,
                json={
                    "expected_conversation_version": previous["conversation_version"],
                    **noop,
                },
            )
            assert response.status_code == 200 and response.json() == previous
    assert (
        datetime.fromisoformat(rows.actor(stored_update_sql).stdout.strip())
        == expected_update
    )


@pytest.mark.asyncio
async def test_t25_http_foreign_missing_and_stale_project_moves_have_no_effect(
    t25_http,
):
    h, rows = t25_http, t25_http.cases
    path = f"conversations/{rows.conversation}"
    destination = await t25_project(h.client, "t25-scoped-destination")
    foreign_project = await t25_project(h.foreign, "t25-foreign-destination")
    foreign = await h.foreign.post(
        "conversations",
        json={"project_id": foreign_project},
        headers={"Idempotency-Key": "t25-foreign-conversation"},
    )
    assert foreign.status_code == 201
    foreign_path = f"conversations/{foreign.json()['conversation_id']}"
    before = (await h.client.get(path)).json()
    foreign_before = (await h.foreign.get(foreign_path)).json()
    version = before["conversation_version"]

    for client, target, project_id in (
        (h.client, path, foreign_project),
        (h.client, path, str(uuid.uuid7())),
        (h.foreign, path, foreign_project),
        (h.client, foreign_path, destination),
        (h.client, f"conversations/{uuid.uuid7()}", destination),
    ):
        response = await client.patch(
            target,
            json={"expected_conversation_version": version, "project_id": project_id},
        )
        t22_error(response, 404, "not_found")
        assert (await h.client.get(path)).json() == before
        assert (await h.foreign.get(foreign_path)).json() == foreign_before

    t22_error(
        await h.client.patch(path, json={"project_id": destination}),
        422,
        "invalid_request",
    )
    assert (await h.client.get(path)).json() == before
    moved = await h.client.patch(
        path, json={"expected_conversation_version": version, "project_id": destination}
    )
    assert moved.status_code == 200
    t22_error(
        await h.client.patch(
            path, json={"expected_conversation_version": version, "project_id": None}
        ),
        409,
        "conversation_version_conflict",
    )
    assert (await h.client.get(path)).json() == moved.json() | {"active_run_id": None}
    assert (await h.foreign.get(foreign_path)).json() == foreign_before


@pytest.mark.asyncio
async def test_t25_http_concurrent_project_moves_commit_once(t25_http):
    h, rows = t25_http, t25_http.cases
    path = f"conversations/{rows.conversation}"
    destination = await t25_project(h.client, "t25-concurrent-destination")
    before = (await h.client.get(path)).json()
    version = before["conversation_version"]

    blocker = create_async_engine(
        h.services.auth_database.engine.url.set(
            username="postgres",
            password=rows.database.passwords["postgres_bootstrap"].read_text().strip(),
        ),
        hide_parameters=True,
    )
    try:
        async with asyncio.TaskGroup() as requests:
            async with blocker.begin() as connection:
                # Hold only the conversation lock so a request can authenticate.
                await connection.execute(
                    text(
                        "SELECT FROM archive.conversations "
                        "WHERE conversation_id=:conversation FOR UPDATE"
                    ),
                    {"conversation": uuid.UUID(rows.conversation)},
                )
                pending = [
                    requests.create_task(
                        asyncio.wait_for(
                            h.client.patch(
                                path,
                                json={
                                    "expected_conversation_version": version,
                                    "project_id": project_id,
                                },
                            ),
                            timeout=20,
                        )
                    )
                    for project_id in (destination, None)
                ]
                # The other request can wait at auth renewal behind the first
                # request's account share lock, or already be at the row lock.
                await rows.wait_for_api_lock()
                deadline = time.monotonic() + 5
                while time.monotonic() < deadline:
                    waiting = rows.database.sql("""
                        SELECT count(*) FROM pg_stat_activity
                        WHERE usename IN ('mimir_auth', 'mimir_api')
                          AND wait_event_type='Lock'
                    """).stdout.strip()
                    if int(waiting) == 2:
                        break
                    await asyncio.sleep(0.02)
                else:
                    pytest.fail("Both PATCH requests did not reach PostgreSQL locks")
    finally:
        await blocker.dispose()

    replies = [task.result() for task in pending]
    assert sorted(response.status_code for response in replies) == [200, 409]
    for response, attempted_project in zip(replies, (destination, None), strict=True):
        if response.status_code == 409:
            t22_error(response, 409, "conversation_version_conflict")
            continue
        winner = response.json()
        t11_validate("Conversation", winner)
        assert winner["project_id"] == attempted_project
        assert winner["conversation_version"] == version + 1
        assert (await h.client.get(path)).json() == winner | {"active_run_id": None}


@pytest.mark.asyncio
async def test_t25_http_project_move_commit_failure_rolls_back_and_can_retry(t25_http):
    h, rows = t25_http, t25_http.cases
    path = f"conversations/{rows.conversation}"
    destination = await t25_project(h.client, "t25-rollback-destination")
    initial = (await h.client.get(path)).json()
    command = {
        "expected_conversation_version": initial["conversation_version"],
        "project_id": destination,
        "title": "Synthetic renamed conversation",
    }
    rows.database.sql(f"""
        CREATE FUNCTION archive.t25_reject_move() RETURNS trigger LANGUAGE plpgsql AS $body$
        BEGIN
            IF NEW.conversation_id='{rows.conversation}' AND NEW.project_id='{destination}' THEN
                RAISE EXCEPTION 'Synthetic T25 private detail' USING ERRCODE='23514';
            END IF;
            RETURN NEW;
        END $body$;
        CREATE CONSTRAINT TRIGGER t25_reject_move AFTER UPDATE ON archive.conversations
        DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION archive.t25_reject_move();
    """)
    try:
        failed = await h.client.patch(path, json=command)
        t22_error(failed, 503, "dependency_unavailable")
        assert b"Synthetic T25 private detail" not in failed.content
        assert (await h.client.get(path)).json() == initial
    finally:
        rows.database.sql("""
            DROP TRIGGER t25_reject_move ON archive.conversations;
            DROP FUNCTION archive.t25_reject_move()
        """)

    retried = await h.client.patch(path, json=command)
    assert retried.status_code == 200
    committed = retried.json()
    t11_validate("Conversation", committed)
    assert committed["project_id"] == destination
    assert committed["title"] == command["title"]
    assert committed["conversation_version"] == initial["conversation_version"] + 1
    assert (await h.client.get(path)).json() == committed | {"active_run_id": None}
