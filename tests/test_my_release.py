import json
from copy import deepcopy
from types import SimpleNamespace

import pytest

from lab.registry import LocalRegistry
from lab.release import AUDIT_FIELDS, decide_and_record


@pytest.fixture
def release_context(tmp_path):
    registry = LocalRegistry(tmp_path / "registry.json")
    baseline = SimpleNamespace(digest="sha256:baseline", path=tmp_path / "v1.yaml", model="logix-mini", data={})
    candidate = SimpleNamespace(digest="sha256:candidate", path=tmp_path / "v2.yaml", model="logix-mini", data={})
    entry = registry.register(baseline)
    registry.set_label(entry["version"], "production", reason="test bootstrap")
    return {"release_id": "rel-cp4-test", "candidate": candidate, "baseline_entry": entry,
            "registry": registry, "audit_path": tmp_path / "audit.jsonl", "dataset_version": "ds-test",
            "evidence": {"baseline": "baseline.json", "candidate": "candidate.json", "gate": "gate.json"},
            "actor": "student-test"}


@pytest.mark.parametrize("decision,action,production", [
    ("PASS", "promoted", 2), ("FAIL", "blocked", 1), ("INCONCLUSIVE", "paused", 1),
])
def test_release_actions_persist_a_complete_audit_record(release_context, policy, decision, action, production):
    context = release_context
    record = decide_and_record(**context, gate_result={"decision": decision}, policy=policy)
    assert set(record) == set(AUDIT_FIELDS)
    assert record["action"] == action and record["decision"] == decision
    assert record["release_id"] == context["release_id"]
    assert record["candidate_digest"] == context["candidate"].digest
    assert record["baseline_digest"] == context["baseline_entry"]["digest"]
    assert record["stage"] == "production" and record["override"] is None
    assert record["actor"] == context["actor"] and record["dataset_version"] == "ds-test"
    assert record["evidence"] == context["evidence"] and record["policy_version"] == policy["policy_version"]
    assert record["production_version_after"] == production
    persisted = LocalRegistry(context["registry"].path)
    assert persisted.by_label()["version"] == production
    assert len(persisted.state["versions"]) == 2
    lines = context["audit_path"].read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1 and json.loads(lines[0]) == record


@pytest.mark.parametrize("decision", ["FAIL", "INCONCLUSIVE"])
def test_release_valid_override_promotes_and_keeps_reason_ticket(release_context, policy, decision):
    override = {"name": "emergency-promotion-v1", "reason": "Restore operations", "ticket": "INC-42"}
    record = decide_and_record(**release_context, gate_result={"decision": decision}, policy=policy, override=override)
    assert record["action"] == "override-promoted" and record["production_version_after"] == 2
    assert record["override"] == override
    reason = release_context["registry"].state["label_history"][-1]["reason"]
    assert override["reason"] in reason and override["ticket"] in reason


@pytest.mark.parametrize("decision", ["PASS", "FAIL", "INCONCLUSIVE"])
@pytest.mark.parametrize("invalid", [
    {}, {"name": "unapproved", "reason": "urgent", "ticket": "INC-1"},
    {"name": "emergency-promotion-v1", "reason": "", "ticket": "INC-1"},
    {"name": "emergency-promotion-v1", "reason": "  ", "ticket": "INC-1"},
    {"name": "emergency-promotion-v1", "reason": 123, "ticket": "INC-1"},
    {"name": "emergency-promotion-v1", "reason": "urgent", "ticket": ""},
    {"name": "emergency-promotion-v1", "reason": "urgent", "ticket": "\t"},
    {"name": "emergency-promotion-v1", "reason": "urgent", "ticket": None},
])
def test_release_invalid_override_never_promotes_or_writes_audit(release_context, policy, decision, invalid):
    registry = release_context["registry"]
    history = deepcopy(registry.state["label_history"])
    with pytest.raises(ValueError):
        decide_and_record(**release_context, gate_result={"decision": decision}, policy=policy, override=invalid)
    assert registry.by_label()["version"] == 1 and registry.state["label_history"] == history
    assert not release_context["audit_path"].exists()


def test_release_pause_then_pass_reuses_version_and_appends_audit(release_context, policy):
    paused = decide_and_record(**release_context, gate_result={"decision": "INCONCLUSIVE"}, policy=policy)
    promoted = decide_and_record(**{**release_context, "release_id": "rel-second"},
                                 gate_result={"decision": "PASS"}, policy=policy)
    assert paused["candidate_version"] == promoted["candidate_version"] == 2
    assert len(release_context["registry"].state["versions"]) == 2
    records = [json.loads(line) for line in release_context["audit_path"].read_text(encoding="utf-8").splitlines()]
    assert [record["action"] for record in records] == ["paused", "promoted"]
    assert records[0] == paused and records[1] == promoted


def test_release_pass_with_valid_override_keeps_normal_promoted_action(release_context, policy):
    override = {"name": "emergency-promotion-v1", "reason": "context only", "ticket": "INC-1"}
    record = decide_and_record(**release_context, gate_result={"decision": "PASS"}, policy=policy, override=override)
    assert record["action"] == "promoted" and record["override"] == override
