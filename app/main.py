from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path
from secrets import compare_digest

from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.config import get_settings
from app.approvals import ApprovalError, issue_ticket_approval, verify_ticket_approval
from app.database import Base, engine, get_db
from app.rate_limit import InMemoryRateLimiter
from app.schemas import FeedbackCreateRequest, RefundEligibilityRequest, ResponseEnvelope, TicketApprovalRequest, TicketCreateRequest
from app.services import (
    add_audit,
    audit_request_exists,
    create_feedback,
    create_ticket,
    decide_refund,
    get_metrics,
    get_order,
    get_shipment,
    new_request_id,
    serialize_order,
)

settings = get_settings()
rate_limiter = InMemoryRateLimiter()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="基于公开数据的跨境电商售后智能体模拟业务API；不执行真实支付或退款。",
    lifespan=lifespan,
)

prototype_directory = Path(__file__).resolve().parents[1] / "prototype"
if prototype_directory.exists():
    app.mount("/demo", StaticFiles(directory=prototype_directory, html=True), name="demo")


def require_api_access(request: Request, x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> None:
    if not x_api_key or not compare_digest(x_api_key, settings.crosscare_api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    client_host = request.client.host if request.client else "unknown"
    route = request.scope.get("route")
    route_path = getattr(route, "path", request.url.path)
    if not rate_limiter.allow(f"{client_host}:{route_path}", settings.rate_limit_per_minute):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="rate limit exceeded",
            headers={"Retry-After": "60"},
        )


def require_customer_access(*, expected_customer_id: str, provided_customer_id: str | None, request_id: str) -> None:
    if not provided_customer_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"request_id": request_id, "message": "customer context required"},
        )
    if not compare_digest(provided_customer_id, expected_customer_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"request_id": request_id, "message": "order does not belong to customer context"},
        )


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "environment": settings.app_env, "simulation": True}


@app.get("/orders/{order_id}", response_model=ResponseEnvelope, dependencies=[Depends(require_api_access)])
def order_detail(
    order_id: str,
    x_customer_id: str | None = Header(default=None, alias="X-Customer-Id"),
    database: Session = Depends(get_db),
) -> ResponseEnvelope:
    request_id = new_request_id()
    order = get_order(database, order_id)
    if order is None:
        add_audit(database, request_id=request_id, action="order_lookup", resource_id=order_id, outcome="not_found", evidence=[])
        raise HTTPException(status_code=404, detail={"request_id": request_id, "message": "order not found"})
    try:
        require_customer_access(
            expected_customer_id=order.customer.external_id,
            provided_customer_id=x_customer_id,
            request_id=request_id,
        )
    except HTTPException:
        add_audit(database, request_id=request_id, action="order_lookup", resource_id=order_id, outcome="access_denied", evidence=[])
        raise
    evidence = [f"orders.external_id={order.external_id}", f"orders.status={order.status}"]
    add_audit(database, request_id=request_id, action="order_lookup", resource_id=order_id, outcome="success", evidence=evidence)
    return ResponseEnvelope(
        request_id=request_id,
        confidence=1.0,
        evidence=evidence,
        requires_approval=False,
        result=serialize_order(order),
    )


@app.get("/shipments/{tracking_id}", response_model=ResponseEnvelope, dependencies=[Depends(require_api_access)])
def shipment_detail(
    tracking_id: str,
    x_customer_id: str | None = Header(default=None, alias="X-Customer-Id"),
    database: Session = Depends(get_db),
) -> ResponseEnvelope:
    request_id = new_request_id()
    shipment = get_shipment(database, tracking_id)
    if shipment is None:
        add_audit(database, request_id=request_id, action="shipment_lookup", resource_id=tracking_id, outcome="not_found", evidence=[])
        raise HTTPException(status_code=404, detail={"request_id": request_id, "message": "shipment not found"})
    try:
        require_customer_access(
            expected_customer_id=shipment.order.customer.external_id,
            provided_customer_id=x_customer_id,
            request_id=request_id,
        )
    except HTTPException:
        add_audit(database, request_id=request_id, action="shipment_lookup", resource_id=tracking_id, outcome="access_denied", evidence=[])
        raise
    evidence = [f"shipments.tracking_id={tracking_id}", f"shipments.status={shipment.status}"]
    add_audit(database, request_id=request_id, action="shipment_lookup", resource_id=tracking_id, outcome="success", evidence=evidence)
    return ResponseEnvelope(
        request_id=request_id,
        confidence=1.0,
        evidence=evidence,
        requires_approval=False,
        result={
            "tracking_id": shipment.tracking_id,
            "status": shipment.status,
            "carrier": shipment.carrier,
            "last_event": shipment.last_event,
            "updated_at": shipment.updated_at.isoformat(),
        },
    )


@app.post("/refunds/eligibility", response_model=ResponseEnvelope, dependencies=[Depends(require_api_access)])
def refund_eligibility(
    payload: RefundEligibilityRequest,
    x_customer_id: str | None = Header(default=None, alias="X-Customer-Id"),
    database: Session = Depends(get_db),
) -> ResponseEnvelope:
    request_id = new_request_id()
    reference_date = date.fromisoformat(settings.demo_reference_date)
    order, decision = decide_refund(database, payload, reference_date)
    if order is None or decision is None:
        add_audit(database, request_id=request_id, action="refund_eligibility", resource_id=payload.order_id, outcome="not_found", evidence=[])
        raise HTTPException(status_code=404, detail={"request_id": request_id, "message": "order not found"})
    try:
        require_customer_access(
            expected_customer_id=order.customer.external_id,
            provided_customer_id=x_customer_id,
            request_id=request_id,
        )
    except HTTPException:
        add_audit(database, request_id=request_id, action="refund_eligibility", resource_id=payload.order_id, outcome="access_denied", evidence=[])
        raise
    evidence = list(decision.evidence)
    add_audit(
        database,
        request_id=request_id,
        action="refund_eligibility",
        resource_id=payload.order_id,
        outcome=decision.decision_code,
        evidence=evidence,
    )
    return ResponseEnvelope(
        request_id=request_id,
        confidence=decision.confidence,
        evidence=evidence,
        requires_approval=decision.requires_approval,
        result={
            "eligible": decision.eligible,
            "decision_code": decision.decision_code,
            "explanation": decision.explanation,
            "simulated_action_only": True,
        },
    )


