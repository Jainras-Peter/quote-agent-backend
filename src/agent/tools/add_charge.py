"""ADD_CHARGE tool executor."""

from src.agent.services.command_builder import build_command_envelope


def execute_add_charge(instruction: dict) -> dict:
    """Generate the command envelope to add a charge."""
    payload = {
        "charge_name": instruction.get("charge_name"),
        "amount": instruction.get("amount"),
        "basis": instruction.get("basis"),
        "leg": instruction.get("leg"),
        "ratecards": instruction.get("ratecards") or "All",
    }
    return build_command_envelope("ADD_CHARGE", payload)
