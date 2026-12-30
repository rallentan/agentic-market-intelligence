-- One transaction with the revision change. No historical authority is recreated.
-- owner: identity
DELETE FROM owner_session; -- revokes outstanding previews by FK cascade
ALTER TABLE owner_session
  ADD COLUMN session_id uuid UNIQUE NOT NULL DEFAULT gen_random_uuid(),
  ADD COLUMN last_seen timestamptz NOT NULL,
  ADD COLUMN release_blocked boolean NOT NULL DEFAULT false,
  ADD CHECK (authenticated <= last_seen AND last_seen < expires);
GRANT UPDATE(last_seen,release_blocked) ON owner_session TO ami_api;

-- owner: policy
ALTER TABLE preview ADD COLUMN issued timestamptz NOT NULL, ADD CHECK(issued < expires);

-- owner: operations
ALTER TABLE schema_revision ADD COLUMN legacy_through bigint NOT NULL DEFAULT 0;
UPDATE schema_revision SET version=2,legacy_through=(SELECT generation FROM control);
ALTER TABLE audit
  ADD COLUMN session_id uuid, ADD COLUMN book_id uuid, ADD COLUMN context_version bigint,
  ADD COLUMN authenticated timestamptz, ADD COLUMN issued timestamptz, ADD COLUMN expires timestamptz;
CREATE UNIQUE INDEX one_control_event ON audit(reference) WHERE event IN ('stop','release');
CREATE FUNCTION check_audit_actor() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF current_user='ami_worker' THEN
    IF NEW.actor <> 'worker' OR NEW.event <> 'verified' THEN
      RAISE EXCEPTION 'Worker audit scope' USING ERRCODE='42501';
    END IF;
  ELSIF current_user='ami_api' THEN
    IF NEW.actor <> 'owner' OR NEW.event NOT IN ('sign-in','sign-out','select','stop','release')
       OR NEW.session_id IS NULL OR NEW.context_version IS NULL OR NEW.book_id IS NULL
       OR NEW.authenticated IS NULL THEN
      RAISE EXCEPTION 'Owner audit scope' USING ERRCODE='42501';
    END IF;
  END IF;
  RETURN NEW;
END $$;
CREATE TRIGGER validate_actor BEFORE INSERT ON audit FOR EACH ROW EXECUTE FUNCTION check_audit_actor();
REVOKE INSERT ON audit FROM ami_worker;
GRANT INSERT(at_time,event,reference,actor) ON audit TO ami_worker;

-- Read-only evidence contract. A complete, unique receipt sequence starts at 1.
CREATE VIEW control_history AS
SELECT s.deployment, count(r.id) AS generation,
       coalesce((array_agg(r.operation ORDER BY r.generation DESC))[1]='stop',false) AS stopped
FROM schema_revision s LEFT JOIN receipt r ON true
LEFT JOIN audit a ON a.reference=r.id AND a.event=r.operation AND a.actor='owner'
WHERE s.version=2 AND (SELECT count(*) FROM schema_revision)=1
  AND (SELECT count(*) FROM audit WHERE event='bootstrap')=1
  AND EXISTS(SELECT 1 FROM audit WHERE event='bootstrap' AND reference=s.deployment AND actor='owner')
GROUP BY s.deployment,s.legacy_through
HAVING count(r.id)=count(a.seq)
  AND count(r.id)=(SELECT count(*) FROM audit WHERE event IN ('stop','release'))
  AND count(r.id)=coalesce(max(r.generation),0)
  AND coalesce(min(r.generation),1)=1
  AND count(r.id) >= s.legacy_through
  AND NOT EXISTS (
    SELECT 1 FROM receipt newer
    LEFT JOIN receipt older ON older.generation=newer.generation-1
    JOIN audit later ON later.reference=newer.id AND later.event=newer.operation
    LEFT JOIN audit earlier ON earlier.reference=older.id AND earlier.event=older.operation
    WHERE (newer.operation='release' AND older.operation IS DISTINCT FROM 'stop')
       OR earlier.seq>=later.seq
  )
  AND bool_and(r.id IS NULL OR (r.deployment=s.deployment AND
      (r.generation<=s.legacy_through OR
       (a.session_id IS NOT NULL AND a.book_id IS NOT NULL AND a.context_version IS NOT NULL
        AND a.authenticated IS NOT NULL AND a.authenticated<=a.at_time
        AND EXISTS (SELECT 1 FROM audit login WHERE login.event='sign-in'
          AND login.session_id=a.session_id AND login.authenticated=a.authenticated
          AND login.seq<a.seq)
        AND EXISTS (SELECT 1 FROM audit context WHERE context.event IN ('sign-in','select')
          AND context.session_id=a.session_id AND context.context_version=a.context_version
          AND context.book_id=a.book_id AND context.seq<a.seq)
        AND
        (r.operation='stop' OR (a.issued IS NOT NULL AND a.expires IS NOT NULL
          AND a.authenticated<=a.issued AND a.issued<=a.at_time AND a.at_time<a.expires
          AND a.expires<=a.authenticated+interval '10 minutes'
          AND a.expires<=a.issued+interval '2 minutes'))))));
GRANT SELECT ON control_history TO ami_api,ami_worker;

-- owner: portfolio
-- Never coerce to a scaled column before testing the original precision.
ALTER TABLE snapshot
  ADD CHECK(cash < 1000000000000 AND scale(cash)<=2),
  ADD CHECK(debt < 1000000000000 AND scale(debt)<=2),
  ADD CHECK(scale(committed)<=2);
ALTER TABLE holding
  ADD CHECK(units < 1000000000000 AND scale(units)<=8),
  ADD CHECK(mark < 1000000000000 AND scale(mark)<=2);
CREATE TABLE opening_identity (
  label text PRIMARY KEY, book_id uuid UNIQUE NOT NULL, snapshot_id uuid UNIQUE NOT NULL
);
INSERT INTO opening_identity SELECT b.label,b.id,s.id FROM book b JOIN snapshot s ON s.book_id=b.id
  WHERE b.label IN ('Paper A','Paper B');
GRANT SELECT ON opening_identity TO ami_worker;
-- owner: operations
CREATE TABLE worker_boundary (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, started timestamptz NOT NULL,
  observed timestamptz NOT NULL, previous_seen timestamptz, gap boolean NOT NULL
);
GRANT INSERT ON worker_boundary TO ami_worker;
