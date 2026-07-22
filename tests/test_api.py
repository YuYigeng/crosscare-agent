from fastapi.testclient import TestClient

from app.main import app, rate_limiter, settings
from app.seed import seed_database


client = TestClient(app)
HEADERS = {"X-API-Key": "test-key", "X-Customer-Id": "cus_4c4bc3199633"}


def setup_module():
    seed_database()


def test_health_is_public():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["simulation"] is True


def test_demo_is_served():
    response = client.get("/demo/")
    assert response.status_code == 200
    assert "CrossCare Agent" in response.text


def test_private_endpoint_rejects_missing_key():
    response = client.get("/orders/CC-000001")
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "ApiKey"


def test_order_lookup_and_envelope():
    response = client.get("/orders/CC-000001", headers=HEADERS)
    assert response.status_code == 200
    payload = response.json()
    assert set(payload) == {"request_id", "confidence", "evidence", "requires_approval", "result"}
    assert payload["result"]["order_id"] == "CC-000001"


def test_order_lookup_rejects_wrong_customer_context():
    response = client.get(
        "/orders/CC-000001",
        headers={"X-API-Key": "test-key", "X-Customer-Id": "cus_wrong_customer"},
    )
    assert response.status_code == 403
    assert response.json()["detail"]["message"] == "order does not belong to customer context"


def test_shipment_lookup_requires_matching_customer():
    response = client.get("/shipments/TRK-00000001", headers=HEADERS)
    assert response.status_code == 200
    assert response.json()["result"]["status"] == "delivered"


def test_refund_eligibility_is_simulation_only():
    response = client.post(
        "/refunds/eligibility",
        headers=HEADERS,
        json={
            "order_id": "CC-000001",
            "reason": "damaged",
            "requested_amount": 98.33,
            "confidence": 0.95,
            "evidence_consistent": True,
        },
    )
    assert response.status_code == 200
    assert response.json()["result"]["simulated_action_only"] is True


def test_invalid_order_identifier_is_rejected():
    response = client.post(
        "/refunds/eligibility",
        headers=HEADERS,
        json={"order_id": "../../etc/passwd", "reason": "damaged", "requested_amount": 1},
    )
    assert response.status_code == 422


def test_ticket_creation_is_audited():
    ticket = {
        "order_id": "CC-000001",
        "category": "damaged_delivery",
        "summary": "Package arrived damaged and requires human review.",
        "priority": "high",
        "requires_approval": True,
    }
    approval = client.post("/approvals/tickets", headers=HEADERS, json=ticket)
    response = client.post(
        "/tickets",
        headers={**HEADERS, "X-Approval-Token": approval.json()["result"]["approval_token"], "Idempotency-Key": "ticket-test-0001"},
        json=ticket,
    )
    assert response.status_code == 200
    assert response.json()["result"]["ticket_id"].startswith("TKT-")

    duplicate = client.post(
        "/tickets",
        headers={**HEADERS, "X-Approval-Token": approval.json()["result"]["approval_token"], "Idempotency-Key": "ticket-test-0001"},
        json=ticket,
    )
    assert duplicate.json()["result"]["ticket_id"] == response.json()["result"]["ticket_id"]
    assert duplicate.json()["result"]["created"] is False


def test_ticket_creation_requires_external_approval():
    response = client.post(
        "/tickets",
        headers={**HEADERS, "Idempotency-Key": "ticket-test-0002"},
        json={
            "order_id": "CC-000001",
            "category": "damaged_delivery",
            "summary": "Package arrived damaged and requires human review.",
        },
    )
    assert response.status_code == 428


def test_ticket_approval_tokens_are_stably_parseable():
    ticket = {
        "order_id": "CC-000001",
        "category": "damaged_delivery",
        "summary": "Package arrived damaged and requires human review.",
        "priority": "high",
        "requires_approval": True,
    }
    for index in range(32):
        approval = client.post("/approvals/tickets", headers=HEADERS, json=ticket)
        token = approval.json()["result"]["approval_token"]
        assert token.count(".") == 1
        response = client.post(
            "/tickets",
            headers={**HEADERS, "X-Approval-Token": token, "Idempotency-Key": f"stable-token-{index:02d}"},
            json=ticket,
        )
        assert response.status_code == 200


def test_feedback_rejects_unknown_request():
    response = client.post(
        "/feedback",
        headers=HEADERS,
        json={"request_id": "req_0000000000000000", "rating": 3, "issue_type": "wrong_answer"},
    )
    assert response.status_code == 404


def test_rate_limit_returns_429():
    previous_limit = settings.rate_limit_per_minute
    settings.rate_limit_per_minute = 2
    rate_limiter.reset()
    try:
        assert client.get("/metrics", headers=HEADERS).status_code == 200
        assert client.get("/metrics", headers=HEADERS).status_code == 200
        response = client.get("/metrics", headers=HEADERS)
        assert response.status_code == 429
        assert response.headers["retry-after"] == "60"
    finally:
        settings.rate_limit_per_minute = previous_limit
        rate_limiter.reset()
