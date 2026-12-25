"""Store the legal corpus and its search indexes.

Additive. The zoning tables are not touched: `legal_instruments` and its neighbours belong to
one checked zoning dataset, so the corpus has tables of its own with the prefix `corpus_`.

A document is stored once for each revision (file, text and split), and a dataset lists the
revisions it uses. So a new dataset stores only the documents that changed. Vectors are keyed by
the exact text that was embedded, so unchanged text is never embedded twice.

Everything can be rebuilt with scripts/legal_index.py, so downgrade drops the tables.
"""

from alembic import op

revision = "0007_legal_retrieval"
down_revision = "0006_zoning_coverage"
branch_labels = None
depends_on = None

SHA = "~ '^[0-9a-f]{64}$'"
TABLES = (
    "corpus_datasets",
    "corpus_instruments",
    "corpus_documents",
    "corpus_dataset_documents",
    "corpus_pages",
    "corpus_provisions",
    "corpus_notes",
    "corpus_references",
    "corpus_amendments",
    "corpus_chunkings",
    "corpus_chunks",
    "corpus_embedding_profiles",
    "corpus_embeddings",
    "corpus_index_runs",
    "corpus_benchmark_runs",
)
# Rows that carry source text or its fingerprints. A change needs a new revision.
IMMUTABLE = ("corpus_pages", "corpus_provisions", "corpus_notes", "corpus_embeddings")


