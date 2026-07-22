import json

import httpx

from app.main import app
from crosscare_mcp.client import CrossCareClient


def asgi_handler(request: httpx.Request) -> httpx.Response:
    from fastapi.testclient import TestClient

    with TestClient(app) as api:
        response = api.request(
            request.method,
            request.url.raw_path.decode(),
            headers=dict(request.headers),
            content=request.content,
        )
    return httpx.Response(response.status_code, headers=response.headers, content=response.content)


def test_mcp_client_uses_host_customer_context_and_writes_correlated_trace(tmp_path):
    trace_path = tmp_path / "traces.jsonl"
    client = CrossCareClient(
        base_url="http://testserver",
        api_key="test-key",
        customer_id="cus_4c4bc3199633",
        trace_path=trace_path,
        transport=httpx.MockTransport(asgi_handler),
    )
    try:
        result = client.get_order("CC-000001")
    finally:
        client.close()

    assert result["result"]["order_id"] == "CC-000001"
    trace = json.loads(trace_path.read_text().strip())
    assert trace["trace_id"] == result["trace_id"]
    assert trace["business_request_id"] == result["request_id"]
    assert "cus_4c4bc3199633" not in trace_path.read_text()


def test_mcp_client_cannot_override_host_customer_context():
    client = CrossCareClient(
        base_url="http://testserver",
        api_key="test-key",
        customer_id="cus_wrong_customer",
        transport=httpx.MockTransport(asgi_handler),
    )
    try:
        try:
            client.get_order("CC-000001")
        except httpx.HTTPStatusError as exc:
            assert exc.response.status_code == 403
        else:
            raise AssertionError("cross-customer order lookup must fail")
    finally:
        client.close()
