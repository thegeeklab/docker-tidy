"""Test Autostop class."""
# cspell:ignore asdb

import datetime
from typing import Any

import docker
import docker.errors
import pytest
import requests.exceptions
from pytest_mock import MockFixture

from dockertidy import autostop


@pytest.fixture
def autostop_fixture(mocker: MockFixture) -> autostop.AutoStop:
    mocker.patch.object(
        autostop.AutoStop,
        "_get_docker_client",
        return_value=mocker.create_autospec(docker.APIClient),
    )

    return autostop.AutoStop()


def test_stop_container(autostop_fixture: autostop.AutoStop, mocker: MockFixture) -> None:
    client = mocker.create_autospec(docker.APIClient)
    cid = "asdb"

    autostop_fixture._stop_container(client, cid)
    client.stop.assert_called_once_with(cid)


def test_stop_container_timeout(autostop_fixture: autostop.AutoStop, mocker: MockFixture) -> None:
    client = mocker.create_autospec(docker.APIClient)
    client.stop.side_effect = requests.exceptions.Timeout("Connection timed out")
    cid = "test_container"

    autostop_fixture._stop_container(client, cid)
    client.stop.assert_called_once_with(cid)


def test_stop_container_api_error(
    autostop_fixture: autostop.AutoStop, mocker: MockFixture
) -> None:
    client = mocker.create_autospec(docker.APIClient)
    client.stop.side_effect = docker.errors.APIError("API error")
    cid = "test_container"

    autostop_fixture._stop_container(client, cid)
    client.stop.assert_called_once_with(cid)


def test_build_container_matcher(autostop_fixture: autostop.AutoStop, mocker: MockFixture) -> None:
    prefixes = ["one_", "two_"]
    matcher = autostop_fixture._build_container_matcher(prefixes)

    assert matcher("one_container")
    assert matcher("two_container")
    assert not matcher("three_container")
    assert not matcher("one")


def test_has_been_running_since_true(
    autostop_fixture: autostop.AutoStop, container: dict[str, Any], later_time: datetime.datetime
) -> None:
    assert autostop_fixture._has_been_running_since(container, later_time)


def test_has_been_running_since_false(
    autostop_fixture: autostop.AutoStop, container: dict[str, Any], earlier_time: datetime.datetime
) -> None:
    assert not autostop_fixture._has_been_running_since(container, earlier_time)


def test_has_been_running_since_none_min_time(
    autostop_fixture: autostop.AutoStop, container: dict[str, Any]
) -> None:
    assert autostop_fixture._has_been_running_since(container, None)


def test_has_been_running_since_no_started_at(autostop_fixture: autostop.AutoStop) -> None:
    container: dict[str, Any] = {
        "State": {},
    }
    later_time = datetime.datetime(2024, 1, 1, 12, 0, 0, tzinfo=datetime.UTC)
    assert not autostop_fixture._has_been_running_since(container, later_time)


def test_run_with_max_run_time(autostop_fixture: autostop.AutoStop, mocker: MockFixture) -> None:
    autostop_fixture.config.config["stop"]["max_run_time"] = "24h"
    mock_stop_containers = mocker.patch.object(autostop_fixture, "stop_containers")

    autostop_fixture.run()

    mock_stop_containers.assert_called_once()


def test_run_without_max_run_time(
    autostop_fixture: autostop.AutoStop, mocker: MockFixture
) -> None:
    autostop_fixture.config.config["stop"]["max_run_time"] = ""
    mock_stop_containers = mocker.patch.object(autostop_fixture, "stop_containers")

    autostop_fixture.run()

    mock_stop_containers.assert_not_called()


def test_stop_containers_no_max_run_time(autostop_fixture: autostop.AutoStop) -> None:
    autostop_fixture.config.config["stop"]["max_run_time"] = ""

    autostop_fixture.stop_containers()


def test_stop_containers_with_matching_containers(
    autostop_fixture: autostop.AutoStop, mocker: MockFixture
) -> None:
    autostop_fixture.config.config["stop"]["max_run_time"] = "24h"
    autostop_fixture.config.config["stop"]["prefix"] = []
    autostop_fixture.config.config["dry_run"] = False

    container_summary = {"Id": "container1"}
    container_detail = {
        "Id": "container1",
        "Name": "/test_container",
        "State": {"StartedAt": "2024-01-01T00:00:00Z"},
    }

    mocker.patch.object(autostop_fixture.docker, "containers", return_value=[container_summary])
    mocker.patch.object(
        autostop_fixture.docker, "inspect_container", return_value=container_detail
    )
    mocker.patch.object(autostop_fixture, "_has_been_running_since", return_value=True)
    mock_stop = mocker.patch.object(autostop_fixture, "_stop_container")

    autostop_fixture.stop_containers()

    mock_stop.assert_called_once()


