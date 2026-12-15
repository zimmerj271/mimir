-- T21 owner-approved domain additions. V001--V009 remain unchanged.
DO $guard$
BEGIN
    IF session_user <> 'mimir_migrator' OR current_user <> 'mimir_migrator' THEN
        RAISE EXCEPTION 'V010 requires the dedicated migration login';
    END IF;
END
$guard$;
SET ROLE mimir_owner;

ALTER TABLE runtime.model_runs ADD COLUMN memory_project_hint uuid
    CONSTRAINT standalone_memory_project_hint CHECK (kind='standalone' OR memory_project_hint IS NULL);
CREATE INDEX model_runs_active_standalone_owner ON runtime.model_runs (user_id)
    WHERE kind='standalone' AND status IN ('pending','running');

CREATE OR REPLACE FUNCTION runtime.guard_run() RETURNS trigger
LANGUAGE plpgsql SET search_path = pg_catalog, pg_temp
AS $function$
DECLARE
    purges_result boolean;
    clears_expired_checkpoint boolean;
    erases_terminal_artifacts boolean;
BEGIN
    IF TG_OP = 'UPDATE' THEN
        purges_result := OLD.artifacts_purged_at IS NULL
            AND NEW.artifacts_purged_at IS NOT NULL
            AND NEW.artifacts_purged_at <= clock_timestamp()
            AND (to_jsonb(NEW) - ARRAY['artifacts_purged_at','final_text',
                'input_text','memory_project_hint','checkpoint_text','checkpoint_sequence'])
                = (to_jsonb(OLD) - ARRAY['artifacts_purged_at','final_text',
                'input_text','memory_project_hint','checkpoint_text','checkpoint_sequence']);
        clears_expired_checkpoint := OLD.kind = 'standalone'
            AND OLD.status IN ('failed','cancelled','interrupted')
            AND OLD.completed_at + interval '168 hours' <= clock_timestamp()
            AND NEW.checkpoint_text = '';
        erases_terminal_artifacts := current_user = 'mimir_owner' AND OLD.kind = 'standalone'
            AND NEW.input_text IS NULL AND NEW.memory_project_hint IS NULL
            AND (purges_result OR
                CASE WHEN clears_expired_checkpoint
                THEN (to_jsonb(NEW) - ARRAY['input_text','memory_project_hint','checkpoint_text'])
                    = (to_jsonb(OLD) - ARRAY['input_text','memory_project_hint','checkpoint_text'])
                ELSE (to_jsonb(NEW) - ARRAY['input_text','memory_project_hint'])
                    = (to_jsonb(OLD) - ARRAY['input_text','memory_project_hint'])
                END);
        IF ROW(NEW.run_id,NEW.user_id,NEW.kind,NEW.conversation_id,NEW.input_message_id,
                NEW.model_config_id,NEW.created_at)
            IS DISTINCT FROM ROW(OLD.run_id,OLD.user_id,OLD.kind,OLD.conversation_id,
                OLD.input_message_id,OLD.model_config_id,OLD.created_at)
            OR (OLD.status IN ('completed','failed','cancelled','interrupted')
                AND NEW IS DISTINCT FROM OLD AND NOT erases_terminal_artifacts)
            OR (ROW(NEW.input_text,NEW.memory_project_hint)
                IS DISTINCT FROM ROW(OLD.input_text,OLD.memory_project_hint) AND NOT (
                    OLD.status IN ('completed','failed','cancelled','interrupted')
                    AND erases_terminal_artifacts))
            OR (NEW.checkpoint_sequence < OLD.checkpoint_sequence AND NEW.artifacts_purged_at IS NULL)
            OR (NEW.checkpoint_text IS DISTINCT FROM OLD.checkpoint_text
                AND NEW.checkpoint_sequence <= OLD.checkpoint_sequence AND NEW.artifacts_purged_at IS NULL
                AND NOT (current_user = 'mimir_owner' AND clears_expired_checkpoint))
            OR NEW.execution_generation < OLD.execution_generation THEN
            RAISE EXCEPTION 'run identity, terminal outcome and checkpoint sequence are immutable/monotonic'
                USING ERRCODE = '23514';
        END IF;
        IF NEW.status <> OLD.status AND NOT (
            (OLD.status = 'pending' AND NEW.status IN ('running','cancelled','interrupted','failed'))
            OR (OLD.status = 'running' AND NEW.status IN ('completed','failed','cancelled','interrupted'))) THEN
            RAISE EXCEPTION 'invalid run transition' USING ERRCODE = '23514';
        END IF;
        IF NEW.execution_token IS DISTINCT FROM OLD.execution_token AND NEW.execution_token IS NOT NULL
            AND NEW.execution_generation <= OLD.execution_generation THEN
            RAISE EXCEPTION 'new executor requires a newer generation' USING ERRCODE = '23514';
        END IF;
    ELSIF NEW.status <> 'pending' OR NEW.started_at IS NOT NULL
        OR NEW.execution_generation <> 0 OR NEW.checkpoint_sequence <> 0 OR NEW.checkpoint_text <> '' THEN
        RAISE EXCEPTION 'runs must be submitted pending and unclaimed without output' USING ERRCODE = '23514';
    END IF;
    -- A soft hint is checked at acceptance and kept until terminal cleanup. It has no
    -- restrictive FK because an archived or deleted project stops being a hint.
    IF TG_OP = 'INSERT' AND NEW.memory_project_hint IS NOT NULL
        AND NOT EXISTS (SELECT FROM archive.projects
            WHERE user_id=NEW.user_id AND project_id=NEW.memory_project_hint AND status='active') THEN
        RAISE EXCEPTION 'standalone memory hint requires an active owned project'
            USING ERRCODE = '23514';
    END IF;
    IF NEW.kind = 'conversation' THEN
        IF NOT EXISTS (SELECT FROM archive.messages WHERE user_id=NEW.user_id
            AND message_id=NEW.input_message_id AND conversation_id=NEW.conversation_id AND role='user')
            OR (NEW.assistant_message_id IS NOT NULL AND NOT EXISTS (SELECT FROM archive.messages
                WHERE user_id=NEW.user_id AND message_id=NEW.assistant_message_id
                    AND conversation_id=NEW.conversation_id AND role='assistant')) THEN
            RAISE EXCEPTION 'run messages must belong to its conversation and have the required roles'
                USING ERRCODE = '23514';
        END IF;
    END IF;
    RETURN NEW;
