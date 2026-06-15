"""Tool registry — defines available operations, schemas and executors."""

from src.agent.tools.add_charge import execute_add_charge
from src.agent.tools.delete_charge import execute_delete_charge
from src.agent.tools.add_leg import execute_add_leg
from src.agent.tools.delete_leg import execute_delete_leg


TOOL_REGISTRY = [
    {
        "name": "ADD_CHARGE",
        "description": "Add a charge to one or more ratecards",
        "required_fields": ["charge_name", "amount", "leg", "ratecards"],
    },
    {
        "name": "DELETE_CHARGE",
        "description": "Delete a charge from one or more ratecards",
        "required_fields": ["charge_name", "leg", "ratecards"],
    },
    {
        "name": "ADD_LEG",
        "description": "Add a leg to the quote",
        "required_fields": ["leg"],
    },
    {
        "name": "DELETE_LEG",
        "description": "Delete a leg from the quote",
        "required_fields": ["leg"],
    },
]


MASTER_DATA = {
    "legs": [
        {
            "name": "Ocean Freight",
            "code": "L3",
            "available_charges": ["Ocean Freight", "Test Charge 1", "Test Charge 2"],
        },
        {
            "name": "Pickup Freight",
            "code": "L2",
            "available_charges": ["Pickup Freight Charge", "Test Charge 1"],
        },
    ],
    "common_charges": ["Test Charge 1", "Test Charge 2"],
    "currencies": ["USD", "INR", "AED", "EUR"],
}


def get_tool_by_name(name: str) -> dict | None:
    """Lookup a tool definition by operation name."""
    for tool in TOOL_REGISTRY:
        if tool["name"] == name.upper():
            return tool
    return None


def get_available_tool_names() -> list[str]:
    """Return list of available operation names."""
    return [t["name"] for t in TOOL_REGISTRY]


def execute_tool(operation_name: str, instruction: dict) -> dict:
    """Execute the corresponding tool and return the command structure."""
    executors = {
        "ADD_CHARGE": execute_add_charge,
        "DELETE_CHARGE": execute_delete_charge,
        "ADD_LEG": execute_add_leg,
        "DELETE_LEG": execute_delete_leg,
    }
    op = operation_name.upper()
    func = executors.get(op)
    if not func:
        raise ValueError(f"No executor found for operation: {operation_name}")
    return func(instruction)
