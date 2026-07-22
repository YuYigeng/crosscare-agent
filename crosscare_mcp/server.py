import os
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from crosscare_mcp.client import CrossCareClient


def build_client() -> CrossCareClient:
    customer_id = os.environ.get("CROSSCARE_CUSTOMER_ID")
    if not customer_id:
        raise RuntimeError("CROSSCARE_CUSTOMER_ID must be injected by the trusted MCP host")
    return CrossCareClient(
        base_url=os.environ.get("CROSSCARE_API_URL", "http://127.0.0.1:8000"),
        api_key=os.environ.get("CROSSCARE_API_KEY", "demo-crosscare-key"),
        customer_id=customer_id,
        timeout_seconds=float(os.environ.get("CROSSCARE_MCP_TIMEOUT_SECONDS", "10")),
        trace_path=Path(os.environ.get("CROSSCARE_TRACE_PATH", "outputs/agent_traces.jsonl")),
    )


mcp = FastMCP("crosscare")


@mcp.tool()
def get_order(order_id: str) -> dict[str, Any]:
    """Get one order for the customer identity injected by the trusted host."""
    with_client = build_client()
    try:
        return with_client.get_order(order_id)
    finally:
        with_client.close()


@mcp.tool()
def get_shipment(tracking_id: str) -> dict[str, Any]:
    """Get shipment status for the injected customer's order."""
    with_client = build_client()
    try:
        return with_client.get_shipment(tracking_id)
    finally:
        with_client.close()


@mcp.tool()
def check_refund_eligibility(order_id: str, reason: str, requested_amount: float, confidence: float = 0.95, evidence_consistent: bool = True) -> dict[str, Any]:
    """Evaluate refund eligibility only; this never executes a refund."""
    with_client = build_client()
    try:
        return with_client.check_refund_eligibility(
            order_id=order_id,
            reason=reason,
            requested_amount=requested_amount,
            confidence=confidence,
            evidence_consistent=evidence_consistent,
        )
    finally:
        with_client.close()


@mcp.tool()
def create_support_ticket(order_id: str, category: str, summary: str, approval_token: str, idempotency_key: str, priority: str = "normal") -> dict[str, Any]:
    """Create a ticket only with a short-lived approval token issued outside MCP."""
    with_client = build_client()
    try:
        return with_client.create_support_ticket(
            order_id=order_id,
            category=category,
            summary=summary,
            priority=priority,
            requires_approval=True,
            approval_token=approval_token,
            idempotency_key=idempotency_key,
        )
    finally:
        with_client.close()


@mcp.tool()
def get_service_metrics() -> dict[str, Any]:
    """Return aggregate simulation metrics without customer records."""
    with_client = build_client()
    try:
        return with_client.get_service_metrics()
    finally:
        with_client.close()


if __name__ == "__main__":
    mcp.run(transport="stdio")
