"""Explicit opt-ins for local PostgreSQL and the already-cached CPU model."""

import pytest


def pytest_addoption(parser):
    parser.addoption("--run-db", action="store_true", help="Use disposable local test schemas")
    parser.addoption("--run-model", action="store_true", help="Use pinned local CPU model cache")


def pytest_configure(config):
    config.addinivalue_line("markers", "database: requires local PostgreSQL (no remote service)")
    config.addinivalue_line("markers", "model: requires existing pinned local model cache")


def pytest_collection_modifyitems(config, items):
    for item in items:
        for marker, option in [("database", "--run-db"), ("model", "--run-model")]:
            if marker in item.keywords and not config.getoption(option):
                item.add_marker(pytest.mark.skip(reason=f"Explicit {option} opt-in required"))
