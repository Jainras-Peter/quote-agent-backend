"""Tool registry — defines available operations, schemas and executors."""

from src.agent.tools.add_charge import execute_add_charge
from src.agent.tools.delete_charge import execute_delete_charge
from src.agent.tools.add_leg import execute_add_leg
from src.agent.tools.delete_leg import execute_delete_leg


TOOL_REGISTRY = [
    {
        "name": "ADD_CHARGE",
        "description": "Add a charge to one or more ratecards",
        "required_fields": ["charge_name", "amount", "basis", "leg", "ratecards"],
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
            "name": "Pickup Freight",
            "code": "L1",
            "available_charges": [{"Name":"Pick-UP Cartage" ,"code":"PUP"},{ "Name":"Precarriage | Inland Haulage Origin"}],
        },
        {
            "name": "Origin Locals",
            "code": "L2",
            "available_charges": [{"Name":"FOB Charges" ,"code":"FOB"}],
        },
        {
            "name": "Origin Customs",
            "code": "L2CHA",
            "available_charges": [],
        },
        {
            "name": "Destination Locals",
            "code": "L4",
            "available_charges": [],
        },
        {
            "name": "Destination Customs",
            "code": "L4CHA",
            "available_charges": [],
        },
        {
            "name": "Delivery Freight",
            "code": "L5",
            "available_charges": [],
        },
        {
            "name": "Ocean Freight",
            "code": "L3",
            "available_charges": [{"Name":"Ocean Freight" ,"code":"OFRT"}],
        },
        {
            "name": "Custom Leg Origin",
            "code": "L2Custom",
            "available_charges": [],
        },
        {
            "name": "Custom Leg Destination",
            "code": "L4Custom",
            "available_charges": [],
        },
    ],
    "common_charges": [],
    "currencies": ["USD", "INR", "AED", "EUR"],
    "basis_types": [
        "Equipment",
        "Container",
        "B/L",
        "Shipping Bill",
        "Shipment",
        "% on Freight",
        "% on Delivery",
        "% on Pickup",
        "Carton",
        "Pallet",
        "Vehicle",
        "Shift",
        "Package",
        "Invoice",
        "Day",
        "Revalidation",
        "TEU",
        "KG",
        "Ton",
        "Flat",
        "Hour",
        "Belt",
        "% on Freight Total",
        "Declaration",
        "Document",
        "Chassis Split",
    ],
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
