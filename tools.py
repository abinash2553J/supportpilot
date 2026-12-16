import uuid
from dataclasses import dataclass, field

import rag


@dataclass
class Session:
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    messages: list = field(default_factory=list)
    escalated: bool = False
    ticket_id: str | None = None
    tool_log: list = field(default_factory=list)  # used by the eval harness


TOOLS = [
    {
        "name": "search_docs",
        "description": (
            "Search the company knowledge base / documentation. Use this before "
            "answering any product, policy, pricing or how-to question. "
            "Can be called multiple times with different queries."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Focused search query"}
            },
            "required": ["query"],
        },
    },
    {
        "name": "lookup_order",
        "description": "Get the status and details of a customer's order by order ID.",
        "input_schema": {
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"],
        },
    },
    {
        "name": "cancel_order",
        "description": (
            "Cancel an order. Only call after confirming the order is eligible per "
            "policy AND the customer has explicitly confirmed they want to cancel."
        ),
        "input_schema": {
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"],
        },
    },
    {
        "name": "escalate_to_human",
        "description": (
            "Hand the conversation to a human agent. Use when: the customer asks for "
            "a human, is angry or distressed, the issue involves refunds over policy "
            "limits, legal/security/account-compromise matters, or the docs don't "
            "cover the issue after searching."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "reason": {"type": "string"},
                "summary": {
                    "type": "string",
                    "description": "Short summary of the issue and what was already tried",
                },
                "urgency": {"type": "string", "enum": ["low", "normal", "high"]},
            },
            "required": ["reason", "summary", "urgency"],
        },
    },
]

# --- Mock backend: replace with real DB / API calls ---
FAKE_ORDERS = {
    "1001": {"status": "processing", "items": ["Wireless Mouse"], "total": 29.99},
    "1002": {"status": "shipped", "items": ["Keyboard"], "total": 79.00},
}
TICKETS: list[dict] = []  # replace with Zendesk/Linear/DB + a human-agent queue


async def execute_tool(name: str, args: dict, session: Session) -> dict:
    session.tool_log.append(name)

    if name == "search_docs":
        hits = rag.search(args["query"])
        if not hits:
            return {"results": [], "note": "No relevant documentation found."}
        return {"results": hits}

    if name == "lookup_order":
        order = FAKE_ORDERS.get(str(args["order_id"]))
        return order or {"error": "Order not found"}

    if name == "cancel_order":
        order = FAKE_ORDERS.get(str(args["order_id"]))
        if not order:
            return {"error": "Order not found"}
        if order["status"] != "processing":
            return {"error": f"Cannot cancel: order is {order['status']}"}
        order["status"] = "cancelled"
        return {"ok": True, "order_id": str(args["order_id"]), "status": "cancelled"}

    if name == "escalate_to_human":
        ticket = {
            "id": f"T-{len(TICKETS) + 1}",
            "session": session.id,
            **args,
            "transcript": session.messages[-10:],
        }
        TICKETS.append(ticket)
        session.escalated = True
        session.ticket_id = ticket["id"]
        return {"ok": True, "ticket_id": ticket["id"]}

    return {"error": f"Unknown tool {name}"}