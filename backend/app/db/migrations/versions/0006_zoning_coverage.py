"""Hold special areas, superseded text and the document search record.

Additive. Existing snapshots stay valid: every new column is empty for them.

Downgrade removes the snapshots that use the new format. The older code cannot tell an Old City
row or a replaced row from a general one, so it would show wrong figures. The files under
data/karachi/zoning can recreate them.
"""

from alembic import op

revision = "0006_zoning_coverage"
down_revision = "0005_karachi_zoning"
branch_labels = None
depends_on = None

# Children first, because of the foreign keys.
SNAPSHOT_TABLES = (
    "zoning_roads", "zoning_rules", "zoning_quarantine", "regulatory_notices",
    "regulatory_acquisitions", "regulatory_pages", "regulatory_documents", "instrument_versions",
    "legal_instruments", "regulatory_authorities",
)  # fmt: skip
CLASSES = "'residential_house','commercial','flat_site','amenity','industrial'"


def classes(values):
    op.execute(f"""
ALTER TABLE zoning_rules DROP CONSTRAINT zoning_rules_plot_classification_check;
ALTER TABLE zoning_rules ADD CONSTRAINT zoning_rules_plot_classification_check
 CHECK(plot_classification IN ({values}));
""")


def upgrade():
    classes(f"{CLASSES},'residential_cum_commercial'")
    op.execute("""
ALTER TABLE zoning_rules
 ADD COLUMN special_area text CHECK(special_area IN
  ('old_city','clifton_high_density','other_high_density','katchi_abadi')),
 ADD COLUMN old_city_zone text CHECK(old_city_zone IN ('A','B','C','D','E')),
 ADD COLUMN superseded_by text,
 ADD COLUMN superseded_on date,
 ADD CONSTRAINT zoning_rules_superseded_version FOREIGN KEY(dataset_version,superseded_by)
  REFERENCES instrument_versions(dataset_version,id),
 ADD CONSTRAINT zoning_rules_superseded_pair
  CHECK((superseded_by IS NULL) = (superseded_on IS NULL)),
 ADD CONSTRAINT zoning_rules_zone_area
  CHECK(old_city_zone IS NULL OR special_area IS NOT DISTINCT FROM 'old_city');
CREATE TABLE regulatory_acquisitions (
 dataset_version text NOT NULL REFERENCES zoning_datasets(version),
 id text NOT NULL,
 title text NOT NULL,
 authority text NOT NULL,
 reference text,
 legal_status text NOT NULL CHECK(legal_status IN ('PUBLISHED_AMENDMENT','CONSOLIDATED_COPY',
  'DRAFT','HISTORICAL','PUBLIC_MAP','PRESS_ONLY','UNKNOWN')),
 outcome text NOT NULL CHECK(outcome IN ('OBTAINED','PARTIAL','UNAVAILABLE')),
 document_id text,
 source_url text CHECK(source_url LIKE 'https://%'),
 publication_date date,
 date_accessed date NOT NULL,
 sha256 text CHECK(sha256 ~ '^[0-9a-f]{64}$'),
 geographic_scope text NOT NULL,
 uncertainty text NOT NULL,
 PRIMARY KEY(dataset_version,id),
 FOREIGN KEY(dataset_version,document_id) REFERENCES regulatory_documents(dataset_version,id),
 CHECK((outcome = 'UNAVAILABLE') = (sha256 IS NULL))
);
CREATE TRIGGER immutable_row BEFORE UPDATE OR DELETE ON regulatory_acquisitions
 FOR EACH ROW EXECUTE FUNCTION claimveritas_immutable_row();
""")


def downgrade():
    op.execute(
        "CREATE TEMP TABLE newer_snapshots ON COMMIT DROP AS "
        "SELECT DISTINCT dataset_version FROM regulatory_acquisitions"
    )
    for table in SNAPSHOT_TABLES:
        op.execute(f"ALTER TABLE {table} DISABLE TRIGGER USER")
        op.execute(
            f"DELETE FROM {table} WHERE dataset_version IN (SELECT dataset_version FROM "
            "newer_snapshots)"
        )
    # Deferred checks must finish before the tables can be altered again.
    op.execute("SET CONSTRAINTS ALL IMMEDIATE")
    for table in SNAPSHOT_TABLES:
        op.execute(f"ALTER TABLE {table} ENABLE TRIGGER USER")
    op.execute("ALTER TABLE zoning_datasets DISABLE TRIGGER USER")
    op.execute(
        "DELETE FROM zoning_datasets WHERE version IN (SELECT dataset_version FROM newer_snapshots)"
    )
    op.execute("ALTER TABLE zoning_datasets ENABLE TRIGGER USER")
    op.execute("DROP TABLE regulatory_acquisitions")
    op.execute("""
ALTER TABLE zoning_rules
 DROP CONSTRAINT zoning_rules_zone_area,
 DROP CONSTRAINT zoning_rules_superseded_pair,
 DROP CONSTRAINT zoning_rules_superseded_version,
 DROP COLUMN superseded_on, DROP COLUMN superseded_by,
 DROP COLUMN old_city_zone, DROP COLUMN special_area;
""")
    classes(CLASSES)
