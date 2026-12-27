# urirun-connector-forge

Provider-neutral primitives shared by URI Process connectors for GitHub,
GitLab, Gitea/Forgejo, Bitbucket, and future Git forge providers.

The package does not execute provider operations itself. It defines normalized
snapshot and receipt shapes, strict repository/SHA validation, bounded HTTP,
pagination helpers, and state normalization. Provider packages remain the
owners of their URI schemes and authentication bindings.

The canonical Forge digital-twin baseline, account-twin schema, protobuf
contract, provider comparison, and decision policy live in
[`uri-twin/uri-twin-forge`](https://github.com/uri-twin/uri-twin-forge), tagged
independently from this transport package. This connector only produces live
observations and operation receipts conforming to those contracts; it does not
own or fork the twin definition.

Normalized capabilities:

- `forge.repository.snapshot`
- `forge.change_request.close`
- `forge.branch.archive`
- `forge.branch.delete`
- `forge.branch.restore`

Every mutation must use an exact observed head and return a
`urirun.forge-operation-receipt/v1` read-back receipt.

Licensed under Apache-2.0.

## Documentation and Standards

- [Documentation index](docs/README.md)
- [Error catalog](errors/README.md)
