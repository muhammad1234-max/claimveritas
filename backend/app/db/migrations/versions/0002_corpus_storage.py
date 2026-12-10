"""Immutable source corpus, classified references and versioned CPU embeddings."""

from alembic import op
from sqlalchemy import text

revision = "0002_corpus_storage"
down_revision = "0001_vector_extension"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
CREATE TABLE documents (
    id text PRIMARY KEY,
    celex text NOT NULL,
    title text NOT NULL,
    edition_type text NOT NULL,
    publication_date date NOT NULL,
    language text NOT NULL,
    source_url text NOT NULL,
    downloaded_at timestamptz NOT NULL,
    raw_sha256 char(64) NOT NULL CHECK (raw_sha256 ~ '^[0-9a-f]{64}$'),
    parser_version text NOT NULL,
    reference_extractor_version text NOT NULL,
    manifest_sha256 char(64) NOT NULL,
    source_metadata jsonb NOT NULL,
    UNIQUE (celex, edition_type, publication_date, language)
);
CREATE TABLE sections (
    id text PRIMARY KEY,
    document_id text NOT NULL REFERENCES documents(id),
    canonical_label text NOT NULL,
    parent_id text,
    root_id text NOT NULL,
    kind text NOT NULL CHECK (kind IN ('article','annex','paragraph','point','item')),
    source_order integer NOT NULL CHECK (source_order >= 0),
    raw_text text NOT NULL CHECK (length(btrim(raw_text)) > 0),
    raw_sha256 char(64) NOT NULL,
    root_start integer NOT NULL CHECK (root_start >= 0),
    root_end integer NOT NULL CHECK (root_end > root_start),
    source_url text NOT NULL,
    source_anchor text NOT NULL,
    source_locator jsonb NOT NULL CHECK (jsonb_typeof(source_locator)='array'),
    parser_metadata jsonb NOT NULL DEFAULT '{}',
    search_vector tsvector GENERATED ALWAYS AS (to_tsvector('english'::regconfig, raw_text)) STORED,
    UNIQUE (document_id, canonical_label),
    UNIQUE (document_id, source_order),
    UNIQUE (document_id, id),
    UNIQUE (id, raw_sha256),
    CHECK (id = document_id || ':' || canonical_label),
    CHECK (length(raw_text) = root_end - root_start),
    CHECK (raw_sha256 = encode(sha256(convert_to(raw_text,'UTF8')),'hex')),
    FOREIGN KEY (document_id, parent_id) REFERENCES sections(document_id,id)
        DEFERRABLE INITIALLY DEFERRED,
    FOREIGN KEY (document_id, root_id) REFERENCES sections(document_id,id)
        DEFERRABLE INITIALLY DEFERRED
);
CREATE INDEX ix_sections_search ON sections USING gin(search_vector);
CREATE INDEX ix_sections_parent ON sections(document_id,parent_id);
CREATE INDEX ix_sections_root ON sections(document_id,root_id);
CREATE TABLE section_references (
    id char(64) PRIMARY KEY,
    document_id text NOT NULL REFERENCES documents(id),
    from_section_id text NOT NULL,
    to_section_id text NOT NULL,
    target_label text NOT NULL,
    start_offset integer NOT NULL CHECK (start_offset >= 0),
    end_offset integer NOT NULL CHECK (end_offset > start_offset),
    mention text NOT NULL,
    extraction_method text NOT NULL,
    classification text NOT NULL CHECK (classification IN ('verified','unreviewed')),
    verified boolean NOT NULL DEFAULT false,
    review_metadata jsonb NOT NULL DEFAULT '{}',
    CHECK (verified = (classification='verified')),
    CHECK (NOT verified OR (review_metadata ? 'reviewer' AND review_metadata ? 'review_method')),
    UNIQUE (from_section_id,to_section_id,start_offset,end_offset),
    FOREIGN KEY (document_id,from_section_id) REFERENCES sections(document_id,id),
    FOREIGN KEY (document_id,to_section_id) REFERENCES sections(document_id,id)
);
CREATE INDEX ix_section_references_source ON section_references(from_section_id,verified);
CREATE VIEW verified_section_references AS
    SELECT * FROM section_references WHERE verified AND classification='verified'
    WITH CASCADED CHECK OPTION;
