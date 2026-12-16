"""Global pytest fixtures."""

import datetime
from typing import Any

import pytest
from dateutil import tz


@pytest.fixture
def container() -> dict[str, Any]:
    return {
        "Id": "container_abc123def456789012345678",
        "Created": "2013-12-20T17:00:00Z",
        "Name": "/container_name",
        "State": {
            "Running": False,
            "FinishedAt": "2014-01-01T17:30:00Z",
            "StartedAt": "2014-01-01T17:01:00Z",
        },
    }


@pytest.fixture
def containers() -> list[dict[str, Any]]:
    return [
        {
            "Id": "container_abc123",
            "Name": "one",
            "Created": "2014-01-01T01:01:01Z",
            "State": {
                "Running": False,
                "FinishedAt": "2014-01-01T01:01:01Z",
            },
        },
        {
            "Id": "container_def456",
            "Name": "two",
            "Created": "2014-01-01T01:01:01Z",
            "State": {
                "Running": True,
                "FinishedAt": "2014-01-01T01:01:01Z",
            },
        },
    ]


@pytest.fixture
def image() -> dict[str, str]:
    return {
        "Id": "sha256:img1abc123def456789012345678",
        "Created": "2014-01-20T05:00:00Z",
    }


@pytest.fixture
def images() -> list[dict[str, list[str] | str]]:
    return [
        {"RepoTags": ["<none>:<none>"], "Id": "sha256:img1abc123def456789012345678"},
        {"RepoTags": ["<none>:<none>"], "Id": "sha256:img2def456789012345678901234"},
        {"RepoTags": ["user/one:latest", "user/one:abc123"]},
        {"RepoTags": ["other-1:tag1"]},
        {"RepoTags": ["other-2:tag2"]},
        {"RepoTags": ["new_image:latest", "new_image:123"]},
    ]


@pytest.fixture
def now() -> datetime.datetime:
    return datetime.datetime(2014, 1, 20, 10, 10, tzinfo=tz.tzutc())


@pytest.fixture
def earlier_time() -> datetime.datetime:
    return datetime.datetime(2014, 1, 1, 0, 0, tzinfo=tz.tzutc())


@pytest.fixture
def later_time() -> datetime.datetime:
    return datetime.datetime(2014, 1, 20, 0, 10, tzinfo=tz.tzutc())


@pytest.fixture
def images_by_age() -> list[dict[str, Any]]:
    return [
        {
            "Id": "img_newest",
            "RepoTags": ["app:newest"],
            "Created": "2024-06-01T00:00:00Z",
        },
        {
            "Id": "img_mid",
            "RepoTags": ["app:mid"],
            "Created": "2023-06-01T00:00:00Z",
        },
        {
            "Id": "img_oldest",
            "RepoTags": ["app:oldest"],
            "Created": "2022-06-01T00:00:00Z",
        },
        {
            "Id": "img_none",
            "RepoTags": ["<none>:<none>"],
            "Created": "2022-01-01T00:00:00Z",
        },
    ]
