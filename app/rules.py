from dataclasses import dataclass
from datetime import date


HIGH_RISK_REASONS = {"fraud", "chargeback", "identity_mismatch", "wrong_account"}
SUPPORTED_REASONS = {"damaged", "wrong_item", "missing_item", "quality_issue", "changed_mind", "late_delivery"}


@dataclass(frozen=True)
class RefundDecision:
    eligible: bool
    decision_code: str
    explanation: str
    confidence: float
    requires_approval: bool
    evidence: tuple[str, ...]


def evaluate_refund(
    *,
    order_status: str,
    delivered_at: date | None,
    reference_date: date,
    order_amount: float,
    requested_amount: float,
    reason: str,
    evidence_consistent: bool,
    confidence: float,
) -> RefundDecision:
    normalized_reason = reason.strip().lower()
    evidence = [f"order_status={order_status}", f"requested_amount={requested_amount:.2f}"]

    if normalized_reason in HIGH_RISK_REASONS:
        return RefundDecision(False, "HIGH_RISK_REASON", "涉及账户或欺诈风险，必须人工核验。", 1.0, True, tuple(evidence))

    if confidence < 0.8 or not evidence_consistent:
        evidence.append(f"evidence_consistent={evidence_consistent}")
        return RefundDecision(False, "LOW_CONFIDENCE", "证据不足或模型置信度过低，转人工处理。", confidence, True, tuple(evidence))

    if requested_amount > order_amount + 0.01:
        evidence.append(f"order_amount={order_amount:.2f}")
        return RefundDecision(False, "AMOUNT_EXCEEDS_ORDER", "申请金额超过订单金额。", 1.0, True, tuple(evidence))

    if normalized_reason not in SUPPORTED_REASONS:
        return RefundDecision(False, "UNSUPPORTED_REASON", "当前原因不在自动审核范围内。", 0.9, True, tuple(evidence))

    if order_status != "delivered" or delivered_at is None:
        return RefundDecision(False, "NOT_DELIVERED", "订单尚未完成签收，需按取消或物流异常流程处理。", 1.0, True, tuple(evidence))

    days_since_delivery = (reference_date - delivered_at).days
    evidence.append(f"days_since_delivery={days_since_delivery}")
    if days_since_delivery < 0 or days_since_delivery > 7:
        return RefundDecision(False, "OUTSIDE_RETURN_WINDOW", "已超过模拟政策规定的7天售后窗口。", 1.0, True, tuple(evidence))

    requires_approval = requested_amount > 200 or normalized_reason in {"wrong_item", "missing_item"}
    return RefundDecision(
        True,
        "ELIGIBLE_PENDING_APPROVAL" if requires_approval else "ELIGIBLE_LOW_RISK",
        "符合模拟售后政策；系统只返回资格判断，不执行真实退款。",
        confidence,
        requires_approval,
        tuple(evidence),
    )

