import hashlib
import json
import time
from pathlib import Path
from typing import Any
from uuid import uuid4

import httpx


class CrossCareClient:
    """Calls the policy-enforcing API with customer context owned by the host."""

    def __init__(
        self,
        *,
        base_url: str,
        api_key: str,
        customer_id: str,
        timeout_seconds: float = 10,
        trace_path: Path | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.customer_id = customer_id
        self.trace_path = trace_path
        self.http = httpx.Client(
            base_url=base_url,
            headers={"X-API-Key": api_key, "X-Customer-Id": customer_id},
            timeout=timeout_seconds,
            transport=transport,
        )

    def close(self) -> None:
        self.http.close()

    def _call(self, tool: str, method: str, path: str, *, payload: dict[str, Any] | None = None, headers: dict[str, str] | None = None) -> dict[str, Any]:
        trace_id = f"trace_{uuid4().hex[:16]}"
        started = time.perf_counter()
        outcome = "error"
        business_request_id = None
        error = None
        try:
            response = self.http.request(method, path, json=payload, headers=headers)
            data = response.json()
            business_request_id = data.get("request_id") or data.get("detail", {}).get("request_id")
            response.raise_for_status()
            outcome = "success"
            return {"trace_id": trace_id, **data}
        except (httpx.HTTPError, ValueError) as exc:
            error = str(exc)
            raise
        finally:
            if self.trace_path:
                self.trace_path.parent.mkdir(parents=True, exist_ok=True)
                safe_payload = {key: value for key, value in (payload or {}).items() if key not in {"approval_token"}}
                event = {
                    "trace_id": trace_id,
                    "tool": tool,
                    "customer_context_hash": hashlib.sha256(self.customer_id.encode()).hexdigest()[:12],
                    "parameters": safe_payload,
                    "business_request_id": business_request_id,
                    "latency_ms": round((time.perf_counter() - started) * 1000, 2),
                    "outcome": outcome,
                    "error": error,
                }
                with self.trace_path.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(event, ensure_ascii=False) + "\n")

    def get_order(self, order_id: str) -> dict[str, Any]:
        return self._call("get_order", "GET", f"/orders/{order_id}")

    def get_shipment(self, tracking_id: str) -> dict[str, Any]:
        return self._call("get_shipment", "GET", f"/shipments/{tracking_id}")

    def check_refund_eligibility(self, **payload: Any) -> dict[str, Any]:
        return self._call("check_refund_eligibility", "POST", "/refunds/eligibility", payload=payload)

    def create_support_ticket(self, *, approval_token: str, idempotency_key: str, **payload: Any) -> dict[str, Any]:
        return self._call(
            "create_support_ticket",
            "POST",
            "/tickets",
            payload=payload,
            headers={"X-Approval-Token": approval_token, "Idempotency-Key": idempotency_key},
        )

    def get_service_metrics(self) -> dict[str, Any]:
        return self._call("get_service_metrics", "GET", "/metrics")
