# ADR 0050 — Declare component licenses and check them before release

- Status: Accepted
- Date: 2026-12-22
- Amends: [ADR 0004](0004-sbom-and-supply-chain.md) (distribution SBOM scope),
  [ADR 0015](0015-attest-python-distribution-build-provenance.md) (build location),
  [ADR 0023](0023-recover-interrupted-signed-releases.md) (retry bytes),
  [ADR 0037](0037-compose-verified-pack-distribution-from-existing-authorities.md) (kit scopes in the pack SBOM), and
  [ADR 0048](0048-write-pack-versions-at-package-build.md) (job that writes the pack versions)
- Coordination: OpenRAE/env-packs issue 708

## Context

The pack SBOM drops kit components with the scope `unresolved` or `external`.
It also has no license for a RAES module, a kit component, or an SDL artifact.
A consumer cannot use it to select, reject, or redistribute components.

The distribution SBOM mixes runtime dependencies with build tools and SBOM tools.
The release workflow pushes the tag before it builds the files.
A license check after the build is thus too late.

Guest software can have a copyleft or proprietary license.
The repository code and its required Python dependencies must have permissive licenses.

## Decision

### Declare component licenses in the existing inputs

- A kit declares its components in `component_inventory`.
  A pack declares its components in `component_boundary`.
- The two inputs accept the optional fields `name`, `version`, `license`, `license_evidence`, and `source_url`.
  The `environment-pack-kit/v1` and `environment-pack-publication-supply/v1` identifiers do not change.
- `license` is an SPDX license expression or `NOASSERTION`.
  A license that is not on the SPDX list uses `LicenseRef-`, and `license_evidence` names the bundled file that holds its text.
- The kit `license` field covers only the files of the kit.
- The CycloneDX pack SBOM is the only export.
  It contains each component of each selected kit at every scope.
  It shows `NOASSERTION` where no valid declaration exists.

### Calculate the permissive category

- The package includes version 16 of the Blue Oak Council License List as data.
- The ratings Model, Gold, Silver, and Bronze are permissive. The rating Lead is not.
  The Council says that Lead licenses lack an essential element of a permissive license.
  It also says that most organizations accept Bronze or better.
- For `OR`, one permissive choice is sufficient. For `AND`, each part must be permissive.
  For `WITH`, the base license decides.
- `LicenseRef-` and `NOASSERTION` are not permissive.
- Authors do not declare the category.

### Keep the first-party policy out of the package

- The package validates the format of a declaration. It does not reject a component for its license.
- A repository tool applies the first-party policy to the newest release of each kit and to each pack.
  It fails on a missing, invalid, or `NOASSERTION` license.
  It accepts a correct copyleft or proprietary declaration.
- Third-party catalogs do not run this tool.

### Bind dependency evidence to bytes

- The repository tool reads the license from each locked runtime wheel.
- A reviewed record applies only to one name, version, and wheel SHA-256.
  A new wheel needs a new record. No rule accepts a package by name.
- Native code and nested archives need an embedded SBOM or a reviewed record.

### Check, then tag, then publish the same files

- A read-only `build` job makes the files, checks them, and gives them to `publish`.
- The `build` job writes the package version into every pack before it builds the files.
  It also checks the packs in the built files.
- `publish` compares the SHA-256 values before it creates the tag. It does not build.
- One command creates the GitHub Release with all files. PyPI publication follows.
- A published GitHub Release is the source for a retry.
  The `build` job downloads its files, verifies their attestations, and checks them again.
  No step replaces a published file.

## Consequences

- Existing v1 kit manifests and pack declarations stay valid.
- An older package release rejects a kit that uses the new fields, because its schema does not permit unknown fields.
- Published kit versions do not change. Their components appear as `NOASSERTION`.
- A runtime wheel update can need a new evidence record. The check then fails until a person reviews the wheel.
- A failed license check stops a release before the tag exists.
- A declaration describes the named product. It does not describe the full contents of an image.
