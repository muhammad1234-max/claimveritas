"""Karachi property domain. It offers the zoning lookup only."""

from app.domains.base import Domain, SourceInfo


def _zoning(engine):
    from app.domains.karachi_property.zoning.service import ZoningService

    return ZoningService(engine)


KARACHI_PROPERTY = Domain(
    identifier="karachi_property",
    display_name="Karachi property",
    jurisdiction="Karachi, Sindh, Pakistan",
    description="Printed zoning and building rules for Karachi plots in SBCA's jurisdiction.",
    source_types=("building_regulation",),
    capabilities=("zoning_lookup",),
    sources=(
        SourceInfo(
            title="Karachi Building and Town Planning Regulations, 2002",
            version="SBCA online scan, with the amendments listed on the sources page",
            url="https://www.sbca.gos.pk/pdf/KB_TPR.pdf",
        ),
    ),
    services={"zoning": _zoning},
)
