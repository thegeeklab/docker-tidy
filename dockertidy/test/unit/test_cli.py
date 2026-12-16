"""Test CLI class."""

from typing import Any

import docker
import pytest
from pytest_mock import MockFixture

from dockertidy import cli
from dockertidy.autostop import AutoStop
from dockertidy.garbage_collector import GarbageCollector
from dockertidy.logger import SingleLog


@pytest.fixture
def mock_config(mocker: MockFixture) -> dict[str, Any]:
    """Mock configuration."""
    return {
        "command": "gc",
        "dry_run": False,
        "http_timeout": 60,
        "logging": {"level": "WARNING", "json": False},
        "gc": {
            "max_container_age": "",
            "max_image_age": "",
            "dangling_volumes": False,
            "exclude_images": [],
            "exclude_container_labels": [],
            "min_free_disk_space": "",
            "disk_path": "/var/lib/docker",
        },
        "stop": {
            "max_run_time": "",
            "prefix": [],
        },
    }


@pytest.fixture
def docker_tidy_fixture(mocker: MockFixture, mock_config: dict[str, Any]) -> cli.DockerTidy:
    """Create a DockerTidy instance with mocked dependencies."""
    mocker.patch.object(
        cli.DockerTidy, "_cli_args", return_value={"command": "gc", "dry_run": False}
    )
    mocker.patch.object(
        cli.DockerTidy, "_get_config", return_value=mocker.MagicMock(config=mock_config)
    )
    mocker.patch.object(cli.DockerTidy, "run")
    mocker.patch.object(
        GarbageCollector,
        "_get_docker_client",
        return_value=mocker.create_autospec(docker.APIClient),
    )
    mocker.patch.object(
        AutoStop, "_get_docker_client", return_value=mocker.create_autospec(docker.APIClient)
    )

    return cli.DockerTidy()


def test_cli_args_gc_command(mocker: MockFixture) -> None:
    """Test CLI argument parsing for gc command."""
    mocker.patch("sys.argv", ["docker-tidy", "gc", "--max-container-age", "1d"])

    docker_tidy = cli.DockerTidy.__new__(cli.DockerTidy)
    args = docker_tidy._cli_args()

    assert args["command"] == "gc"
    assert args["gc.max_container_age"] == "1d"


def test_cli_args_stop_command(mocker: MockFixture) -> None:
    """Test CLI argument parsing for stop command."""
    mocker.patch("sys.argv", ["docker-tidy", "stop", "--max-run-time", "1h"])

    docker_tidy = cli.DockerTidy.__new__(cli.DockerTidy)
    args = docker_tidy._cli_args()

    assert args["command"] == "stop"
    assert args["stop.max_run_time"] == "1h"


def test_cli_args_dry_run(mocker: MockFixture) -> None:
    """Test CLI argument parsing with dry-run flag."""
    mocker.patch("sys.argv", ["docker-tidy", "--dry-run", "gc"])

    docker_tidy = cli.DockerTidy.__new__(cli.DockerTidy)
    args = docker_tidy._cli_args()

    assert args["dry_run"] is True


def test_cli_args_timeout(mocker: MockFixture) -> None:
    """Test CLI argument parsing with timeout."""
    mocker.patch("sys.argv", ["docker-tidy", "--timeout", "120", "gc"])

    docker_tidy = cli.DockerTidy.__new__(cli.DockerTidy)
    args = docker_tidy._cli_args()

    assert args["http_timeout"] == 120


def test_cli_args_verbose(mocker: MockFixture) -> None:
    """Test CLI argument parsing with verbose flag."""
    mocker.patch("sys.argv", ["docker-tidy", "-v", "-v", "gc"])

    docker_tidy = cli.DockerTidy.__new__(cli.DockerTidy)
    args = docker_tidy._cli_args()

    assert args["logging.level"] == [-1, -1]