CREATE TABLE reference_diagnostics (
    id char(64) PRIMARY KEY,
    document_id text NOT NULL REFERENCES documents(id),
    from_section_id text NOT NULL,
    target_label text,
    reason text NOT NULL CHECK (reason IN ('outside_subset','external_instrument','missing_target',
        'unresolved_subdivision','ambiguous_relative','malformed_range')),
    start_offset integer NOT NULL CHECK (start_offset >= 0),
    end_offset integer NOT NULL CHECK (end_offset > start_offset),
    mention text NOT NULL,
    extraction_method text NOT NULL,
    verified boolean NOT NULL DEFAULT false CHECK (NOT verified),
    FOREIGN KEY (document_id,from_section_id) REFERENCES sections(document_id,id)
);
CREATE TABLE embedding_profiles (
    id char(64) PRIMARY KEY,
    model_id text NOT NULL,
    model_revision text NOT NULL,
    dimensions integer NOT NULL CHECK (dimensions=384),
    fastembed_version text NOT NULL,
    profile jsonb NOT NULL
);
CREATE TABLE section_embeddings (
    section_id text PRIMARY KEY,
    profile_id char(64) NOT NULL REFERENCES embedding_profiles(id),
    source_sha256 char(64) NOT NULL,
    chunk_count integer NOT NULL CHECK (chunk_count > 0),
    embedding vector(384) NOT NULL,
    FOREIGN KEY (section_id,source_sha256) REFERENCES sections(id,raw_sha256)
);
CREATE TABLE embedding_chunks (
    section_id text NOT NULL,
    ordinal integer NOT NULL CHECK (ordinal >= 0),
    profile_id char(64) NOT NULL REFERENCES embedding_profiles(id),
    source_sha256 char(64) NOT NULL,
    start_offset integer NOT NULL CHECK (start_offset >= 0),
    end_offset integer NOT NULL CHECK (end_offset > start_offset),
    raw_sha256 char(64) NOT NULL,
    token_count integer NOT NULL CHECK (token_count BETWEEN 1 AND 480),
    embedding vector(384) NOT NULL,
    PRIMARY KEY (section_id,ordinal),
    FOREIGN KEY (section_id,source_sha256) REFERENCES sections(id,raw_sha256)
);
CREATE FUNCTION claimveritas_immutable_row() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'Pinned corpus is immutable; use a reviewed new version';
END $$;
CREATE FUNCTION claimveritas_check_section() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE root_text text; parent_row sections%ROWTYPE;
BEGIN
    SELECT raw_text INTO STRICT root_text FROM sections WHERE id=NEW.root_id AND parent_id IS NULL;
    IF NEW.raw_text IS DISTINCT FROM substring(root_text FROM NEW.root_start+1
                                              FOR NEW.root_end-NEW.root_start) THEN
        RAISE EXCEPTION 'Section text does not match its immutable root span';
    END IF;
    IF NEW.parent_id IS NULL THEN
        IF NEW.id <> NEW.root_id OR NEW.root_start <> 0 OR NEW.root_end <> length(root_text) THEN
            RAISE EXCEPTION 'Invalid root section span';
        END IF;
    ELSE
        SELECT * INTO STRICT parent_row FROM sections WHERE id=NEW.parent_id;
        IF parent_row.root_id <> NEW.root_id OR parent_row.root_start > NEW.root_start
           OR parent_row.root_end < NEW.root_end THEN
            RAISE EXCEPTION 'Invalid section hierarchy';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE CONSTRAINT TRIGGER check_source_section AFTER INSERT ON sections
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION claimveritas_check_section();
CREATE FUNCTION claimveritas_check_mention() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE source_text text;
BEGIN
    SELECT raw_text INTO STRICT source_text FROM sections WHERE id=NEW.from_section_id;
    IF NEW.end_offset > length(source_text) OR NEW.mention IS DISTINCT FROM
       substring(source_text FROM NEW.start_offset+1 FOR NEW.end_offset-NEW.start_offset) THEN
        RAISE EXCEPTION 'Reference mention does not match source offsets';
    END IF;
    IF TG_TABLE_NAME='section_references' THEN
        IF NEW.to_section_id IS DISTINCT FROM NEW.document_id || ':' || NEW.target_label THEN
            RAISE EXCEPTION 'Reference target identity mismatch';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER check_reference_mention BEFORE INSERT ON section_references
    FOR EACH ROW EXECUTE FUNCTION claimveritas_check_mention();
CREATE TRIGGER check_diagnostic_mention BEFORE INSERT ON reference_diagnostics
    FOR EACH ROW EXECUTE FUNCTION claimveritas_check_mention();
CREATE FUNCTION claimveritas_check_chunk() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE source_text text;
BEGIN
    SELECT raw_text INTO STRICT source_text FROM sections WHERE id=NEW.section_id;
    IF NEW.end_offset > length(source_text) OR NEW.raw_sha256 IS DISTINCT FROM
       encode(sha256(convert_to(substring(source_text FROM NEW.start_offset+1
               FOR NEW.end_offset-NEW.start_offset),'UTF8')),'hex') THEN
        RAISE EXCEPTION 'Embedding chunk does not match original source span';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER check_embedding_chunk BEFORE INSERT ON embedding_chunks
    FOR EACH ROW EXECUTE FUNCTION claimveritas_check_chunk();
""")
    for table in (
        "documents",
        "sections",
        "section_references",
        "reference_diagnostics",
        "embedding_profiles",
        "section_embeddings",
        "embedding_chunks",
    ):
        op.execute(
            f"CREATE TRIGGER immutable_row BEFORE UPDATE OR DELETE ON {table} "
            "FOR EACH ROW EXECUTE FUNCTION claimveritas_immutable_row()"
        )


def downgrade() -> None:
    if (
        op.get_bind()
        .execute(
            text(
                "SELECT EXISTS(SELECT 1 FROM documents) OR EXISTS(SELECT 1 FROM embedding_profiles)"
            )
        )
        .scalar()
    ):
        raise RuntimeError(
            "Refusing populated corpus downgrade. Preserve backup and use a new database."
        )
    op.execute("DROP VIEW verified_section_references")
    for table in (
        "embedding_chunks",
        "section_embeddings",
        "embedding_profiles",
        "reference_diagnostics",
        "section_references",
        "sections",
        "documents",
    ):
        op.execute(f"DROP TABLE {table}")
    for function in (
        "claimveritas_check_chunk",
        "claimveritas_check_mention",
        "claimveritas_check_section",
        "claimveritas_immutable_row",
    ):
        op.execute(f"DROP FUNCTION {function}()")
