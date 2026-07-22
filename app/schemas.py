from typing import Any

from pydantic import BaseModel, Field


class ResponseEnvelope(BaseModel):
    request_id: str
    confidence: float = Field(ge=0, le=1)
    evidence: list[str]
    requires_approval: bool
    result: dict[str, Any]


class RefundEligibilityRequest(BaseModel):
    order_id: str = Field(pattern=r"^CC-\d{6}$")
    reason: str = Field(min_length=2, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    requested_amount: float = Field(gt=0)
    evidence_consistent: bool = True
    confidence: float = Field(default=0.95, ge=0, le=1)


class TicketCreateRequest(BaseModel):
    order_id: str | None = Field(default=None, pattern=r"^CC-\d{6}$")
    category: str = Field(min_length=2, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    summary: str = Field(min_length=5, max_length=2000)
    priority: str = Field(default="normal", pattern="^(low|normal|high|urgent)$")
    requires_approval: bool = True


class TicketApprovalRequest(TicketCreateRequest):
    """A ticket draft explicitly approved outside the model tool surface."""


class FeedbackCreateRequest(BaseModel):
    request_id: str = Field(pattern=r"^req_[a-f0-9]{16}$")
    rating: int = Field(ge=1, le=5)
    issue_type: str | None = None
    comment: str | None = Field(default=None, max_length=2000)
