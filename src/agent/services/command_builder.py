"""Build Angular command envelopes for the frontend to execute."""


def build_command_envelope(operation: str, payload: dict) -> dict:
    """Wrap tool parameters into a standard command envelope structure."""
    return {
        "type": "COMMAND_ENVELOPE",
        "operation": operation,
        "payload": payload,
    }
