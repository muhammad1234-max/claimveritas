"""Enable pgvector without creating the later corpus schema."""

from alembic import op

revision = "0001_vector_extension"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")


def downgrade() -> None:
    # Other tables may use vector. A downgrade must not delete their extension.
    pass
