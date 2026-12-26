import json
import logging

from app.core.logging_config import JsonFormatter


def test_json_formatter():
    formatter = JsonFormatter()

    record = logging.LogRecord(
        name="agentguard",
        level=logging.INFO,
        pathname="test_logging.py",
        lineno=10,
        msg="application_initialized",
        args=(),
        exc_info=None,
    )

    result = formatter.format(record)
    log_data = json.loads(result)

    assert log_data["level"] == "INFO"
    assert log_data["logger"] == "agentguard"
    assert log_data["message"] == "application_initialized"
    assert "timestamp" in log_data