def upgrade():
    op.execute(f"""
CREATE TABLE corpus_datasets (
 sha256 text PRIMARY KEY CHECK(sha256 {SHA}),
 name text NOT NULL,
 version text NOT NULL,
 manifest jsonb NOT NULL,
 imported_at timestamptz NOT NULL DEFAULT now(),
 active boolean NOT NULL DEFAULT false
);
CREATE UNIQUE INDEX corpus_datasets_one_active ON corpus_datasets(name) WHERE active;
CREATE TABLE corpus_instruments (
 dataset text NOT NULL REFERENCES corpus_datasets(sha256) ON DELETE CASCADE,
 id text NOT NULL,
 title text NOT NULL,
 year integer,
 number text,
 type text NOT NULL,
 role text NOT NULL CHECK(role IN ('PRINCIPAL','SUBORDINATE','AMENDING','JUDGMENT','GUIDANCE')),
 territory text NOT NULL,
 domains text[] NOT NULL CHECK(cardinality(domains) > 0),
 authority text NOT NULL,
 priority integer NOT NULL,
 amends text,
 version_status text NOT NULL,
 applicability text NOT NULL,
 ai_use text NOT NULL,
 printed_date date,
 note text,
 amending_instruments jsonb NOT NULL CHECK(jsonb_typeof(amending_instruments)='array'),
 PRIMARY KEY(dataset,id),
 FOREIGN KEY(dataset,amends) REFERENCES corpus_instruments(dataset,id)
  DEFERRABLE INITIALLY DEFERRED
);
CREATE TABLE corpus_documents (
 revision text PRIMARY KEY CHECK(revision {SHA}),
 id text NOT NULL,
 instrument_id text NOT NULL,
 file_sha256 text NOT NULL CHECK(file_sha256 {SHA}),
 url text NOT NULL CHECK(url LIKE 'http%'),
 publisher text NOT NULL,
 authority_class text NOT NULL,
 file_kind text NOT NULL,
 page_count integer NOT NULL CHECK(page_count > 0),
 note text,
 UNIQUE(revision,id)
);
CREATE TABLE corpus_dataset_documents (
 dataset text NOT NULL,
 document_id text NOT NULL,
 instrument_id text NOT NULL,
 revision text NOT NULL,
 copy_rank integer NOT NULL CHECK(copy_rank >= 0),
 PRIMARY KEY(dataset,document_id),
 FOREIGN KEY(dataset,instrument_id) REFERENCES corpus_instruments(dataset,id) ON DELETE CASCADE,
 FOREIGN KEY(revision,document_id) REFERENCES corpus_documents(revision,id)
);
CREATE INDEX corpus_dataset_documents_revision ON corpus_dataset_documents(revision);
CREATE TABLE corpus_pages (
 revision text NOT NULL REFERENCES corpus_documents(revision) ON DELETE CASCADE,
 page integer NOT NULL CHECK(page > 0),
 method text NOT NULL CHECK(method IN ('native','embedded_ocr','ocr','blank','unread')),
 confidence real,
 printed_page text,
 start_offset integer NOT NULL CHECK(start_offset >= 0),
 raw_text text NOT NULL,
 PRIMARY KEY(revision,page)
);
CREATE TABLE corpus_provisions (
 revision text NOT NULL REFERENCES corpus_documents(revision) ON DELETE CASCADE,
 id text NOT NULL,
 ordinal integer NOT NULL CHECK(ordinal >= 0),
 parent_id text,
 citation_key text NOT NULL,
 kind text NOT NULL,
 number text NOT NULL,
 heading text,
 path text[] NOT NULL,
 start_offset integer NOT NULL CHECK(start_offset >= 0),
 end_offset integer NOT NULL CHECK(end_offset > start_offset),
 pdf_page integer NOT NULL,
 end_page integer NOT NULL,
 printed_page text,
 raw_text text NOT NULL,
 text_sha256 text NOT NULL,
 language text NOT NULL,
 text_status text NOT NULL,
 ai_use text NOT NULL,
 flags text[] NOT NULL,
 indexable boolean NOT NULL,
 candidate boolean NOT NULL,
 context boolean NOT NULL,
 quotable boolean NOT NULL,
 numerical boolean NOT NULL,
 user_evidence boolean NOT NULL,
 PRIMARY KEY(revision,id),
 UNIQUE(revision,ordinal),
 FOREIGN KEY(revision,parent_id) REFERENCES corpus_provisions(revision,id)
  DEFERRABLE INITIALLY DEFERRED,
 FOREIGN KEY(revision,pdf_page) REFERENCES corpus_pages(revision,page),
 CHECK(char_length(raw_text) = end_offset - start_offset),
 CHECK(text_sha256 = encode(sha256(convert_to(raw_text,'UTF8')),'hex')),
 CHECK(text_status NOT IN ('UNREADABLE','REQUIRES_REVIEW')
  OR NOT (quotable OR numerical OR user_evidence)),
 CHECK(text_status <> 'UNREADABLE' OR NOT (indexable OR candidate OR context)),
 CHECK(indexable OR NOT candidate)
);
CREATE INDEX corpus_provisions_key ON corpus_provisions(citation_key);
CREATE INDEX corpus_provisions_id ON corpus_provisions(id);
CREATE INDEX corpus_provisions_parent ON corpus_provisions(revision,parent_id);
CREATE TABLE corpus_notes (
 revision text NOT NULL,
 id text NOT NULL,
 relation text NOT NULL,
 label text NOT NULL,
 amending_instrument text,
 provision_id text NOT NULL,
 pdf_page integer NOT NULL,
 start_offset integer NOT NULL,
 end_offset integer NOT NULL CHECK(end_offset > start_offset),
 PRIMARY KEY(revision,id),
 FOREIGN KEY(revision,provision_id) REFERENCES corpus_provisions(revision,id) ON DELETE CASCADE
);
CREATE INDEX corpus_notes_provision ON corpus_notes(revision,provision_id);
CREATE TABLE corpus_references (
 dataset text NOT NULL REFERENCES corpus_datasets(sha256) ON DELETE CASCADE,
 id text NOT NULL,
 relation text NOT NULL,
 source_id text NOT NULL,
 source_instrument text NOT NULL,
 target_id text,
 target_instrument text,
 target_label text NOT NULL,
 resolution text NOT NULL CHECK(resolution IN ('RESOLVED','INSTRUMENT_ONLY','UNRESOLVED')),
 basis text NOT NULL,
 reference_text text NOT NULL,
 pdf_page integer NOT NULL,
 start_offset integer NOT NULL,
 end_offset integer NOT NULL CHECK(end_offset > start_offset),
 verification text NOT NULL,
 PRIMARY KEY(dataset,id),
 FOREIGN KEY(dataset,source_instrument) REFERENCES corpus_instruments(dataset,id)
  ON DELETE CASCADE,
 FOREIGN KEY(dataset,target_instrument) REFERENCES corpus_instruments(dataset,id)
  ON DELETE CASCADE,
 CHECK(resolution <> 'UNRESOLVED' OR target_id IS NULL),
 CHECK(target_id IS NULL OR target_instrument IS NOT NULL)
);
CREATE INDEX corpus_references_source ON corpus_references(dataset,source_id);
CREATE INDEX corpus_references_target ON corpus_references(dataset,target_id)
 WHERE target_id IS NOT NULL;
CREATE TABLE corpus_amendments (
 dataset text NOT NULL REFERENCES corpus_datasets(sha256) ON DELETE CASCADE,
 id text NOT NULL,
 relation text NOT NULL,
 amending_instrument text NOT NULL,
 amending_provision text NOT NULL,
 target_instrument text NOT NULL,
 target_number text,
 target_id text,
 pdf_page integer NOT NULL,
 start_offset integer NOT NULL,
 end_offset integer NOT NULL,
 basis text NOT NULL,
 verification text NOT NULL,
 PRIMARY KEY(dataset,id),
 FOREIGN KEY(dataset,amending_instrument) REFERENCES corpus_instruments(dataset,id)
  ON DELETE CASCADE,
 FOREIGN KEY(dataset,target_instrument) REFERENCES corpus_instruments(dataset,id)
  ON DELETE CASCADE
);
CREATE INDEX corpus_amendments_target ON corpus_amendments(dataset,target_id);
CREATE TABLE corpus_chunkings (
 id text PRIMARY KEY CHECK(id {SHA}),
 config jsonb NOT NULL
);
CREATE TABLE corpus_chunks (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 chunking text NOT NULL REFERENCES corpus_chunkings(id),
 revision text NOT NULL,
 ordinal integer NOT NULL CHECK(ordinal >= 0),
 provision_id text NOT NULL,
 unit_id text NOT NULL,
 member_ids text[] NOT NULL CHECK(cardinality(member_ids) > 0),
 start_offset integer NOT NULL CHECK(start_offset >= 0),
 end_offset integer NOT NULL CHECK(end_offset > start_offset),
 token_count integer NOT NULL CHECK(token_count > 0),
 context_prefix text NOT NULL,
 search_text text NOT NULL CHECK(btrim(search_text) <> ''),
 input_sha256 text NOT NULL CHECK(input_sha256 {SHA}),
 lexemes tsvector GENERATED ALWAYS AS (
  setweight(to_tsvector('english'::regconfig, context_prefix),'B') ||
  setweight(to_tsvector('english'::regconfig, search_text),'A')) STORED,
 UNIQUE(chunking,revision,ordinal),
 FOREIGN KEY(revision,provision_id) REFERENCES corpus_provisions(revision,id) ON DELETE CASCADE,
 FOREIGN KEY(revision,unit_id) REFERENCES corpus_provisions(revision,id) ON DELETE CASCADE
);
CREATE INDEX corpus_chunks_lexemes ON corpus_chunks USING gin(lexemes);
CREATE INDEX corpus_chunks_input ON corpus_chunks(input_sha256);
CREATE INDEX corpus_chunks_revision ON corpus_chunks(revision);
CREATE TABLE corpus_embedding_profiles (
 id text PRIMARY KEY CHECK(id {SHA}),
 model text NOT NULL,
 dimensions integer NOT NULL CHECK(dimensions BETWEEN 1 AND 2000),
 config jsonb NOT NULL
);
CREATE TABLE corpus_embeddings (
 profile text NOT NULL REFERENCES corpus_embedding_profiles(id),
 input_sha256 text NOT NULL CHECK(input_sha256 {SHA}),
 embedding vector NOT NULL,
 PRIMARY KEY(profile,input_sha256)
);
CREATE TABLE corpus_index_runs (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 dataset text NOT NULL REFERENCES corpus_datasets(sha256),
 chunking text NOT NULL REFERENCES corpus_chunkings(id),
 profile text REFERENCES corpus_embedding_profiles(id),
 status text NOT NULL CHECK(status IN ('BUILDING','READY','FAILED')),
 active boolean NOT NULL DEFAULT false,
 started_at timestamptz NOT NULL DEFAULT now(),
 finished_at timestamptz,
 summary jsonb NOT NULL DEFAULT '{{}}',
 error text,
 CHECK(NOT active OR status = 'READY')
);
CREATE UNIQUE INDEX corpus_index_runs_one_active ON corpus_index_runs(active) WHERE active;
CREATE TABLE corpus_benchmark_runs (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 index_run bigint REFERENCES corpus_index_runs(id),
 dataset text NOT NULL REFERENCES corpus_datasets(sha256),
 label text NOT NULL,
 split text NOT NULL CHECK(split IN ('development','held_out')),
 labels_sha256 text NOT NULL,
 configuration jsonb NOT NULL,
 metrics jsonb NOT NULL,
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE FUNCTION corpus_check_vector() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF vector_dims(NEW.embedding) <> (SELECT dimensions FROM corpus_embedding_profiles
                                   WHERE id=NEW.profile) THEN
  RAISE EXCEPTION 'The vector does not have the dimensions of its profile';
 END IF;
 IF abs(vector_norm(NEW.embedding) - 1) > 0.001 THEN
  RAISE EXCEPTION 'The vector is not normalized';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER check_vector BEFORE INSERT ON corpus_embeddings
 FOR EACH ROW EXECUTE FUNCTION corpus_check_vector();
""")
    for table in IMMUTABLE:
        op.execute(
            f"CREATE TRIGGER immutable_row BEFORE UPDATE ON {table} "
            "FOR EACH ROW EXECUTE FUNCTION claimveritas_immutable_row()"
        )


def downgrade():
    for table in reversed(TABLES):
        op.execute(f"DROP TABLE {table}")
    op.execute("DROP FUNCTION corpus_check_vector()")
