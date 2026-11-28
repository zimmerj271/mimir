-- T11 owner-approved extension; preserve V001--V008 and the shared ledger.
DO $guard$
BEGIN
    IF session_user <> 'mimir_migrator' OR current_user <> 'mimir_migrator' THEN
        RAISE EXCEPTION 'V009 requires the dedicated migration login';
    END IF;
END
$guard$;
SET ROLE mimir_owner;
ALTER TABLE runtime.operation_ledger ADD COLUMN project_id uuid;
ALTER TABLE runtime.operation_ledger DROP CONSTRAINT operation_ledger_operation_type_check;
ALTER TABLE runtime.operation_ledger ADD CONSTRAINT operation_ledger_operation_type_check
    CHECK (operation_type IN ('project_create','conversation_create','message_submit',
        'branch_create','standalone_submit'));
ALTER TABLE runtime.operation_ledger DROP CONSTRAINT operation_ledger_check3;
ALTER TABLE runtime.operation_ledger ADD CONSTRAINT operation_ledger_identity_check CHECK (
    (operation_type='project_create' AND project_id IS NOT NULL AND run_id IS NULL
        AND conversation_id IS NULL AND message_id IS NULL AND conversation_version IS NULL)
    OR (project_id IS NULL AND (
        (operation_type IN ('conversation_create','branch_create') AND conversation_id IS NOT NULL
            AND run_id IS NULL AND message_id IS NULL AND conversation_version IS NOT NULL)
        OR (operation_type='message_submit' AND run_id IS NOT NULL AND conversation_id IS NOT NULL
            AND message_id IS NOT NULL AND conversation_version IS NOT NULL)
        OR (operation_type='standalone_submit' AND run_id IS NOT NULL AND conversation_id IS NULL
            AND message_id IS NULL AND conversation_version IS NULL)))
);

-- Like existing conversation/run identities, historical project identities must
-- survive resource deletion. Validate owner integrity at acceptance, then freeze
-- the identity; a resource FK would contradict evidence retention.
CREATE OR REPLACE FUNCTION runtime.guard_operation() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog, pg_temp
AS $function$
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NEW.project_id IS NOT NULL AND NOT EXISTS (SELECT FROM archive.projects
            WHERE user_id=NEW.user_id AND project_id=NEW.project_id) THEN
            RAISE EXCEPTION 'operation requires an owned project identity'
                USING ERRCODE = '23514';
        END IF;
        IF NEW.conversation_id IS NOT NULL AND NOT EXISTS (SELECT FROM archive.conversations
            WHERE user_id=NEW.user_id AND conversation_id=NEW.conversation_id) THEN
            RAISE EXCEPTION 'operation requires an owned conversation identity'
                USING ERRCODE = '23514';
        END IF;
        IF NEW.run_id IS NOT NULL AND NOT EXISTS (SELECT FROM runtime.model_runs r
            WHERE r.user_id=NEW.user_id AND r.run_id=NEW.run_id
                AND ((NEW.operation_type='standalone_submit' AND r.kind='standalone')
                    OR (NEW.operation_type='message_submit' AND r.kind='conversation'
                        AND r.conversation_id=NEW.conversation_id AND r.input_message_id=NEW.message_id))) THEN
            RAISE EXCEPTION 'operation identity must match its owned run and input'
                USING ERRCODE = '23514';
        END IF;
        RETURN NEW;
    END IF;
    IF ROW(NEW.user_id,NEW.operation_type,NEW.idempotency_key,NEW.request_fingerprint,
            NEW.run_id,NEW.conversation_id,NEW.message_id,NEW.conversation_version,NEW.project_id,
            NEW.accepted_at,NEW.retained_until,NEW.tombstone_until)
        IS DISTINCT FROM ROW(OLD.user_id,OLD.operation_type,OLD.idempotency_key,OLD.request_fingerprint,
            OLD.run_id,OLD.conversation_id,OLD.message_id,OLD.conversation_version,OLD.project_id,
            OLD.accepted_at,OLD.retained_until,OLD.tombstone_until)
        OR (OLD.status <> 'accepted' AND NEW.status <> OLD.status)
        OR (OLD.resolved_at IS NOT NULL AND NEW.resolved_at IS DISTINCT FROM OLD.resolved_at) THEN
        RAISE EXCEPTION 'accepted operation identity, fingerprint and resolved evidence are immutable'
            USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END
$function$;
-- Existing FORCE RLS, policies and table INSERT/SELECT grants cover the new
-- identity. No additional role grants, deletion capability or definer routine.
RESET ROLE;
