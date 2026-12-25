"""The small contract shared by every regulatory domain.

A domain describes itself and names the services it offers. Service builders are lazy so
that listing domains never touches the database.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class SourceInfo:
    title: str
    version: str
    url: str


@dataclass(frozen=True)
class Domain:
    identifier: str
    display_name: str
    jurisdiction: str
    description: str
    source_types: tuple[str, ...]
    capabilities: tuple[str, ...]
    sources: tuple[SourceInfo, ...]
    services: Mapping[str, Callable[[Any], Any]] = field(default_factory=dict, repr=False)

    def service(self, name: str, engine: Any) -> Any:
        """Build one of this domain's services on an existing database engine."""
        return self.services[name](engine)
