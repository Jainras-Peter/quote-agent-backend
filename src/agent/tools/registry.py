"""Tool registry — defines available operations and their required fields."""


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
        "name": "ADD_LOAD",
        "description": "Add a load/equipment to the quote",
        "required_fields": ["load_type", "quantity"],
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
