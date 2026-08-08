"""Provider-neutral Git forge connector primitives."""

from .core import (
    ForgeHttpClient,
    ForgeHttpError,
    operation_receipt,
    repository_identity,
    require_ref,
    require_sha,
)

__all__ = [
    "ForgeHttpClient",
    "ForgeHttpError",
    "operation_receipt",
    "repository_identity",
    "require_ref",
    "require_sha",
]

__version__ = "0.1.0"
