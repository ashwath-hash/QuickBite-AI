"""Tools available to the QuickBite Phase 1 Order-Status Support Agent."""

import json
from pathlib import Path
from typing import Any, Optional

from logger import log_tool_call

PROJECT_ROOT = Path(__file__).resolve().parent
ORDERS_FILE = PROJECT_ROOT / "data" / "orders.json"


def _load_orders(orders_path: Path = ORDERS_FILE) -> list[dict[str, Any]]:
    """Load all mock orders from JSON."""
    with orders_path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError("orders.json must contain a JSON array of order objects.")
    return data


def _find_order(order_id: int) -> Optional[dict[str, Any]]:
    """Find a single order by its numeric order_id."""
    orders = _load_orders()
    for order in orders:
        if order.get("order_id") == order_id:
            return order
    return None


def get_order_status(order_id: int) -> dict:
    """Look up the current delivery status and ETA for a QuickBite order.

    Args:
        order_id: The numeric order ID provided by the customer (e.g., 1042).

    Returns:
        A dictionary containing order status, ETA, restaurant, items, and amount,
        or a not-found / error response.
    """
    tool_input = {"order_id": order_id}

    try:
        parsed_id = int(order_id)
    except (TypeError, ValueError):
        result = {
            "found": False,
            "order_id": order_id,
            "message": f"Invalid order ID '{order_id}'. Order IDs must be numeric.",
        }
        log_tool_call("get_order_status", tool_input, result)
        return result

    try:
        order = _find_order(parsed_id)
    except (OSError, ValueError, json.JSONDecodeError):
        result = {
            "found": False,
            "order_id": parsed_id,
            "error": "Unable to read order records right now.",
        }
        log_tool_call("get_order_status", tool_input, result)
        return result

    if order is None:
        result = {
            "found": False,
            "order_id": parsed_id,
            "message": f"Order {parsed_id} was not found in QuickBite records.",
        }
        log_tool_call("get_order_status", tool_input, result)
        return result

    result = {
        "found": True,
        "order_id": order["order_id"],
        "customer": order["customer"],
        "restaurant": order["restaurant"],
        "items": order["items"],
        "amount": order["amount"],
        "status": order["status"],
        "eta": order["eta"],
    }
    log_tool_call("get_order_status", tool_input, result)
    return result


def get_delivery_partner(order_id: int) -> dict:
    """Look up the delivery partner assigned to a QuickBite order.

    Args:
        order_id: The numeric order ID provided by the customer (e.g., 1042).

    Returns:
        A dictionary containing the assigned delivery partner name and order status,
        or a message if no partner is assigned or the order is not found.
    """
    tool_input = {"order_id": order_id}

    try:
        parsed_id = int(order_id)
    except (TypeError, ValueError):
        result = {
            "found": False,
            "order_id": order_id,
            "message": f"Invalid order ID '{order_id}'. Order IDs must be numeric.",
        }
        log_tool_call("get_delivery_partner", tool_input, result)
        return result

    try:
        order = _find_order(parsed_id)
    except (OSError, ValueError, json.JSONDecodeError):
        result = {
            "found": False,
            "order_id": parsed_id,
            "error": "Unable to read order records right now.",
        }
        log_tool_call("get_delivery_partner", tool_input, result)
        return result

    if order is None:
        result = {
            "found": False,
            "order_id": parsed_id,
            "message": f"Order {parsed_id} was not found in QuickBite records.",
        }
        log_tool_call("get_delivery_partner", tool_input, result)
        return result

    partner = order.get("delivery_partner")
    status = order.get("status", "Unknown")

    if not partner:
        if status.lower() == "cancelled":
            message = f"Order {parsed_id} was cancelled, so no delivery partner is assigned."
        else:
            message = (
                f"No delivery partner has been assigned yet for order {parsed_id} "
                f"(current status: {status})."
            )
        result = {
            "found": True,
            "order_id": parsed_id,
            "delivery_partner": None,
            "status": status,
            "eta": order.get("eta"),
            "message": message,
        }
    else:
        result = {
            "found": True,
            "order_id": parsed_id,
            "delivery_partner": partner,
            "status": status,
            "eta": order.get("eta"),
            "message": f"{partner} is assigned to deliver order {parsed_id}.",
        }

    log_tool_call("get_delivery_partner", tool_input, result)
    return result


# List of tools exposed to the Phase 1 LLM agent.
PHASE1_TOOLS = [get_order_status, get_delivery_partner]