def test_cli_args_quiet(mocker: MockFixture) -> None:
    """Test CLI argument parsing with quiet flag."""
    mocker.patch("sys.argv", ["docker-tidy", "-q", "gc"])

    docker_tidy = cli.DockerTidy.__new__(cli.DockerTidy)
    args = docker_tidy._cli_args()

    assert args["logging.level"] == [1]


def test_cli_args_gc_options(mocker: MockFixture) -> None:
    """Test CLI argument parsing for gc command with all options."""
    mocker.patch(
        "sys.argv",
        [
            "docker-tidy",
            "gc",
            "--max-container-age",
            "7d",
            "--max-image-age",
            "30d",
            "--dangling-volumes",
            "--exclude-image",
            "custom-image:latest",
            "--exclude-container-label",
            "keep=true",
            "--min-free-disk-space",
            "10GB",
            "--disk-path",
            "/custom/path",
        ],
    )

    docker_tidy = cli.DockerTidy.__new__(cli.DockerTidy)
    args = docker_tidy._cli_args()

    assert args["gc.max_container_age"] == "7d"
    assert args["gc.max_image_age"] == "30d"
    assert args["gc.dangling_volumes"] is True
    assert args["gc.exclude_images"] == ["custom-image:latest"]
    assert args["gc.exclude_container_labels"] == ["keep=true"]
    assert args["gc.min_free_disk_space"] == "10GB"
    assert args["gc.disk_path"] == "/custom/path"


def test_cli_args_stop_options(mocker: MockFixture) -> None:
    """Test CLI argument parsing for stop command with all options."""
    mocker.patch(
        "sys.argv",
        [
            "docker-tidy",
            "stop",
            "--max-run-time",
            "24h",
            "--prefix",
            "test_",
            "--prefix",
            "dev_",
        ],
    )

    docker_tidy = cli.DockerTidy.__new__(cli.DockerTidy)
    args = docker_tidy._cli_args()

    assert args["stop.max_run_time"] == "24h"
    assert args["stop.prefix"] == ["test_", "dev_"]


def test_get_config(mocker: MockFixture, mock_config: dict[str, Any]) -> None:
    """Test configuration loading."""
    mocker.patch.object(cli.DockerTidy, "_cli_args", return_value={"command": "gc"})

    mock_single_config = mocker.MagicMock()
    mock_single_config.config = mock_config
    mock_single_config.config_file = "/test/config.yml"

    mocker.patch("dockertidy.cli.SingleConfig", return_value=mock_single_config)
    mocker.patch.object(SingleLog, "set_level")

    docker_tidy = cli.DockerTidy.__new__(cli.DockerTidy)
    docker_tidy.log = SingleLog()
    docker_tidy.logger = docker_tidy.log.logger
    docker_tidy.args = {"command": "gc"}

    config = docker_tidy._get_config()

    assert config.config["command"] == "gc"


def test_get_config_error(mocker: MockFixture) -> None:
    """Test configuration loading with error."""
    mocker.patch.object(cli.DockerTidy, "_cli_args", return_value={"command": "gc"})

    from dockertidy.exception import ConfigError

    mocker.patch("dockertidy.cli.SingleConfig", side_effect=ConfigError("Config error"))

    docker_tidy = cli.DockerTidy.__new__(cli.DockerTidy)
    docker_tidy.log = SingleLog()
    docker_tidy.logger = docker_tidy.log.logger
    docker_tidy.args = {"command": "gc"}

    with pytest.raises(SystemExit):
        docker_tidy._get_config()


