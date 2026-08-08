from __future__ import annotations

import pytest

from urirun_connector_forge import operation_receipt, repository_identity, require_ref, require_sha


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
