from __future__ import annotations

import pytest

from automation.app.leoenglish.client import LeoEnglishClient
from automation.app.leoenglish.config import load_config


@pytest.fixture(scope="session")
def leo_config():
    return load_config()


@pytest.fixture()
def leo_client(leo_config):
    return LeoEnglishClient(leo_config)

