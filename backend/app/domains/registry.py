"""Explicit registry of the property domains. No discovery and no plugins."""

from app.domains.base import Domain
from app.domains.karachi_property.domain import KARACHI_PROPERTY

_DOMAINS = {domain.identifier: domain for domain in (KARACHI_PROPERTY,)}


def list_domains() -> tuple[Domain, ...]:
    return tuple(_DOMAINS.values())


def get_domain(identifier: str) -> Domain:
    return _DOMAINS[identifier]
