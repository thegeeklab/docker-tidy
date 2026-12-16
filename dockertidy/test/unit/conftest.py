"""Pytest conftest fixtures."""

import os
import sys

import pytest

from dockertidy.utils import Singleton


@pytest.fixture(autouse=True)
def reset_singletons() -> None:
    """Reset singleton instances before each test."""
    Singleton._instances = {}


@pytest.fixture(autouse=True)
def reset_os_environment() -> None:
    """Clear environment variables before each test."""
    os.environ.clear()


@pytest.fixture(autouse=True)
def reset_sys_argv() -> None:
    """Reset sys.argv before each test."""
    sys.argv = ["docker-tidy"]
