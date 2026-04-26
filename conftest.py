import pytest
from pathlib import Path


def pytest_configure(config):
    config.addinivalue_line("markers", "integration: hits live endpoints/data")
    config.addinivalue_line("markers", "e2e: full pipeline smoke")


@pytest.fixture
def repo_root() -> Path:
    return Path(__file__).parent
