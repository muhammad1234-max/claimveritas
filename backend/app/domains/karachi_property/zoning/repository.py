"""Read the active zoning snapshot from PostgreSQL."""

from sqlalchemy import text

from app.domains.karachi_property.zoning.importer import SETBACKS, SOURCE_TABLES
from app.domains.karachi_property.zoning.records import Dataset, Road, Rule

DOMAIN = "karachi_property"


class ZoningDataUnavailable(RuntimeError):
    """No active dataset has been imported."""


def active_version(connection):
    return connection.execute(
        text("SELECT version,date_checked FROM zoning_datasets WHERE domain=:d AND active"),
        {"d": DOMAIN},
    ).one_or_none()


def _rows(connection, table, version, order):
    for row in connection.execute(
        text(f"SELECT * FROM {table} WHERE dataset_version=:v ORDER BY {order}"), {"v": version}
    ).mappings():
        yield {
            key: value
            for key, value in row.items()
            if key not in ("dataset_version", "content_sha256")
        }


def _rule(row):
    for name in SETBACKS:
        feet, metres, note = (row.pop(f"{name}_{part}") for part in ("ft", "m_printed", "note"))
        row[name] = None if feet is None else {"feet": feet, "metres_printed": metres, "note": note}
    return Rule.model_validate(row)


def load_active_dataset(connection) -> Dataset:
    active = active_version(connection)
    if active is None:
        raise ZoningDataUnavailable
    order = {"regulatory_pages": "document_id,pdf_page", "regulatory_notices": "event_date DESC,id"}
    # Oldest text first, so the consolidated copy leads the list.
    order["instrument_versions"] = "published_on NULLS FIRST,id"
    sources = {
        name: tuple(
            model.model_validate(row)
            for row in _rows(connection, table, active.version, order.get(table, "id"))
        )
        for name, (model, table) in SOURCE_TABLES.items()
    }
    return Dataset(
        version=active.version,
        date_checked=active.date_checked,
        rules=tuple(
            _rule(row)
            for row in _rows(
                connection,
                "zoning_rules",
                active.version,
                "regulation,min_area_sq_yd NULLS FIRST,id",
            )
        ),
        roads=tuple(
            Road.model_validate(row)
            for row in _rows(connection, "zoning_roads", active.version, "road_number")
        ),
        **sources,
    )
