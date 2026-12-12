from copy import deepcopy

import pytest

from lab.bundle import compute_digest


@pytest.fixture
def config_bundle():
    return {
        "model": "logix-mini",
        "params": {"temperature": 0.2, "max_tokens": 256},
        "prompt": "Phân loại ticket và trả về JSON hợp lệ.",
        "tools": [{"name": "lookup_order", "parameters": {"order_id": "string", "region": "string"}}],
    }


def test_digest_is_independent_of_nested_mapping_order(config_bundle):
    reordered = {
        "tools": [{"parameters": {"region": "string", "order_id": "string"}, "name": "lookup_order"}],
        "prompt": config_bundle["prompt"],
        "params": {"max_tokens": 256, "temperature": 0.2},
        "model": "logix-mini",
    }
    assert compute_digest(config_bundle) == compute_digest(reordered)


@pytest.mark.parametrize("field,value", [
    ("model", "logix-pro"),
    ("params", {"temperature": 0.3, "max_tokens": 256}),
    ("prompt", "Prompt mới cho ticket vận hành."),
    ("tools", [{"name": "lookup_order", "parameters": {"id": "string"}}]),
])
def test_digest_changes_for_each_behavior_field(config_bundle, field, value):
    changed = deepcopy(config_bundle)
    changed[field] = value
    assert compute_digest(changed) != compute_digest(config_bundle)


def test_digest_ignores_all_unpinned_metadata(config_bundle):
    described = {**config_bundle, "name": "renamed", "description": "mô tả",
                 "commit_message": "document only", "version": 99, "owner": {"name": "student"}}
    assert compute_digest(described) == compute_digest(config_bundle)


def test_digest_hashes_only_present_fields_without_adding_defaults():
    partial = {"model": "logix-mini", "prompt": "JSON"}
    assert compute_digest(partial) == compute_digest({**partial, "description": "optional fields absent"})
    assert compute_digest(partial) != compute_digest({**partial, "params": {}})
    assert compute_digest(partial) != compute_digest({**partial, "params": None})


def test_digest_does_not_mutate_input(config_bundle):
    before = deepcopy(config_bundle)
    compute_digest(config_bundle)
    assert config_bundle == before