@app.post("/tickets", response_model=ResponseEnvelope, dependencies=[Depends(require_api_access)])
def ticket_create(
    payload: TicketCreateRequest,
    x_customer_id: str | None = Header(default=None, alias="X-Customer-Id"),
    x_approval_token: str | None = Header(default=None, alias="X-Approval-Token"),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key", pattern=r"^[A-Za-z0-9_-]{8,64}$"),
    database: Session = Depends(get_db),
) -> ResponseEnvelope:
    request_id = new_request_id()
    if not x_customer_id:
        raise HTTPException(status_code=401, detail={"request_id": request_id, "message": "customer context required"})
    if not x_approval_token or not idempotency_key:
        raise HTTPException(status_code=428, detail={"request_id": request_id, "message": "human approval and idempotency key required"})
    try:
        verify_ticket_approval(x_approval_token, x_customer_id, payload, secret=settings.approval_secret)
    except ApprovalError as exc:
        add_audit(database, request_id=request_id, action="ticket_create", resource_id=payload.order_id, outcome="approval_denied", evidence=[])
        raise HTTPException(status_code=403, detail={"request_id": request_id, "message": str(exc)}) from exc
    if payload.order_id:
        order = get_order(database, payload.order_id)
        if order is None:
            add_audit(database, request_id=request_id, action="ticket_create", resource_id=payload.order_id, outcome="not_found", evidence=[])
            raise HTTPException(status_code=404, detail={"request_id": request_id, "message": "order not found"})
        try:
            require_customer_access(
                expected_customer_id=order.customer.external_id,
                provided_customer_id=x_customer_id,
                request_id=request_id,
            )
        except HTTPException:
            add_audit(database, request_id=request_id, action="ticket_create", resource_id=payload.order_id, outcome="access_denied", evidence=[])
            raise
    ticket, created = create_ticket(database, payload, idempotency_key=idempotency_key)
    evidence = ["human_handoff_policy=enabled", f"priority={ticket.priority}"]
    add_audit(database, request_id=request_id, action="ticket_create", resource_id=ticket.ticket_id, outcome="created" if created else "deduplicated", evidence=evidence)
    return ResponseEnvelope(
        request_id=request_id,
        confidence=1.0,
        evidence=evidence,
        requires_approval=ticket.requires_approval,
        result={"ticket_id": ticket.ticket_id, "status": ticket.status, "created_at": ticket.created_at.isoformat(), "created": created},
    )


@app.post("/approvals/tickets", response_model=ResponseEnvelope, dependencies=[Depends(require_api_access)])
def approve_ticket(
    payload: TicketApprovalRequest,
    x_customer_id: str | None = Header(default=None, alias="X-Customer-Id"),
    database: Session = Depends(get_db),
) -> ResponseEnvelope:
    request_id = new_request_id()
    if not x_customer_id:
        raise HTTPException(status_code=401, detail={"request_id": request_id, "message": "customer context required"})
    if payload.order_id:
        order = get_order(database, payload.order_id)
        if order is None:
            raise HTTPException(status_code=404, detail={"request_id": request_id, "message": "order not found"})
        require_customer_access(expected_customer_id=order.customer.external_id, provided_customer_id=x_customer_id, request_id=request_id)
    token = issue_ticket_approval(
        x_customer_id,
        TicketCreateRequest(**payload.model_dump()),
        secret=settings.approval_secret,
        ttl_seconds=settings.approval_ttl_seconds,
    )
    add_audit(database, request_id=request_id, action="ticket_approval", resource_id=payload.order_id, outcome="approved", evidence=["human_confirmation=explicit"])
    return ResponseEnvelope(
        request_id=request_id,
        confidence=1.0,
        evidence=["human_confirmation=explicit"],
        requires_approval=False,
        result={"approval_token": token, "expires_in_seconds": settings.approval_ttl_seconds},
    )


@app.post("/feedback", response_model=ResponseEnvelope, dependencies=[Depends(require_api_access)])
def feedback_create(payload: FeedbackCreateRequest, database: Session = Depends(get_db)) -> ResponseEnvelope:
    request_id = new_request_id()
    if not audit_request_exists(database, payload.request_id):
        raise HTTPException(status_code=404, detail={"request_id": request_id, "message": "referenced request not found"})
    feedback = create_feedback(database, payload)
    evidence = [f"feedback.id={feedback.id}", f"rating={feedback.rating}"]
    add_audit(database, request_id=request_id, action="feedback_create", resource_id=str(feedback.id), outcome="created", evidence=evidence)
    return ResponseEnvelope(
        request_id=request_id,
        confidence=1.0,
        evidence=evidence,
        requires_approval=False,
        result={"feedback_id": feedback.id, "stored": True},
    )


@app.get("/metrics", response_model=ResponseEnvelope, dependencies=[Depends(require_api_access)])
def metrics(database: Session = Depends(get_db)) -> ResponseEnvelope:
    request_id = new_request_id()
    return ResponseEnvelope(
        request_id=request_id,
        confidence=1.0,
        evidence=["aggregated_from=database"],
        requires_approval=False,
        result=get_metrics(database),
    )
