"""Add versioned regulatory sources and zoning rules for Karachi.

Additive only. Every table is keyed by dataset version, so an import never edits an earlier
snapshot. The rows can be rebuilt from data/karachi/zoning, so downgrade drops the tables.
"""

from alembic import op

revision = "0005_karachi_zoning"
down_revision = "0004_workflow_runs"
branch_labels = None
depends_on = None

STATUS = (
    "('VERIFIED_TRANSCRIPTION','REFERENCE_ONLY','SOURCE_CONFLICT','INCOMPLETE_SOURCE',"
    "'REQUIRES_REVIEW')"
)
TABLES = (
    "zoning_datasets",
    "regulatory_authorities",
    "legal_instruments",
    "instrument_versions",
    "regulatory_documents",
    "regulatory_pages",
    "zoning_rules",
    "zoning_roads",
    "regulatory_notices",
    "zoning_quarantine",
)


def upgrade():
    op.execute(f"""
CREATE TABLE zoning_datasets (
 version text PRIMARY KEY CHECK(version <> ''),
 domain text NOT NULL,
 content_sha256 text NOT NULL CHECK(content_sha256 ~ '^[0-9a-f]{{64}}$'),
 manifest jsonb NOT NULL,
 changes jsonb NOT NULL,
 date_checked date NOT NULL,
 imported_at timestamptz NOT NULL DEFAULT now(),
 active boolean NOT NULL DEFAULT false
);
CREATE UNIQUE INDEX zoning_datasets_one_active ON zoning_datasets(domain) WHERE active;
CREATE TABLE regulatory_authorities (
 dataset_version text NOT NULL REFERENCES zoning_datasets(version),
 id text NOT NULL,
 name text NOT NULL,
 short_name text NOT NULL,
 jurisdiction text NOT NULL,
 selection_label text,
 lookup_status text NOT NULL CHECK(lookup_status IN
  ('COVERED','OUTSIDE_JURISDICTION','OUTSIDE_COVERAGE','CONTACT_ONLY')),
 notice text,
 contact text,
 website text,
 basis_rule_id text,
 PRIMARY KEY(dataset_version,id)
);
CREATE TABLE legal_instruments (
 dataset_version text NOT NULL,
 id text NOT NULL,
 domain text NOT NULL,
 authority_id text NOT NULL,
 jurisdiction text NOT NULL,
 title text NOT NULL,
 short_title text NOT NULL,
 instrument_date date,
 PRIMARY KEY(dataset_version,id),
 FOREIGN KEY(dataset_version,authority_id) REFERENCES regulatory_authorities(dataset_version,id)
);
CREATE TABLE instrument_versions (
 dataset_version text NOT NULL,
 id text NOT NULL,
 instrument_id text NOT NULL,
 label text NOT NULL,
 published_on date,
 effective_date date,
 latest_amendment_seen text,
 amendment_status text NOT NULL,
 status_note text NOT NULL,
 PRIMARY KEY(dataset_version,id),
 FOREIGN KEY(dataset_version,instrument_id) REFERENCES legal_instruments(dataset_version,id)
);
CREATE TABLE regulatory_documents (
 dataset_version text NOT NULL,
 id text NOT NULL,
 instrument_version_id text NOT NULL,
 authority_id text NOT NULL,
 title text NOT NULL,
 source_url text NOT NULL CHECK(source_url LIKE 'https://%'),
 parent_url text CHECK(parent_url LIKE 'https://%'),
 sha256 text NOT NULL CHECK(sha256 ~ '^[0-9a-f]{{64}}$'),
 byte_size bigint NOT NULL CHECK(byte_size > 0),
 page_count integer NOT NULL CHECK(page_count > 0),
 media_type text NOT NULL,
 file_last_modified date,
 date_checked date NOT NULL,
 reuse_note text NOT NULL,
 PRIMARY KEY(dataset_version,id),
 FOREIGN KEY(dataset_version,instrument_version_id)
  REFERENCES instrument_versions(dataset_version,id),
 FOREIGN KEY(dataset_version,authority_id) REFERENCES regulatory_authorities(dataset_version,id)
);
CREATE TABLE regulatory_pages (
 dataset_version text NOT NULL,
 document_id text NOT NULL,
 pdf_page integer NOT NULL CHECK(pdf_page > 0),
 printed_page text NOT NULL,
 verified_on date NOT NULL,
 verification_method text NOT NULL,
 PRIMARY KEY(dataset_version,document_id,pdf_page),
 FOREIGN KEY(dataset_version,document_id) REFERENCES regulatory_documents(dataset_version,id)
);
CREATE TABLE zoning_rules (
 dataset_version text NOT NULL,
 id text NOT NULL,
 instrument_version_id text NOT NULL,
 authority_id text NOT NULL,
 jurisdiction text NOT NULL,
 regulation text NOT NULL,
 chapter text NOT NULL,
 category text NOT NULL,
 title text NOT NULL,
 plot_classification text CHECK(plot_classification IN
  ('residential_house','commercial','flat_site','amenity','industrial')),
 residential_category text CHECK(residential_category IN ('G','H')),
 proposed_uses text[] NOT NULL,
 min_area_sq_yd numeric(14,4) CHECK(min_area_sq_yd > 0),
 max_area_sq_yd numeric(14,4) CHECK(max_area_sq_yd > 0),
 min_inclusive boolean,
 max_inclusive boolean,
 printed_area text,
 printed_area_metric text,
 original_area_unit text CHECK(original_area_unit IN ('sq_yd','acre')),
 floors_printed text,
 upper_floors integer CHECK(upper_floors >= 0),
 basement_printed boolean,
 max_storeys integer CHECK(max_storeys > 0),
 far_printed text,
 far_value numeric(6,3) CHECK(far_value > 0),
 footprint_printed text,
 height_ft numeric(8,3) CHECK(height_ft > 0),
 height_printed text,
 front_setback_ft numeric(8,3) CHECK(front_setback_ft > 0),
 front_setback_m_printed text,
 front_setback_note text,
 side_setback_ft numeric(8,3) CHECK(side_setback_ft > 0),
 side_setback_m_printed text,
 side_setback_note text,
 rear_setback_ft numeric(8,3) CHECK(rear_setback_ft > 0),
 rear_setback_m_printed text,
 rear_setback_note text,
 arcade_ft numeric(8,3) CHECK(arcade_ft > 0),
 arcade_m_printed text,
 arcade_note text,
 min_road_width_ft numeric(8,3) CHECK(min_road_width_ft > 0),
 table_row boolean NOT NULL,
 excluded_areas text[] NOT NULL,
 source_text text NOT NULL CHECK(source_text <> ''),
 plain_explanation text NOT NULL CHECK(plain_explanation <> ''),
 conditions jsonb NOT NULL CHECK(jsonb_typeof(conditions)='array'),
 exceptions jsonb NOT NULL CHECK(jsonb_typeof(exceptions)='array'),
 known_conflicts jsonb NOT NULL CHECK(jsonb_typeof(known_conflicts)='array'),
 document_id text NOT NULL,
 pdf_page integer NOT NULL,
 printed_page text NOT NULL,
 verification_status text NOT NULL CHECK(verification_status IN {STATUS}),
 deterministic boolean NOT NULL,
 applicability_status text NOT NULL,
 effective_date date,
 amendment_note text,
 date_checked date NOT NULL,
 quality_flags text[] NOT NULL,
 phase0_row integer,
 content_sha256 text NOT NULL,
 PRIMARY KEY(dataset_version,id),
 FOREIGN KEY(dataset_version,instrument_version_id)
  REFERENCES instrument_versions(dataset_version,id),
 FOREIGN KEY(dataset_version,authority_id) REFERENCES regulatory_authorities(dataset_version,id),
 FOREIGN KEY(dataset_version,document_id,pdf_page)
  REFERENCES regulatory_pages(dataset_version,document_id,pdf_page),
 CHECK((min_area_sq_yd IS NULL) = (min_inclusive IS NULL)),
 CHECK((max_area_sq_yd IS NULL) = (max_inclusive IS NULL)),
 CHECK(min_area_sq_yd <= max_area_sq_yd),
 CHECK((far_printed IS NULL) = (far_value IS NULL)),
 CHECK(verification_status <> 'SOURCE_CONFLICT' OR jsonb_array_length(known_conflicts) > 0),
 CHECK(NOT deterministic OR verification_status IN ('VERIFIED_TRANSCRIPTION','SOURCE_CONFLICT'))
);
CREATE INDEX zoning_rules_lookup
 ON zoning_rules(dataset_version,category,plot_classification,min_area_sq_yd);
CREATE TABLE zoning_roads (
 dataset_version text NOT NULL,
 id text NOT NULL,
 rule_id text NOT NULL,
 road_number integer NOT NULL CHECK(road_number > 0),
 printed_name text NOT NULL,
 printed_limits text,
 spelling_variants text[] NOT NULL,
 ambiguous_names text[] NOT NULL,
 floors_note text,
 note text,
 document_id text NOT NULL,
 pdf_page integer NOT NULL,
 printed_page text NOT NULL,
 verification_status text NOT NULL CHECK(verification_status IN {STATUS}),
 amendment_note text,
 date_checked date NOT NULL,
 quality_flags text[] NOT NULL,
 phase0_row integer,
 content_sha256 text NOT NULL,
 PRIMARY KEY(dataset_version,id),
 UNIQUE(dataset_version,rule_id,road_number),
 FOREIGN KEY(dataset_version,rule_id) REFERENCES zoning_rules(dataset_version,id),
 FOREIGN KEY(dataset_version,document_id,pdf_page)
  REFERENCES regulatory_pages(dataset_version,document_id,pdf_page)
);
CREATE TABLE regulatory_notices (
 dataset_version text NOT NULL REFERENCES zoning_datasets(version),
 id text NOT NULL,
 kind text NOT NULL CHECK(kind IN ('PRESS_REPORT','OFFICIAL_NOTICE')),
 operative boolean NOT NULL,
 event_date date,
 investigations text[] NOT NULL,
 headline text NOT NULL,
 body text NOT NULL,
 url text NOT NULL CHECK(url LIKE 'https://%'),
 publisher text NOT NULL,
 date_checked date NOT NULL,
 PRIMARY KEY(dataset_version,id),
 CHECK(kind <> 'PRESS_REPORT' OR NOT operative)
);
CREATE TABLE zoning_quarantine (
 dataset_version text NOT NULL REFERENCES zoning_datasets(version),
 record_type text NOT NULL,
 position integer NOT NULL,
 record_id text,
 reasons text[] NOT NULL,
 PRIMARY KEY(dataset_version,record_type,position)
);
""")
    for table in TABLES[1:]:
        op.execute(
            f"CREATE TRIGGER immutable_row BEFORE UPDATE OR DELETE ON {table} "
            "FOR EACH ROW EXECUTE FUNCTION claimveritas_immutable_row()"
        )


def downgrade():
    for table in reversed(TABLES):
        op.execute(f"DROP TABLE {table}")
