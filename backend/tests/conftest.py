"""Explicit opt-in for tests that need local PostgreSQL."""

import pytest


def pytest_addoption(parser):
    parser.addoption("--run-db", action="store_true", help="Use disposable local test databases")


def pytest_configure(config):
    config.addinivalue_line("markers", "database: requires local PostgreSQL (no remote service)")


def pytest_collection_modifyitems(config, items):
    for item in items:
        if "database" in item.keywords and not config.getoption("--run-db"):
            item.add_marker(pytest.mark.skip(reason="Explicit --run-db opt-in required"))
