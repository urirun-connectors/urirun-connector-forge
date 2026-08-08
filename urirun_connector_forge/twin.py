"""Canonical, secret-safe projections for Git forge account digital twins."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping

_SECRETISH = re.compile(
    r"(?:^|[_-])(authorization|credential|password|private[_-]?key|secret|token)(?:$|[_-])",
    re.IGNORECASE,
)


def _stable(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _stable(value[key]) for key in sorted(value)}
    if isinstance(value, (list, tuple)):
        return [_stable(item) for item in value]
    return value


def reject_secret_fields(value: Any, path: str = "$") -> None:
    """Fail closed when a provider projection accidentally contains secret material."""
    if isinstance(value, Mapping):
        for key, item in value.items():
            if _SECRETISH.search(str(key)):
                raise ValueError(f"forge_twin_secret_field_forbidden:{path}.{key}")
            reject_secret_fields(item, f"{path}.{key}")
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            reject_secret_fields(item, f"{path}[{index}]")


def _dedupe(rows: Iterable[Mapping[str, Any]], identity: str) -> list[dict[str, Any]]:
    indexed: dict[str, dict[str, Any]] = {}
    for raw in rows:
        row = _stable(dict(raw))
        key = str(row.get(identity) or "")
        if not key:
            raise ValueError(f"forge_twin_resource_identity_missing:{identity}")
        indexed[key] = row
    return [indexed[key] for key in sorted(indexed)]


def account_twin(
    *, provider: str, instance_id: str, subject: Mapping[str, Any],
    scopes: Iterable[Mapping[str, Any]], repositories: Iterable[Mapping[str, Any]],
    capabilities: Mapping[str, Any], complete: bool, requests: int,
    errors: Iterable[str] = (), observed_at: str = "",
) -> dict[str, Any]:
    """Build a deterministic account inventory suitable for routing decisions."""
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,31}", provider or ""):
        raise ValueError("forge_twin_provider_invalid")
    if not instance_id.strip():
        raise ValueError("forge_twin_instance_required")
    safe_subject = _stable(dict(subject))
    safe_scopes = _dedupe(scopes, "id")
    safe_repositories = _dedupe(repositories, "id")
    safe_capabilities = _stable(dict(capabilities))
    safe_errors = sorted({str(error) for error in errors if str(error)})
    decision_surface = {
        "provider": provider, "instance_id": instance_id, "subject": safe_subject,
        "scopes": safe_scopes, "repositories": safe_repositories,
        "capabilities": safe_capabilities,
    }
    reject_secret_fields(decision_surface)
    digest = hashlib.sha256(
        json.dumps(decision_surface, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()
    ).hexdigest()
    return {
        "schema": "urirun.forge-account-twin/v1", **decision_surface,
        "counts": {"scopes": len(safe_scopes), "repositories": len(safe_repositories)},
        "collection": {"complete": bool(complete), "requests": max(0, int(requests)),
                       "errors": safe_errors, "truncated": not bool(complete)},
        "map_hash": f"sha256:{digest}",
        "observed_at": observed_at or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "mutation_attempted": False,
    }


def twin_fact(twin: Mapping[str, Any], uri: str) -> dict[str, Any]:
    if twin.get("schema") != "urirun.forge-account-twin/v1":
        raise ValueError("forge_twin_schema_invalid")
    payload = {key: twin[key] for key in (
        "provider", "subject", "scopes", "repositories", "capabilities", "counts", "collection", "map_hash"
    )}
    reject_secret_fields(payload)
    complete = bool((twin.get("collection") or {}).get("complete"))
    return {
        "schema": "subactor.twin-fact/v1", "twin_type": "forge.account",
        "instance_id": str(twin.get("instance_id") or ""), "uri": uri,
        "observed_at": str(twin.get("observed_at") or ""),
        "fact_quality": "fresh" if complete else "partial", "payload": payload,
    }
