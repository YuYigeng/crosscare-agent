import json
from datetime import date
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import AuditLog, Feedback, Order, OrderItem, Shipment, Ticket
from app.rules import RefundDecision, evaluate_refund
from app.schemas import FeedbackCreateRequest, RefundEligibilityRequest, TicketCreateRequest


def new_request_id() -> str:
    return f"req_{uuid4().hex[:16]}"


def add_audit(
    database: Session,
    *,
    request_id: str,
    action: str,
    resource_id: str | None,
    outcome: str,
    evidence: list[str],
) -> None:
    database.add(
        AuditLog(
            request_id=request_id,
            action=action,
            resource_id=resource_id,
            outcome=outcome,
            evidence=json.dumps(evidence, ensure_ascii=False),
        )
    )
    database.commit()


def get_order(database: Session, order_id: str) -> Order | None:
    statement = (
        select(Order)
        .where(Order.external_id == order_id)
        .options(
            selectinload(Order.customer),
            selectinload(Order.items).selectinload(OrderItem.product),
            selectinload(Order.shipment),
        )
    )
    return database.scalar(statement)


def serialize_order(order: Order) -> dict:
    return {
        "order_id": order.external_id,
        "customer_id": order.customer.external_id,
        "status": order.status,
        "purchase_date": order.purchase_date.isoformat(),
        "delivered_at": order.delivered_at.isoformat() if order.delivered_at else None,
        "estimated_delivery": order.estimated_delivery.isoformat() if order.estimated_delivery else None,
        "total_amount": round(order.total_amount, 2),
        "currency": order.currency,
        "tracking_id": order.shipment.tracking_id if order.shipment else None,
        "items": [
            {
                "product_id": item.product.external_id,
                "title": item.product.title,
                "category": item.product.category,
                "quantity": item.quantity,
                "unit_price": round(item.unit_price, 2),
            }
            for item in order.items
        ],
    }


def get_shipment(database: Session, tracking_id: str) -> Shipment | None:
    return database.scalar(
        select(Shipment)
        .where(Shipment.tracking_id == tracking_id)
        .options(selectinload(Shipment.order).selectinload(Order.customer))
    )


def decide_refund(database: Session, payload: RefundEligibilityRequest, reference_date: date) -> tuple[Order | None, RefundDecision | None]:
    order = get_order(database, payload.order_id)
    if order is None:
        return None, None
    decision = evaluate_refund(
        order_status=order.status,
        delivered_at=order.delivered_at,
        reference_date=reference_date,
        order_amount=order.total_amount,
        requested_amount=payload.requested_amount,
        reason=payload.reason,
        evidence_consistent=payload.evidence_consistent,
        confidence=payload.confidence,
    )
    return order, decision


def create_ticket(database: Session, payload: TicketCreateRequest, *, idempotency_key: str) -> tuple[Ticket, bool]:
    existing = database.scalar(select(Ticket).where(Ticket.idempotency_key == idempotency_key))
    if existing is not None:
        return existing, False
    ticket = Ticket(
        ticket_id=f"TKT-{uuid4().hex[:10].upper()}",
        order_external_id=payload.order_id,
        category=payload.category,
        summary=payload.summary,
        priority=payload.priority,
        requires_approval=payload.requires_approval,
        idempotency_key=idempotency_key,
    )
    database.add(ticket)
    database.commit()
    database.refresh(ticket)
    return ticket, True


def create_feedback(database: Session, payload: FeedbackCreateRequest) -> Feedback:
    feedback = Feedback(**payload.model_dump())
    database.add(feedback)
    database.commit()
    database.refresh(feedback)
    return feedback


def audit_request_exists(database: Session, request_id: str) -> bool:
    return database.scalar(select(AuditLog.id).where(AuditLog.request_id == request_id).limit(1)) is not None


def get_metrics(database: Session) -> dict:
    return {
        "orders": database.scalar(select(func.count()).select_from(Order)) or 0,
        "shipments": database.scalar(select(func.count()).select_from(Shipment)) or 0,
        "open_tickets": database.scalar(select(func.count()).select_from(Ticket).where(Ticket.status == "open")) or 0,
        "feedback_count": database.scalar(select(func.count()).select_from(Feedback)) or 0,
        "audit_events": database.scalar(select(func.count()).select_from(AuditLog)) or 0,
    }
