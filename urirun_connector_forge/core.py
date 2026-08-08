"""Strict, secret-safe primitives used by Git forge URI connectors."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any, Mapping

_SLUG = re.compile(r"^[A-Za-z0-9_.-]{1,100}$")
_SHA = re.compile(r"^[0-9a-fA-F]{40}(?:[0-9a-fA-F]{24})?$")
_REF = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,199}$")


class ForgeHttpError(RuntimeError):
    def __init__(self, status: int, code: str, payload: Any = None) -> None:
        super().__init__(f"{code}:{status}")
        self.status = status
        self.code = code
        self.payload = payload


def repository_identity(namespace: str, repository: str) -> tuple[str, str]:
    namespace_parts = namespace.split("/")
    if not namespace_parts or not all(
        part not in {".", ".."} and _SLUG.fullmatch(part) for part in namespace_parts
    ):
        raise ValueError("forge_namespace_invalid")
    if not _SLUG.fullmatch(repository):
        raise ValueError("forge_repository_invalid")
    return namespace, repository


def require_sha(value: str) -> str:
    if not _SHA.fullmatch(value or ""):
        raise ValueError("forge_expected_head_invalid")
    return value.lower()


def require_ref(value: str) -> str:
    if (
        not _REF.fullmatch(value or "")
        or ".." in value
        or "//" in value
        or value.endswith(("/", ".", ".lock"))
    ):
        raise ValueError("forge_ref_invalid")
    return value


@dataclass(frozen=True)
class ForgeHttpClient:
    base_url: str
    headers: Mapping[str, str]
    timeout: float = 30.0

    def request(
        self,
        method: str,
        path: str,
        *,
        body: Mapping[str, Any] | None = None,
        query: Mapping[str, str | int] | None = None,
        expected: tuple[int, ...] = (200,),
    ) -> tuple[int, Any, Mapping[str, str]]:
        if not path.startswith("/") or ".." in urllib.parse.unquote(path):
            raise ValueError("forge_api_path_invalid")
        url = self.base_url.rstrip("/") + path
        if query:
            url += "?" + urllib.parse.urlencode(query)
        request = urllib.request.Request(
            url,
            method=method,
            data=None if body is None else json.dumps(body).encode("utf-8"),
            headers={**self.headers, "accept": "application/json", "content-type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                raw = response.read().decode("utf-8")
                payload = json.loads(raw) if raw else {}
                status = int(response.status)
                response_headers = dict(response.headers.items())
        except urllib.error.HTTPError as error:
            raw = error.read().decode("utf-8", errors="replace")
            try:
                payload = json.loads(raw) if raw else {}
            except json.JSONDecodeError:
                payload = {"message": "invalid_response"}
            if error.code in expected:
                return error.code, payload, dict(error.headers.items())
            raise ForgeHttpError(error.code, "forge_api_failed", payload) from error
        if status not in expected:
            raise ForgeHttpError(status, "forge_api_unexpected_status", payload)
        return status, payload, response_headers


def operation_receipt(
    *,
    provider: str,
    operation: str,
    repository: str,
    expected_head: str,
    observed_before: str,
    observed_after: str,
    idempotency_key: str,
    evidence_uri: str,
    status: str = "validated",
) -> dict[str, Any]:
    if status not in {"validated", "already_satisfied", "failed"}:
        raise ValueError("forge_receipt_status_invalid")
    return {
        "schema": "urirun.forge-operation-receipt/v1",
        "provider": provider,
        "operation": operation,
        "repository": repository,
        "expected_head": require_sha(expected_head),
        "observed_before": observed_before,
        "observed_after": observed_after,
        "idempotency_key": idempotency_key,
        "evidence_uri": evidence_uri,
        "status": status,
    }
