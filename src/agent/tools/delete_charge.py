"""DELETE_CHARGE tool executor."""

from src.agent.services.command_builder import build_command_envelope


def execute_delete_charge(instruction: dict) -> dict:
    """Generate the command envelope to delete a charge."""
    payload = {
        "charge_name": instruction.get("charge_name"),
        "leg": instruction.get("leg"),
        "ratecards": instruction.get("ratecards") or "All",
    }
    return build_command_envelope("DELETE_CHARGE", payload)
