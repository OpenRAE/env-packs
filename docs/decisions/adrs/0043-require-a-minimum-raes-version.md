# ADR 0043 — Require a minimum RAES version

- Status: Accepted
- Date: 2026-10-29
- Supersedes: the exact-pin rule of ADR 0011 (pinned RAES SDL validation) and
  the exact-pin consequence of
  [ADR 0021](0021-adopt-raes-environment-pack-identity.md)
- Coordination: OpenRAE/env-packs issue 504
- Amended 2026-12-21: the dependency range follows the RAES version reset.
  The range excludes releases from the old version sequence (issue 710).

## Context

`pyproject.toml` declared one exact `raes==` version (ADR 0011). The
maintainer decided to stop pinning a specific patch level: when a version and
its successors are valid, the package allows them.

## Decision

- `pyproject.toml` declares one RAES requirement with a minimum version.
  The floor is the oldest RAES release that supplies every RAES API this
  package uses.
- After the version reset, use `raes>=0.15.0,!=0.25.0,<1`.
  RAES 0.25.0 belongs to the old version sequence and sorts above 0.15.0.
  The upper bound excludes the old releases numbered 1 or higher.
  A minimum version alone cannot exclude these old releases.
- `requirements/runtime.in` copies that declaration.
  `requirements/runtime.txt` and `uv.lock` stay exact and hash-locked. They
  record the RAES version that CI tests.
- A change that needs a newer RAES API raises the floor.
- RAES stays a mandatory dependency. Validation still flows only through RAES.

## Consequences

- A consumer can install a newer RAES release within the declared range
  without a new release of this package.
- CI tests the locked RAES version. CI does not test a RAES release above the
  lock until the lock moves.