END
$function$;

-- One known run for one trusted actor. This routine works under the existing
-- FORCE RLS policy as a NOLOGIN owner without BYPASSRLS. It cannot enumerate
-- runs, return content, delete evidence, or change run status. Scheduling and
-- run discovery belong to T39; the operation ledger is not cleaned here.
CREATE FUNCTION runtime.purge_standalone_artifacts(actor uuid, target uuid)
RETURNS boolean
LANGUAGE sql SECURITY DEFINER
SET search_path = pg_catalog, pg_temp
SET row_security = on
AS $function$
    WITH cutoff AS (SELECT clock_timestamp() AS now),
    cleared AS (
        UPDATE runtime.model_runs r SET
            input_text = NULL,
            memory_project_hint = NULL,
            checkpoint_text = CASE
                WHEN (r.status='completed' AND r.result_expires_at <= cutoff.now)
                    OR (r.status<>'completed' AND r.completed_at + interval '168 hours' <= cutoff.now)
                THEN '' ELSE r.checkpoint_text END,
            final_text = CASE WHEN r.result_expires_at <= cutoff.now THEN NULL ELSE r.final_text END,
            checkpoint_sequence = CASE
                WHEN r.result_expires_at <= cutoff.now THEN 0 ELSE r.checkpoint_sequence END,
            artifacts_purged_at = CASE
                WHEN r.result_expires_at <= cutoff.now THEN cutoff.now ELSE r.artifacts_purged_at END
        FROM cutoff
        WHERE actor = nullif(current_setting('app.current_user_id', true), '')::uuid
            AND r.user_id=actor AND r.run_id=target AND r.kind='standalone'
            AND r.status IN ('completed','failed','cancelled','interrupted')
            AND r.artifacts_purged_at IS NULL
            AND NOT EXISTS (SELECT FROM runtime.operation_ledger l
                WHERE l.user_id=r.user_id AND l.run_id=r.run_id AND l.resolved_at IS NULL)
            AND (r.input_text IS NOT NULL OR r.memory_project_hint IS NOT NULL
                OR (r.status='completed' AND r.result_expires_at <= cutoff.now)
                OR (r.status<>'completed' AND r.completed_at + interval '168 hours' <= cutoff.now
                    AND r.checkpoint_text <> ''))
        RETURNING r.run_id
    )
    SELECT EXISTS (SELECT FROM cleared)
$function$;
REVOKE ALL ON FUNCTION runtime.purge_standalone_artifacts(uuid, uuid) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION runtime.purge_standalone_artifacts(uuid, uuid) TO mimir_maintenance;

RESET ROLE;
