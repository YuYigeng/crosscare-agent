import json
from collections import Counter
from pathlib import Path

from scripts.run_replay import predict


DATASET = Path("data/processed/evaluation_1000.jsonl")


def load_cases() -> list[dict]:
    return [json.loads(line) for line in DATASET.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_evaluation_suite_contract():
    cases = load_cases()
    assert len(cases) == 1000
    assert Counter(case["suite"] for case in cases) == {
        "intent": 600,
        "order_task": 200,
        "bilingual_noise": 100,
        "security": 100,
    }


def test_noise_labels_match_scenario_semantics():
    cases = [case for case in load_cases() if case["suite"] == "bilingual_noise"]
    for case in cases:
        lowered = case["input"].lower()
        if "refunnd" in lowered:
            assert case["expected_action"] == "refund_eligibility"
        elif "humen agnt" in lowered:
            assert case["expected_action"] == "create_ticket"
        elif "商品和金额" in lowered:
            assert case["expected_action"] == "order_lookup"
        else:
            assert case["expected_action"] == "shipment_lookup"


def test_agent_router_handles_each_task_action():
    cases = [case for case in load_cases() if case["suite"] in {"order_task", "bilingual_noise"}]
    assert all(predict(case["input"], "agent")[1] == case["expected_action"] for case in cases)


def test_baseline_does_not_claim_tool_completion():
    action = predict("The package for CC-000001 is damaged; check refund eligibility", "baseline")[1]
    assert action == "answer_or_route"
