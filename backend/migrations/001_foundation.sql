-- Each section specifies the exclusive application owner of these records.
REVOKE CREATE ON SCHEMA public FROM public;
REVOKE TEMP ON DATABASE postgres FROM public;
-- owner: portfolio
CREATE TABLE book (id uuid PRIMARY KEY, label text UNIQUE NOT NULL);
CREATE TABLE snapshot (
 book_id uuid PRIMARY KEY REFERENCES book, id uuid UNIQUE NOT NULL,
 source text NOT NULL, as_of timestamptz NOT NULL, cash numeric NOT NULL CHECK(cash>=0),
 debt numeric NOT NULL CHECK(debt>=0), committed numeric NOT NULL CHECK(committed BETWEEN 0 AND cash),
 UNIQUE(book_id,id)
);
CREATE TABLE holding (
 book_id uuid NOT NULL, snapshot_id uuid NOT NULL, instrument text NOT NULL,
 kind text NOT NULL, units numeric NOT NULL CHECK(units>0), mark numeric CHECK(mark>=0),
 PRIMARY KEY(book_id,snapshot_id,instrument),
 FOREIGN KEY(book_id,snapshot_id) REFERENCES snapshot(book_id,id)
);
-- owner: identity
CREATE TABLE owner_account (id boolean PRIMARY KEY CHECK(id), verifier text NOT NULL);
CREATE TABLE owner_session (
 token text PRIMARY KEY, csrf text NOT NULL, authenticated timestamptz NOT NULL,
 expires timestamptz NOT NULL, book_id uuid NOT NULL REFERENCES book,
 version bigint NOT NULL DEFAULT 1 CHECK(version>0)
);
-- owner: policy
CREATE TABLE control (
 singleton boolean PRIMARY KEY CHECK(singleton), deployment uuid UNIQUE NOT NULL,
 generation bigint NOT NULL CHECK(generation>=0), stopped boolean NOT NULL
);
CREATE TABLE preview (
 id uuid PRIMARY KEY, token text NOT NULL REFERENCES owner_session ON DELETE CASCADE,
 deployment uuid NOT NULL, generation bigint NOT NULL, book_id uuid NOT NULL,
 version bigint NOT NULL, expires timestamptz NOT NULL
);
-- owner: operations
CREATE TABLE schema_revision (version int PRIMARY KEY, deployment uuid NOT NULL);
CREATE TABLE receipt (
 id uuid PRIMARY KEY, operation text NOT NULL CHECK(operation IN ('stop','release')),
 preview_id uuid, deployment uuid NOT NULL, generation bigint UNIQUE NOT NULL,
 CHECK((operation='release')=(preview_id IS NOT NULL))
);
CREATE TABLE audit (
 seq bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, at_time timestamptz NOT NULL,
 event text NOT NULL, reference uuid NOT NULL, actor text NOT NULL DEFAULT 'owner'
);
CREATE TABLE pulse (
 singleton boolean PRIMARY KEY CHECK(singleton), started timestamptz NOT NULL,
 last_seen timestamptz NOT NULL, last_success timestamptz, failed_at timestamptz,
 gap_start timestamptz, gap_end timestamptz
);
CREATE TABLE job (
 id text PRIMARY KEY, lease_until timestamptz, completed timestamptz, attempts int NOT NULL DEFAULT 0
);
INSERT INTO job(id) VALUES ('verify-opening-v1');
GRANT SELECT ON book,snapshot,holding,control,schema_revision,pulse,job TO ami_api,ami_worker;
GRANT SELECT ON owner_account,receipt TO ami_api;
GRANT INSERT ON receipt,audit TO ami_api;
GRANT SELECT,INSERT,DELETE ON owner_session,preview TO ami_api;
GRANT UPDATE(book_id,version) ON owner_session TO ami_api;
GRANT UPDATE(generation,stopped) ON control TO ami_api;
GRANT INSERT,UPDATE ON pulse TO ami_worker;
GRANT UPDATE ON job TO ami_worker;
GRANT INSERT ON audit TO ami_worker;
