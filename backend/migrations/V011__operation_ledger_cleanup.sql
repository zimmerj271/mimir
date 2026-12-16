-- T23 bounded maintenance for a designated owner, with V001–V010 unchanged.
DO $guard$
BEGIN
    IF session_user <> 'mimir_migrator' OR current_user <> 'mimir_migrator' THEN
        RAISE EXCEPTION 'V011 requires the dedicated migration login';
    END IF;
END
$guard$;
SET ROLE mimir_owner;

DROP INDEX runtime.operation_ledger_cleanup;
CREATE INDEX operation_ledger_cleanup ON runtime.operation_ledger
    (user_id, tombstone_until, operation_type, idempotency_key)
    WHERE resolved_at IS NOT NULL OR run_id IS NULL;

CREATE FUNCTION runtime.purge_operation_ledger(actor uuid, batch_size integer)
RETURNS integer
LANGUAGE plpgsql SECURITY DEFINER
SET search_path = pg_catalog, pg_temp
SET row_security = on
AS $function$
DECLARE
    cutoff timestamptz := clock_timestamp();
    receipt record;
    lock_identity text;
    lock_key bigint;
    deleted integer := 0;
BEGIN
    IF actor IS NULL OR actor IS DISTINCT FROM
        nullif(current_setting('app.current_user_id', true), '')::uuid THEN
        RAISE EXCEPTION 'Operation cleanup requires the designated owner'
            USING ERRCODE = '42501';
    END IF;
    IF batch_size IS NULL OR batch_size NOT BETWEEN 1 AND 100 THEN
        RAISE EXCEPTION 'Operation cleanup batch must be between 1 and 100'
            USING ERRCODE = '22023';
    END IF;

    FOR receipt IN
        SELECT l.operation_type, l.idempotency_key, l.resolved_at, l.tombstone_until
        FROM runtime.operation_ledger l
        WHERE l.user_id = actor
            AND (l.resolved_at IS NOT NULL OR l.run_id IS NULL)
            AND (
                (l.resolved_at IS NOT NULL AND l.tombstone_until <= cutoff
                    AND ((l.run_id IS NULL AND l.status = 'accepted')
                        OR (l.run_id IS NOT NULL AND l.status IN
                            ('completed', 'failed', 'cancelled', 'interrupted') AND NOT EXISTS (
                                SELECT FROM runtime.model_runs r WHERE r.user_id = l.user_id
                                    AND r.run_id = l.run_id
                                    AND (r.status <> l.status OR r.completed_at IS NULL
                                        OR r.completed_at > l.resolved_at)))))
                OR
                -- V010 creates the canonical row before its receipt in one
                -- transaction, separate from account provisioning. Require
                -- surviving normal tuple provenance and compatible immutable
                -- creation times. A logical reload or later update can erase
                -- this evidence, in which case preserve the receipt.
                (l.resolved_at IS NULL AND l.run_id IS NULL AND l.status = 'accepted'
                    AND l.xmin NOT IN ('0'::xid, '1'::xid, '2'::xid)
                    AND NOT EXISTS (SELECT FROM archive.users u
                        WHERE u.user_id = l.user_id AND u.xmin = l.xmin)
                    AND ((l.operation_type = 'project_create' AND EXISTS (
                            SELECT FROM archive.projects p WHERE p.user_id = l.user_id
                                AND p.project_id = l.project_id
                                AND p.xmin = l.xmin
                                AND p.cmin::text::bigint < l.cmin::text::bigint
                                AND p.created_at = l.accepted_at))
                        OR (l.operation_type IN ('conversation_create', 'branch_create') AND EXISTS (
                            SELECT FROM archive.conversations c WHERE c.user_id = l.user_id
                                AND c.conversation_id = l.conversation_id
                                AND c.xmin = l.xmin
                                AND c.cmin::text::bigint < l.cmin::text::bigint
                                AND c.conversation_version = l.conversation_version
                                AND c.created_at >= l.accepted_at
                                AND c.created_at < l.retained_until
                                AND (c.parent_conversation_id IS NOT NULL) =
                                    (l.operation_type = 'branch_create')))))
            )
        ORDER BY l.tombstone_until, l.operation_type, l.idempotency_key
        LIMIT batch_size
        FOR UPDATE OF l SKIP LOCKED
    LOOP
        -- Match the replay locks in PostgresOperations, PostgresMessageSubmissions
        -- and standalone admissions. Do not wait while holding ledger row locks.
        lock_identity := CASE WHEN receipt.operation_type = 'standalone_submit'
            THEN actor::text || ':standalone-admission'
            ELSE actor::text || ':' || receipt.operation_type || ':' || receipt.idempotency_key END;
        lock_key := ('x' || substr(encode(sha256(convert_to(lock_identity, 'UTF8')), 'hex'), 1, 16))
            ::bit(64)::bigint;
        IF NOT pg_try_advisory_xact_lock(lock_key) THEN
            CONTINUE;
        END IF;

        IF receipt.resolved_at IS NULL THEN
            UPDATE runtime.operation_ledger
            SET resolved_at = accepted_at
            WHERE user_id = actor AND operation_type = receipt.operation_type
                AND idempotency_key = receipt.idempotency_key;
        END IF;

        IF receipt.tombstone_until <= cutoff THEN
            DELETE FROM runtime.operation_ledger
            WHERE user_id = actor AND operation_type = receipt.operation_type
                AND idempotency_key = receipt.idempotency_key AND resolved_at IS NOT NULL;
            IF FOUND THEN
                deleted := deleted + 1;
            END IF;
        END IF;
    END LOOP;
    RETURN deleted;
END
$function$;
REVOKE ALL ON FUNCTION runtime.purge_operation_ledger(uuid, integer) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION runtime.purge_operation_ledger(uuid, integer) TO mimir_maintenance;
RESET ROLE;
