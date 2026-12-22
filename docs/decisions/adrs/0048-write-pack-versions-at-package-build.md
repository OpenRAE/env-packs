# ADR 0048 — Write pack versions at package build

- Status: Accepted
- Date: 2026-12-22
- Supersedes: [ADR 0045](0045-version-packs-with-the-package.md)
- Extends: [ADR 0008](0008-adopt-release-please.md)

## Context

ADR 0045 stored the package version in every source pack.
Release Please cannot compute the pack digests, so a second job added them to the open release PR.
The release PR was mergeable before that job finished.

Release PR 716 merged 24 seconds after it opened, before the second job ran.
The version gate then stopped the 7.3.1 publication.

## Decision

- Every source pack under `packs/` carries the placeholder version `0.0.0`.
- The `publish` job in `.github/workflows/release-please.yml` runs `tools/sync_pack_versions.py` on its checkout.
  The tool writes the package version and refreshes the pack digests before the tag is signed.
- After the build, the job checks the packs in the wheel and in the source distribution.
  A pack that does not carry the package version stops the job before attestation and publication.
- No job adds a commit to the release PR.
- Do not edit a pack version by hand.

## Consequences

- The release PR is complete when Release Please opens it.
- A release does not change the pack files in the repository.
- Every published pack carries the package version.
- A pack that is read from the Git repository carries `0.0.0`, not the release version.
- Packs in a published package have different digests from the packs at the release tag.
