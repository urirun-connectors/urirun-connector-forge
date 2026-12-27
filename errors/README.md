# Error Catalog — urirun-connector-forge

Consumer error catalog required by `wellmanifest/logs`, derived from `urirun_connector_forge/core.py` and `urirun_connector_forge/twin.py`.

## Error Codes and Exceptions

| Code / Exception | Source | Summary |
| --- | --- | --- |
| `ForgeHttpError` | `core.py` | Raised (`RuntimeError`) when bounded HTTP transport to a Git forge fails. |
| `forge_namespace_invalid` | `core.py` | Invalid Git forge namespace identifier. |
| `forge_repository_invalid` | `core.py` | Invalid Git forge repository coordinate. |
| `forge_expected_head_invalid` | `core.py` | Expected head SHA failed validation. |
| `forge_ref_invalid` | `core.py` | Git ref failed validation. |
| `forge_twin_secret_field_forbidden` | `twin.py` | Forbidden secret field detected in digital-twin snapshot payload. |
| `forge_twin_resource_identity_missing` | `twin.py` | Resource identity field missing from twin payload. |
| `forge_twin_provider_invalid` | `twin.py` | Invalid forge provider name in twin payload. |
| `forge_twin_instance_required` | `twin.py` | Instance identifier required in twin payload. |
| `forge_twin_schema_invalid` | `twin.py` | Twin payload failed schema validation. |
