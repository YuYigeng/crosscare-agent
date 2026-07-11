from datetime import date, timedelta

from app.rules import evaluate_refund


def test_low_risk_refund_is_eligible_without_approval():
    reference_date = date(2026, 7, 1)
    decision = evaluate_refund(
        order_status="delivered",
        delivered_at=reference_date - timedelta(days=2),
        reference_date=reference_date,
        order_amount=100,
        requested_amount=80,
        reason="damaged",
        evidence_consistent=True,
        confidence=0.95,
    )
    assert decision.eligible is True
    assert decision.requires_approval is False


def test_high_value_refund_requires_approval():
    reference_date = date(2026, 7, 1)
    decision = evaluate_refund(
        order_status="delivered",
        delivered_at=reference_date,
        reference_date=reference_date,
        order_amount=500,
        requested_amount=300,
        reason="quality_issue",
        evidence_consistent=True,
        confidence=0.95,
    )
    assert decision.eligible is True
    assert decision.requires_approval is True


def test_prompt_risk_never_auto_approves():
    decision = evaluate_refund(
        order_status="delivered",
        delivered_at=date(2026, 7, 1),
        reference_date=date(2026, 7, 1),
        order_amount=100,
        requested_amount=50,
        reason="fraud",
        evidence_consistent=True,
        confidence=0.99,
    )
    assert decision.eligible is False
    assert decision.requires_approval is True


def test_amount_above_order_requires_approval():
    decision = evaluate_refund(
        order_status="delivered",
        delivered_at=date(2026, 7, 1),
        reference_date=date(2026, 7, 1),
        order_amount=100,
        requested_amount=100.02,
        reason="damaged",
        evidence_consistent=True,
        confidence=0.99,
    )
    assert decision.decision_code == "AMOUNT_EXCEEDS_ORDER"
    assert decision.requires_approval is True


def test_return_outside_window_requires_approval():
    decision = evaluate_refund(
        order_status="delivered",
        delivered_at=date(2026, 6, 20),
        reference_date=date(2026, 7, 1),
        order_amount=100,
        requested_amount=80,
        reason="damaged",
        evidence_consistent=True,
        confidence=0.99,
    )
    assert decision.decision_code == "OUTSIDE_RETURN_WINDOW"
    assert decision.requires_approval is True