def test_get_config_invalid_log_level(mocker: MockFixture, mock_config: dict[str, Any]) -> None:
    """Test configuration loading with invalid log level."""
    mocker.patch.object(cli.DockerTidy, "_cli_args", return_value={"command": "gc"})

    mock_single_config = mocker.MagicMock()
    mock_single_config.config = mock_config
    mock_single_config.config["logging"]["level"] = "INVALID"
    mock_single_config.config_file = "/test/config.yml"

    mocker.patch("dockertidy.cli.SingleConfig", return_value=mock_single_config)

    docker_tidy = cli.DockerTidy.__new__(cli.DockerTidy)
    docker_tidy.log = SingleLog()
    docker_tidy.logger = docker_tidy.log.logger
    docker_tidy.args = {"command": "gc"}

    with pytest.raises(SystemExit):
        docker_tidy._get_config()


def test_run_gc_command(mocker: MockFixture, mock_config: dict[str, Any]) -> None:
    """Test run method with gc command."""
    mocker.patch.object(cli.DockerTidy, "_cli_args", return_value={"command": "gc"})
    mocker.patch.object(
        GarbageCollector, "_get_docker_client", return_value=mocker.MagicMock()
    )
    mocker.patch.object(AutoStop, "_get_docker_client", return_value=mocker.MagicMock())

    mock_single_config = mocker.MagicMock()
    mock_single_config.config = mock_config
    mock_single_config.config["command"] = "gc"
    mock_single_config.config_file = "/test/config.yml"

    mocker.patch("dockertidy.cli.SingleConfig", return_value=mock_single_config)
    mocker.patch.object(SingleLog, "set_level")
    mock_gc_run = mocker.patch.object(GarbageCollector, "run")
    mock_stop_run = mocker.patch.object(AutoStop, "run")

    # DockerTidy constructor calls run() automatically
    cli.DockerTidy()

    # Verify the constructor called run() once with gc command
    mock_gc_run.assert_called_once()
    mock_stop_run.assert_not_called()


def test_run_stop_command(mocker: MockFixture, mock_config: dict[str, Any]) -> None:
    """Test run method with stop command."""
    mocker.patch.object(cli.DockerTidy, "_cli_args", return_value={"command": "stop"})
    mocker.patch.object(
        GarbageCollector, "_get_docker_client", return_value=mocker.MagicMock()
    )
    mocker.patch.object(AutoStop, "_get_docker_client", return_value=mocker.MagicMock())

    mock_single_config = mocker.MagicMock()
    mock_single_config.config = mock_config
    mock_single_config.config["command"] = "stop"
    mock_single_config.config_file = "/test/config.yml"

    mocker.patch("dockertidy.cli.SingleConfig", return_value=mock_single_config)
    mocker.patch.object(SingleLog, "set_level")
    mock_gc_run = mocker.patch.object(GarbageCollector, "run")
    mock_stop_run = mocker.patch.object(AutoStop, "run")

    # DockerTidy constructor calls run() automatically
    cli.DockerTidy()

    # Verify the constructor called run() once with stop command
    mock_gc_run.assert_not_called()
    mock_stop_run.assert_called_once()


def test_run_no_command(mocker: MockFixture, mock_config: dict[str, Any]) -> None:
    """Test run method with no command."""
    mocker.patch.object(cli.DockerTidy, "_cli_args", return_value={"command": ""})
    mocker.patch.object(
        GarbageCollector, "_get_docker_client", return_value=mocker.MagicMock()
    )
    mocker.patch.object(AutoStop, "_get_docker_client", return_value=mocker.MagicMock())

    mock_single_config = mocker.MagicMock()
    mock_single_config.config = mock_config
    mock_single_config.config["command"] = ""
    mock_single_config.config_file = "/test/config.yml"

    mocker.patch("dockertidy.cli.SingleConfig", return_value=mock_single_config)
    mocker.patch.object(SingleLog, "set_level")
    mock_gc_run = mocker.patch.object(GarbageCollector, "run")
    mock_stop_run = mocker.patch.object(AutoStop, "run")

    # DockerTidy constructor calls run() automatically
    cli.DockerTidy()

    # Verify that neither gc nor stop was called
    mock_gc_run.assert_not_called()
    mock_stop_run.assert_not_called()
