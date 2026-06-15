"""ADD_LEG tool executor."""

from src.agent.services.command_builder import build_command_envelope


def execute_add_leg(instruction: dict) -> dict:
    """Generate the command envelope to add a leg."""
    payload = {
        "leg": instruction.get("leg"),
    }
    return build_command_envelope("ADD_LEG", payload)
