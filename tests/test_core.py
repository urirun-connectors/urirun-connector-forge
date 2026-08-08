from __future__ import annotations

import pytest

from urirun_connector_forge import (
    account_twin,
    operation_receipt,
    repository_identity,
    require_ref,
    require_sha,
    twin_fact,
)


def test_identity_and_refs_are_strict() -> None:
    assert repository_identity("group/subgroup", "repo") == ("group/subgroup", "repo")
    assert require_ref("fix/nested-name") == "fix/nested-name"
    assert require_sha("a" * 40) == "a" * 40
    with pytest.raises(ValueError):
        repository_identity("../group", "repo")
    with pytest.raises(ValueError):
        require_ref("refs//bad")
    with pytest.raises(ValueError):
        require_sha("short")


def test_receipt_has_provider_neutral_shape() -> None:
    result = operation_receipt(
        provider="gitlab",
        operation="forge.branch.delete",
        repository="group/repo",
        expected_head="a" * 40,
        observed_before="present",
        observed_after="absent",
        idempotency_key="plan:action",
        evidence_uri="gitlab://host/branch/query/ref",
    )
    assert result["schema"] == "urirun.forge-operation-receipt/v1"
    assert result["status"] == "validated"


def test_account_twin_is_stable_secret_safe_and_emits_fact() -> None:
    kwargs = {
        "provider": "gitlab",
        "instance_id": "gitlab.example.test",
        "subject": {"id": "7", "username": "tom", "account_type": "user"},
        "scopes": [{"id": "group:2", "name": "Beta"}, {"id": "group:1", "name": "Alpha"}],
        "repositories": [{"id": "repo:2", "full_name": "b/two"}, {"id": "repo:1", "full_name": "a/one"}],
        "capabilities": {"merge_requests": True, "pipelines": True},
        "complete": True,
        "requests": 3,
    }
    first = account_twin(**kwargs, observed_at="2026-08-08T12:00:00Z")
    second = account_twin(**kwargs, observed_at="2026-08-08T13:00:00Z")
    assert first["map_hash"] == second["map_hash"]
    assert [row["id"] for row in first["repositories"]] == ["repo:1", "repo:2"]
    fact = twin_fact(first, "gitlab://host/account/query/twin")
    assert fact["fact_quality"] == "fresh"
    assert fact["payload"]["counts"]["repositories"] == 2


def test_account_twin_rejects_secret_shaped_fields() -> None:
    with pytest.raises(ValueError, match="forge_twin_secret_field_forbidden"):
        account_twin(
            provider="gitea", instance_id="gitea.example.test",
            subject={"id": "1", "access_token": "nope"}, scopes=[], repositories=[],
            capabilities={}, complete=True, requests=1,
        )
