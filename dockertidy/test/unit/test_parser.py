"""Test parser functions."""

from argparse import ArgumentTypeError

import environs
import pytest

from dockertidy import parser


def test_timedelta_validator_valid_values() -> None:
    """Test timedelta_validator with valid time values."""
    valid_times = ["1h", "30m", "2d", "1w", "1h30m", "90s", None]

    for time_value in valid_times:
        result = parser.timedelta_validator(time_value)
        assert result == time_value


def test_timedelta_validator_invalid_values() -> None:
    """Test timedelta_validator with invalid time values."""
    invalid_times = ["invalid", "abc", "xyz123", "not_a_time"]

    for time_value in invalid_times:
        with pytest.raises(ArgumentTypeError, match="is not a valid timedelta string"):
            parser.timedelta_validator(time_value)


def test_timedelta_validator_none() -> None:
    """Test timedelta_validator with None value."""
    result = parser.timedelta_validator(None)
    assert result is None


def test_timedelta_parser_valid() -> None:
    """Test timedelta_parser with valid time value."""
    result = parser.timedelta_parser("1h")
    assert result == "1h"


def test_timedelta_parser_invalid() -> None:
    """Test timedelta_parser with invalid time value."""
    with pytest.raises(environs.EnvError):
        parser.timedelta_parser("invalid_time")


def test_timedelta_validator_edge_cases() -> None:
    """Test timedelta_validator with edge cases."""
    # Empty string should be invalid
    with pytest.raises(ArgumentTypeError):
        parser.timedelta_validator("")

    # Random invalid strings should be invalid
    with pytest.raises(ArgumentTypeError):
        parser.timedelta_validator("not_a_time")

    with pytest.raises(ArgumentTypeError):
        parser.timedelta_validator("abc")

    # Complex valid time should work
    result = parser.timedelta_validator("1d12h30m")
    assert result == "1d12h30m"


def test_timedelta_parser_with_various_units() -> None:
    """Test timedelta_parser with various time units."""
    valid_units = [
        "1s",  # seconds
        "30m",  # minutes
        "2h",  # hours
        "7d",  # days
        "1w",  # weeks
        "1h30m",  # combined
        "2d12h",  # combined
    ]

    for time_value in valid_units:
        result = parser.timedelta_parser(time_value)
        assert result == time_value


def test_env_instance_exists() -> None:
    """Test that env instance is properly created."""
    assert parser.env is not None
    assert isinstance(parser.env, environs.Env)
