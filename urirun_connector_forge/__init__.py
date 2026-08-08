"""Provider-neutral Git forge connector primitives."""

from .core import (
    ForgeHttpClient,
    ForgeHttpError,
    operation_receipt,
    repository_identity,
    require_ref,
    require_sha,
)
from .twin import account_twin, reject_secret_fields, twin_fact

__all__ = [
    "ForgeHttpClient",
    "ForgeHttpError",
    "operation_receipt",
    "repository_identity",
    "require_ref",
    "require_sha",
    "account_twin",
    "reject_secret_fields",
    "twin_fact",
]

__version__ = "0.3.0"
