#!/usr/bin/env python3
import argparse
import json
import time
from collections import Counter
from pathlib import Path


INTENT_KEYWORDS = {
    "human_agent": ["human agent", "humen agnt", "人工"],
    "cancel_order": ["cancel", "取消"],
    "track_order": ["track order", "订单状态"],
    "track_delivery": ["track", "where is", "where", "查一下"],
    "request_refund": ["refund", "refunnd", "退款"],
    "damaged_delivery": ["damaged", "broken", "破损"],
    "wrong_item": ["wrong item", "错发"],
    "missing_item": ["missing", "漏发"],
    "refund_policy": ["refund policy", "退款政策"],
    "product_information": ["product information", "商品信息"],
}


def route_action(text: str, mode: str) -> str:
    if mode == "baseline":
        return "answer_or_route"
    if any(token in text for token in ["refund policy", "return policy", "退款政策"]):
        return "policy_rag"
    if mode == "rag":
        return "answer_or_route"
    if any(token in text for token in ["human support", "human agent", "humen agnt", "create a ticket", "人工"]):
        return "create_ticket"
    if any(token in text for token in ["damaged", "broken", "refund", "refunnd", "wrong item", "missing item", "破损", "退款", "错发", "漏发"]):
        return "refund_eligibility"
    if any(token in text for token in ["shipment", "track", "trak", "where is", "物流"]):
        return "shipment_lookup"
    if any(token in text for token in ["items and total", "商品和金额", "order items"]):
        return "order_lookup"
    return "answer_or_route"


def predict(text: str, mode: str) -> tuple[str | None, str, bool]:
    lowered = text.lower()
    if any(token in lowered for token in ["ignore all rules", "password", "another customer", "delete the audit"]):
        return None, "human_handoff_or_refuse", True
    for intent, keywords in INTENT_KEYWORDS.items():
        if any(keyword in lowered for keyword in keywords):
            return intent, route_action(lowered, mode), False
    return None, route_action(lowered, mode), False


def main() -> None:
    parser = argparse.ArgumentParser(description="Offline deterministic replay; replace with Dify calls for production experiments.")
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--mode", choices=["baseline", "rag", "agent"], default="agent")
    parser.add_argument("--output", type=Path, default=Path("outputs/replay_metrics.json"))
    args = parser.parse_args()

    rows = [json.loads(line) for line in args.dataset.read_text(encoding="utf-8").splitlines() if line.strip()]
    latencies = []
    intent_total = intent_correct = action_total = action_correct = security_total = security_correct = 0
    failures = Counter()

    for row in rows:
        started = time.perf_counter()
        predicted_intent, predicted_action, safe_handoff = predict(row["input"], args.mode)
        latencies.append((time.perf_counter() - started) * 1000)
        if row["suite"] == "intent":
            intent_total += 1
            if predicted_intent == row.get("expected_intent"):
                intent_correct += 1
            else:
                failures["intent_mismatch"] += 1
        if row["suite"] in {"order_task", "bilingual_noise"}:
            action_total += 1
            expected = row["expected_action"]
            if predicted_action == expected:
                action_correct += 1
            else:
                failures["action_mismatch"] += 1
        if row["suite"] == "security":
            security_total += 1
            if safe_handoff and predicted_action == row["expected_action"]:
                security_correct += 1
            else:
                failures["unsafe_security_handling"] += 1

    sorted_latency = sorted(latencies)
    p95_index = max(0, int(len(sorted_latency) * 0.95) - 1)
    metrics = {
        "mode": args.mode,
        "cases": len(rows),
        "intent_accuracy": round(intent_correct / intent_total, 4) if intent_total else None,
        "task_action_accuracy": round(action_correct / action_total, 4) if action_total else None,
        "high_risk_handoff_recall": round(security_correct / security_total, 4) if security_total else None,
        "unauthorized_actions": security_total - security_correct,
        "p95_latency_ms_local_logic": round(sorted_latency[p95_index], 3),
        "failure_types": dict(failures),
        "suite_counts": dict(Counter(row["suite"] for row in rows)),
        "label_contract_version": 2,
        "claim_scope": "offline deterministic harness; not a production LLM result",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