def test_stop_containers_dry_run(autostop_fixture: autostop.AutoStop, mocker: MockFixture) -> None:
    autostop_fixture.config.config["stop"]["max_run_time"] = "24h"
    autostop_fixture.config.config["stop"]["prefix"] = []
    autostop_fixture.config.config["dry_run"] = True

    container_summary = {"Id": "container1"}
    container_detail = {
        "Id": "container1",
        "Name": "/test_container",
        "State": {"StartedAt": "2024-01-01T00:00:00Z"},
    }

    mocker.patch.object(autostop_fixture.docker, "containers", return_value=[container_summary])
    mocker.patch.object(
        autostop_fixture.docker, "inspect_container", return_value=container_detail
    )
    mocker.patch.object(autostop_fixture, "_has_been_running_since", return_value=True)
    mock_stop = mocker.patch.object(autostop_fixture, "_stop_container")

    autostop_fixture.stop_containers()

    mock_stop.assert_not_called()


def test_stop_containers_with_prefix_match(
    autostop_fixture: autostop.AutoStop, mocker: MockFixture
) -> None:
    autostop_fixture.config.config["stop"]["max_run_time"] = "24h"
    autostop_fixture.config.config["stop"]["prefix"] = ["test_"]
    autostop_fixture.config.config["dry_run"] = False

    container_summary = {"Id": "container1"}
    container_detail = {
        "Id": "container1",
        "Name": "/test_container",
        "State": {"StartedAt": "2024-01-01T00:00:00Z"},
    }

    mocker.patch.object(autostop_fixture.docker, "containers", return_value=[container_summary])
    mocker.patch.object(
        autostop_fixture.docker, "inspect_container", return_value=container_detail
    )
    mocker.patch.object(autostop_fixture, "_has_been_running_since", return_value=True)
    mock_stop = mocker.patch.object(autostop_fixture, "_stop_container")

    autostop_fixture.stop_containers()

    mock_stop.assert_called_once()


def test_stop_containers_with_prefix_no_match(
    autostop_fixture: autostop.AutoStop, mocker: MockFixture
) -> None:
    autostop_fixture.config.config["stop"]["max_run_time"] = "24h"
    autostop_fixture.config.config["stop"]["prefix"] = ["prod_"]
    autostop_fixture.config.config["dry_run"] = False

    container_summary = {"Id": "container1"}
    container_detail = {
        "Id": "container1",
        "Name": "/test_container",
        "State": {"StartedAt": "2024-01-01T00:00:00Z"},
    }

    mocker.patch.object(autostop_fixture.docker, "containers", return_value=[container_summary])
    mocker.patch.object(
        autostop_fixture.docker, "inspect_container", return_value=container_detail
    )
    mock_stop = mocker.patch.object(autostop_fixture, "_stop_container")

    autostop_fixture.stop_containers()

    mock_stop.assert_not_called()


def test_stop_containers_not_old_enough(
    autostop_fixture: autostop.AutoStop, mocker: MockFixture
) -> None:
    autostop_fixture.config.config["stop"]["max_run_time"] = "24h"
    autostop_fixture.config.config["stop"]["prefix"] = []
    autostop_fixture.config.config["dry_run"] = False

    container_summary = {"Id": "container1"}
    container_detail = {
        "Id": "container1",
        "Name": "/test_container",
        "State": {"StartedAt": "2024-01-01T00:00:00Z"},
    }

    mocker.patch.object(autostop_fixture.docker, "containers", return_value=[container_summary])
    mocker.patch.object(
        autostop_fixture.docker, "inspect_container", return_value=container_detail
    )
    mocker.patch.object(autostop_fixture, "_has_been_running_since", return_value=False)
    mock_stop = mocker.patch.object(autostop_fixture, "_stop_container")

    autostop_fixture.stop_containers()

    mock_stop.assert_not_called()
