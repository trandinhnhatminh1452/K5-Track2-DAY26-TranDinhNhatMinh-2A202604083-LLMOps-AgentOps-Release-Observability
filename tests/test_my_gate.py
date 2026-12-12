from copy import deepcopy

import pytest

from lab.gate import QUALITY_CHECKS, REQUIRED_METRICS, decide


@pytest.mark.parametrize("side", ["baseline", "candidate"])
@pytest.mark.parametrize("key", REQUIRED_METRICS)
@pytest.mark.parametrize("missing", [True, False], ids=["absent", "none"])
def test_gate_requires_every_metric_on_both_sides(policy, metrics, side, key, missing):
    reports = {"baseline": metrics(), "candidate": metrics()}
    if missing:
        reports[side].pop(key)
    else:
        reports[side][key] = None
    result = decide(reports["baseline"], reports["candidate"], policy)
    assert result["decision"] == "INCONCLUSIVE"
    assert result["checks"] == []
    assert any(side in reason and key in reason for reason in result["reasons"])


@pytest.mark.parametrize("side", ["baseline", "candidate"])
@pytest.mark.parametrize("change", [{"n": 14}, {"judge_coverage": 0.89}])
def test_gate_checks_sample_size_and_judge_coverage_for_both_sides(policy, metrics, side, change):
    reports = {"baseline": metrics(), "candidate": metrics()}
    reports[side].update(change)
    result = decide(reports["baseline"], reports["candidate"], policy)
    assert result["decision"] == "INCONCLUSIVE"
    assert any(side in reason and next(iter(change)) in reason for reason in result["reasons"])


@pytest.mark.parametrize("key", ["p95_latency_ms", "cost_per_item_usd"])
@pytest.mark.parametrize("value", [0, -1])
def test_gate_does_not_divide_by_nonpositive_baseline(policy, metrics, key, value):
    result = decide(metrics(**{key: value}), metrics(), policy)
    assert result["decision"] == "INCONCLUSIVE"
    assert any("baseline" in reason and key in reason for reason in result["reasons"])


def test_gate_missing_evidence_takes_priority_over_quality_failures(policy, metrics):
    baseline = metrics(n=4, judge_coverage=0.2)
    baseline.pop("score")
    candidate = metrics(n=10, json_valid_rate=0.1, tool_error_rate=0.9)
    result = decide(baseline, candidate, policy)
    assert result["decision"] == "INCONCLUSIVE"
    assert result["checks"] == []
    assert len(result["reasons"]) == 4


def test_gate_accepts_exact_policy_boundaries_and_float_rounding(policy, metrics):
    baseline = metrics(n=15, judge_coverage=0.9)
    candidate = metrics(n=15, judge_coverage=0.9, json_valid_rate=0.95,
                        tool_error_rate=0.05, score=0.78, p95_latency_ms=1300,
                        cost_per_item_usd=0.0002)
    result = decide(baseline, candidate, policy)
    assert result["decision"] == "PASS"
    assert result["reasons"] == []
    assert [item["name"] for item in result["checks"]] == list(QUALITY_CHECKS)


@pytest.mark.parametrize("change,failed_check", [
    ({"json_valid_rate": 0.94}, "json_valid_rate"),
    ({"tool_error_rate": 0.06}, "tool_error_rate"),
    ({"score": 0.77}, "score_drop"),
    ({"p95_latency_ms": 1301}, "p95_latency_ratio"),
    ({"cost_per_item_usd": 0.000201}, "cost_ratio"),
])
def test_gate_rejects_each_quality_regression_independently(policy, metrics, change, failed_check):
    result = decide(metrics(), metrics(**change), policy)
    assert result["decision"] == "FAIL"
    assert [item["name"] for item in result["checks"] if not item["ok"]] == [failed_check]
    assert len(result["reasons"]) == 1
    assert failed_check in result["reasons"][0]


def test_gate_calculates_all_checks_and_lists_every_failure(policy, metrics):
    result = decide(metrics(), metrics(json_valid_rate=0.1, tool_error_rate=0.9,
                    score=0.1, p95_latency_ms=2000, cost_per_item_usd=0.0003), policy)
    assert result["decision"] == "FAIL"
    assert [item["name"] for item in result["checks"]] == list(QUALITY_CHECKS)
    assert all(not item["ok"] for item in result["checks"])
    assert len(result["reasons"]) == 5


def test_gate_catches_drop_even_when_candidate_score_remains_high(policy, metrics):
    result = decide(metrics(score=0.96), metrics(score=0.93), policy)
    assert result["decision"] == "FAIL"
    assert any(item["name"] == "score_drop" and not item["ok"] for item in result["checks"])


def test_gate_passes_quality_improvement_and_does_not_mutate_inputs(policy, metrics):
    baseline, candidate = metrics(), metrics(score=0.9, p95_latency_ms=900, cost_per_item_usd=0.00009)
    before = deepcopy((baseline, candidate, policy))
    result = decide(baseline, candidate, policy)
    assert result["decision"] == "PASS"
    assert result["policy_version"] == policy["policy_version"]
    assert result["reasons"] == []
    assert (baseline, candidate, policy) == before
