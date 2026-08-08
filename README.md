# urirun-connector-forge

Provider-neutral primitives shared by URI Process connectors for GitHub,
GitLab, Gitea/Forgejo, Bitbucket, and future Git forge providers.

The package does not execute provider operations itself. It defines normalized
snapshot and receipt shapes, strict repository/SHA validation, bounded HTTP,
pagination helpers, and state normalization. Provider packages remain the
owners of their URI schemes and authentication bindings.

Normalized capabilities:

- `forge.repository.snapshot`
- `forge.change_request.close`
- `forge.branch.archive`
- `forge.branch.delete`
- `forge.branch.restore`

Every mutation must use an exact observed head and return a
`urirun.forge-operation-receipt/v1` read-back receipt.

Licensed under Apache-2.0.
