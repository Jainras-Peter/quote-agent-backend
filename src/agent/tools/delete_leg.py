"""DELETE_LEG tool executor."""

from src.agent.services.command_builder import build_command_envelope


def execute_delete_leg(instruction: dict) -> dict:
    """Generate the command envelope to delete a leg."""
    payload = {
        "leg": instruction.get("leg"),
    }
    return build_command_envelope("DELETE_LEG", payload)
