import base64
import hashlib
import hmac
import json
import time

from app.schemas import TicketCreateRequest


class ApprovalError(ValueError):
    pass


def _canonical_payload(customer_id: str, ticket: TicketCreateRequest, expires_at: int) -> bytes:
    data = {
        "customer_id": customer_id,
        "expires_at": expires_at,
        "ticket": ticket.model_dump(mode="json"),
    }
    return json.dumps(data, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode()


def issue_ticket_approval(customer_id: str, ticket: TicketCreateRequest, *, secret: str, ttl_seconds: int) -> str:
    payload = _canonical_payload(customer_id, ticket, int(time.time()) + ttl_seconds)
    signature = hmac.new(secret.encode(), payload, hashlib.sha256).digest()
    encoded_payload = base64.urlsafe_b64encode(payload).decode().rstrip("=")
    encoded_signature = base64.urlsafe_b64encode(signature).decode().rstrip("=")
    return f"{encoded_payload}.{encoded_signature}"


def verify_ticket_approval(
    token: str,
    customer_id: str,
    ticket: TicketCreateRequest,
    *,
    secret: str,
) -> None:
    try:
        encoded_payload, encoded_signature = token.split(".", 1)
        payload = base64.urlsafe_b64decode(encoded_payload + "=" * (-len(encoded_payload) % 4))
        signature = base64.urlsafe_b64decode(encoded_signature + "=" * (-len(encoded_signature) % 4))
        data = json.loads(payload)
    except (ValueError, TypeError, json.JSONDecodeError) as exc:
        raise ApprovalError("invalid approval token") from exc

    expected = hmac.new(secret.encode(), payload, hashlib.sha256).digest()
    if not hmac.compare_digest(signature, expected):
        raise ApprovalError("invalid approval signature")
    if int(data.get("expires_at", 0)) < int(time.time()):
        raise ApprovalError("approval token expired")

    expected_payload = _canonical_payload(customer_id, ticket, int(data["expires_at"]))
    if not hmac.compare_digest(payload, expected_payload):
        raise ApprovalError("approval does not match ticket draft or customer")
