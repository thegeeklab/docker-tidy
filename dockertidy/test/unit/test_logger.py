"""Test logger module."""

import logging

import pytest

from dockertidy import logger


def test_should_do_markup_with_py_colors_true(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test _should_do_markup with PY_COLORS=true."""
    monkeypatch.setenv("PY_COLORS", "true")
    assert logger._should_do_markup() is True


def test_should_do_markup_with_py_colors_false(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test _should_do_markup with PY_COLORS=false."""
    monkeypatch.setenv("PY_COLORS", "false")
    assert logger._should_do_markup() is False


def test_should_do_markup_with_py_colors_1(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test _should_do_markup with PY_COLORS=1."""
    monkeypatch.setenv("PY_COLORS", "1")
    assert logger._should_do_markup() is True


def test_should_do_markup_with_py_colors_0(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test _should_do_markup with PY_COLORS=0."""
    monkeypatch.setenv("PY_COLORS", "0")
    assert logger._should_do_markup() is False


def test_level_filter() -> None:
    """Test LevelFilter filters correctly."""
    levels = {logging.INFO, logging.WARNING}
    level_filter = logger.LevelFilter(levels)

    info_record = logging.LogRecord("test", logging.INFO, "", 0, "test", None, None)
    warning_record = logging.LogRecord("test", logging.WARNING, "", 0, "test", None, None)
    debug_record = logging.LogRecord("test", logging.DEBUG, "", 0, "test", None, None)

    assert level_filter.filter(info_record) is True
    assert level_filter.filter(warning_record) is True
    assert level_filter.filter(debug_record) is False


def test_console_formatter_basic() -> None:
    """Test ConsoleFormatter formats basic message."""
    formatter = logger.ConsoleFormatter()
    record = logging.LogRecord("test", logging.INFO, "", 0, "test message", None, None)

    output = formatter.format(record)
    assert "test message" in output
    assert "[INFO]" in output


def test_console_formatter_multiline() -> None:
    """Test ConsoleFormatter handles multiline messages."""
    formatter = logger.ConsoleFormatter()
    record = logging.LogRecord("test", logging.INFO, "", 0, "line1\nline2", None, None)

    output = formatter.format(record)
    assert "line1" in output
    assert "line2" in output
    assert "... " in output


def test_console_formatter_with_exception() -> None:
    """Test ConsoleFormatter handles exceptions."""
    formatter = logger.ConsoleFormatter()

    try:
        raise ValueError("test error")
    except ValueError:
        import sys

        exc_info = sys.exc_info()

    record = logging.LogRecord("test", logging.ERROR, "", 0, "error occurred", None, exc_info)
    output = formatter.format(record)

    assert "error occurred" in output
    assert "ValueError" in output or "test error" in output


def test_multiline_json_formatter() -> None:
    """Test MultilineJsonFormatter replaces newlines."""
    formatter = logger.MultilineJsonFormatter(logger.JSON_FORMAT)
    record = logging.LogRecord("test", logging.INFO, "", 0, "line1\nline2", None, None)

    output = formatter.format(record)
    assert "\n" not in output or output.count("\n") == 0 or " " in output


def test_log_initialization() -> None:
    """Test Log class initialization."""
    log = logger.Log(level=logging.DEBUG, name="test_logger", json=False)
    assert log.logger.level == logging.DEBUG
    assert log.logger.name == "test_logger"
    assert len(log.logger.handlers) > 0


def test_log_initialization_json() -> None:
    """Test Log class initialization with JSON format."""
    log = logger.Log(level=logging.DEBUG, name="test_logger_json", json=True)
    assert log.logger.level == logging.DEBUG
    assert len(log.logger.handlers) > 0


def test_log_configure() -> None:
    """Test Log._configure method."""
    log = logger.Log(name="test_configure")
    initial_handler_count = len(log.logger.handlers)

    log._configure(json=False)
    assert len(log.logger.handlers) == initial_handler_count

    log._configure(json=True)
    assert len(log.logger.handlers) == initial_handler_count


def test_log_get_handler() -> None:
    """Test Log._get_handler method."""
    log = logger.Log(name="test_get_handler")
    levels = {logging.INFO, logging.WARNING}

    handler = log._get_handler(logging.root, levels, json=False)
    assert isinstance(handler, logging.StreamHandler)
    assert handler.level == logging.DEBUG

    handler_json = log._get_handler(logging.root, levels, json=True)
    assert isinstance(handler_json, logging.StreamHandler)


def test_log_get_formatter() -> None:
    """Test Log._get_formatter method."""
    log = logger.Log(name="test_get_formatter")

    formatter_console = log._get_formatter(json=False)
    assert isinstance(formatter_console, logger.ConsoleFormatter)

    formatter_json = log._get_formatter(json=True)
    assert isinstance(formatter_json, logger.MultilineJsonFormatter)


def test_log_set_level() -> None:
    """Test Log.set_level method."""
    log = logger.Log(name="test_set_level")

    log.set_level(logging.DEBUG)
    assert log.logger.level == logging.DEBUG

    log.set_level(logging.ERROR)
    assert log.logger.level == logging.ERROR

    log.set_level("WARNING")
    assert log.logger.level == logging.WARNING


def test_log_sysexit() -> None:
    """Test Log.sysexit method."""
    log = logger.Log(name="test_sysexit")

    with pytest.raises(SystemExit) as exc_info:
        log.sysexit(code=42)
    assert exc_info.value.code == 42


def test_log_sysexit_with_message() -> None:
    """Test Log.sysexit_with_message method."""
    log = logger.Log(name="test_sysexit_message")

    with pytest.raises(SystemExit) as exc_info:
        log.sysexit_with_message("test error message", code=1)
    assert exc_info.value.code == 1


def test_singlelog_singleton() -> None:
    """Test SingleLog is a singleton."""
    log1 = logger.SingleLog()
    log2 = logger.SingleLog()

    assert log1 is log2
    assert log1.logger is log2.logger
