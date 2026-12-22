# Pack reference

This page is the map of an environment pack: what each part is for, and where the
exact rules live. The normative contract — every field and its constraints —
ships inside the package as `contract/pack-layout.md`. This page explains it;
that file decides it.

For a gentler introduction, start with [what an environment pack is](concepts.md).

## The layout

A pack is a directory. It has a required core and optional layers you add when
the scenario needs them.

```
example-pack/
├── pack.yaml                      # identity and metadata
├── sdl/                           # the scenario start state (RAES SDL)
├── docs/
│   ├── provenance-ledger.yaml     # where the content came from
│   └── golden-readiness-checklist.md
├── assets/                        # custom files, planted content, briefings
├── build/  tests/  docs/walkthroughs/   # the reference triangle (optional)
├── flags/  challenges/  ctfd/     # the flag layer (optional, all-or-nothing)
├── experiments/                   # RAES experiment artifact set (optional)
└── profiles/                      # delivery bundles (optional)
```

## Identity: `pack.yaml`

`pack.yaml` names the pack and points at its other files. It carries the pack's
`name` (which must match the directory), `title`, `version`, and `status`, and it
records which optional layers ship. It is metadata, not a runtime contract.

## The scenario start state

The `sdl/` directory holds the authored environment as one or more
`<name>.sdl.yaml` documents, written in RAES SDL. This is the heart of a pack.

The validator parses **every** `sdl/*.sdl.yaml` through the installed `raes`
release, with full semantic validation. A pack that ships no start-state document,
or any document RAES rejects, fails. The validator validates SDL *through RAES* — this
project restates none of the SDL schema.

RAES resolves SDL modules and records them in its lockfile, `raes.lock.json`. A
pack's resolver cache lives under `sdl/.raes/module-cache/` and does not form part
of the pack's content identity.

Because SDL is the scenario specification, the smallest valid start state is
small:

```yaml
name: example-pack
nodes:
  target:
    type: compute
```

## Provenance ledger

Every pack ships `docs/provenance-ledger.yaml`, referenced from `pack.yaml`. It is
the machine-readable record of a pack's content origins:

- **`sources`** — every upstream corpus, tool, dataset, or original design the
  pack draws on, each with a license and how the pack used it.
- **`artifacts`** — the pack's files, classified by their permitted distribution.
- **`content_safety`** — attestations that the pack carries no real malware,
  live targets, credentials, or sensitive data. All must be true.
- **`review`** — the licensing, attribution, sensitive-data, and offensive-tooling
  review gates, modeled as data.

RAES owns pack *trust* — integrity and authenticity — under its
`reusable-asset-trust-policy`. Governed vocabularies, such as attack tactics and
the controlled concept families, stay in the RAES `concept-authority`. The ledger
records only the content-origin facts RAES does not define, and names those RAES
authorities rather than restating them.

## Compatibility manifest

A pack that needs to describe how it maps onto runtime profiles, delivery
bundles, and artifact boundaries adds `pack.compatibility.yaml` and points at it
from `pack.yaml`. The validator checks it against the packaged schema. It carries
no scenario semantics — scoring, oracles, and telemetry are RAES and runtime
concerns, not pack layers.

## Content identity

A pack can opt into a content identity so a consumer can prove which exact bytes
an identity covers. The pack points at a RAES associated-artifact manifest from
`pack.yaml`. RAES owns the identity model, and this package resolves the pack's
files and hands the bytes to RAES to bind.

Set identity, scenario meaning, and trust are separate claims. Proof of a pack's
bytes does not prove the scenario's semantics, nor that the pack is authentic or
safe to run. See [validating a pack](validating.md) for the API.

## Experiments

A pack can carry the RAES documents that define an experiment over its scenario
family. Put them in `experiments/`:

| File | RAES contract |
| --- | --- |
| `<name>.exp.yaml` | `experiment-authoring-input-v1` |
| `<name>.task.json` | `experiment-task-v1` |
| `<name>.capture.json` | `experiment-capture-spec-v1` |

The scenario family is an `sdl/*.sdl.yaml` document with RAES variation points.
Each experiment names it with an id-only `intended_scenario_ref`:

```yaml
intended_scenario_ref:
  ref_kind: scenario
  ref_id: example-pack   # the SDL document's name
```

The documents join through their RAES references. `task_ref` and
`capture_spec_refs` resolve by id and version, never by file name. Several
experiments can share one task or capture specification.

The validator admits every document and the family through RAES. It checks
selection policies, typed treatments such as `factorial-treatments-v1`, and
scenario bindings against the family. A typed treatment pins the family's
canonical digest, so edit the pins after you edit the family.

Participant targets, apparatus compatibility, and every requested combination
need the consumer's manifests. The RAES trial compiler checks them, so a valid
pack is not yet an admitted trial plan. See
[loading an experiment](validating.md#loading-an-experiment).

Classify `experiments/` in the compatibility manifest's artifact boundaries.
Treatment labels and prompt commitments can reveal the design to participants.
Prompt content stays outside the pack; the family SDL carries only its
commitments.

This support requires CPython 3.14 and layout contract version 8.
Use the RAES dependency range in
[`pyproject.toml`](https://github.com/OpenRAE/env-packs/blob/dev/pyproject.toml).

## Status

`pack.yaml` records a `status`:

- **`draft`** — design and source only; the live scenario is not stood up.
- **`built`** — it stands up, but its participant behavior is not yet proven end
  to end.
- **`golden`** — the live reference build exists and has participant-equivalent
  proof.

`golden` is a participant claim, not a management-plane one. See
[golden readiness](golden-readiness.md) for the bar.

## Optional layers

- **Reference triangle** — `build/` stands the environment up, `tests/` exercises
  its required behavior, and `docs/walkthroughs/` is the human, command-by-command
  version. The three must agree; a mismatch is a defect.
- **Flag layer** — `flags/`, `challenges/`, and `ctfd/` ship together or not at
  all, for capture-the-flag content.
- **Delivery profiles** — `profiles/` selects which participant, facilitator, or
  presenter files a given audience sees. It changes exposure, not the scenario.

## Build and release

`raes-pack-release` is the repository-wide, read-only gate that lints a pack,
builds a boundary-split release tree, leak-scans the participant tier, and emits a
validated publication profile. Run `raes-pack-release check --all` in a catalog
you control.

This repository's selected first-party packs live under `packs/`.
The explicit gates are `raes-pack-validate --packs-root packs` and
`raes-pack-release check --packs-root packs`. The explicit root prevents the
legacy external-catalog default (`environments/`) from hiding hosted packs.

To *publish* a release — content identity, a CycloneDX SBOM, and provenance a
consumer can verify before install — run `raes-pack-release build --publish` and
follow [distribute and verify](distribution.md). Publishing requires the pack to
opt into [content identity](#content-identity). The release tool generates the
SBOM from the pack's component boundary and binds it to that identity.

## Component license declarations

Point `pack.yaml` at the component declaration file:

```yaml
publication_supply: publication-supply.yaml
```

In that file, add pack components to `component_boundary`.
Include products that the pack ships, pins, installs, runs, or imports.
Use `name` for the product and `version` for the release examined for its license.
Set `license` to an SPDX license expression.
Use `NOASSERTION` when the license is unknown.

Set `license_evidence` to an HTTPS license URL or a bundled file path relative to the pack root.
Use evidence from the examined release or source revision.
Set `source_url` to the matching HTTPS source URL when source is available.
URLs must contain no credentials.

For a license outside the SPDX list, use a `LicenseRef-` identifier and bundle the license text.
Set `license_evidence` to that text file.
Include the declaration and bundled text in the pack's associated-artifact manifest when the pack uses content identity.

The Redis row in `packs/techvault/publication-supply.yaml` provides this example.
This excerpt keeps the component identity and license fields:

```yaml
schema_version: environment-pack-publication-supply/v1
component_boundary:
  - id: component-8-redis
    scope: external
    kind: executable
    authority: author-declared-external
    ref: Redis
    name: Redis
    version: 7.4.12
    license: (LicenseRef-RSALv2 OR SSPL-1.0) AND BSD-2-Clause AND BSD-3-Clause AND CC0-1.0 AND ISC AND MIT
    license_evidence: licenses/RSALv2-redis-7.4.12-LICENSE.txt
    source_url: https://github.com/redis/redis/tree/7.4.12
    description: Cache for MISP.
```

A declaration covers the named product, not a complete container or virtual machine image.
Image redistribution needs the SBOM of the selected image.

The boundary includes every selected kit component, including `unresolved` and `external` rows.
It also includes locked RAES modules, exact SDL artifacts, bundled npm lock entries, and pack additions.

A pack row can complete a missing, invalid, or `NOASSERTION` license.
It cannot replace a valid SPDX expression other than `NOASSERTION`.
Two different valid expressions or a conflicting digest fail publication.
The license, evidence, and bundled text come from the same row.
For equal expressions, an authored row can supply the license data when the derived row has no evidence.

An authored unknown license preserves derived free text.
Authored rows with the same `ref` and different names remain separate components.
A repeated authored `ref` with the same or no name fails publication.
A new `shipped` or `pinned` row needs a digest unless it matches a derived component by `ref`.
Those scopes cannot use `author-declared-external` authority.

The tool calculates the permissive category from the pinned Blue Oak Council License List, version 16.
Authors never supply this category.
The package accepts `NOASSERTION` and keeps compatibility with older declarations.
The first-party content check rejects missing, invalid, and unknown licenses, and requires evidence.
Correct copyleft and proprietary declarations pass the first-party content check.
See [the pack SBOM](distribution.md#read-component-licenses) for consumer fields and review limits.

## Catalog projection

`raes-pack-catalog` renders a versioned, machine-readable
[catalog projection](catalog.md) of a pack — its "card" — and aggregates cards
from many repositories into one static index. It is a generated read model over
the facts above; it adds no new pack fields and no scenario semantics.

## The boundary

Owning the format is not owning a scenario authored in it, and not realizing that
scenario at runtime. The [ownership boundary](ownership-boundary.md) sets out the
four owners — RAES, this repository, the downstream scenario owner, and the
runtime. It specifies what each may not decide for the others.

## The normative sources

This page explains the format. These decide it:

- `contract/pack-layout.md`, bundled in the package — the field-by-field layout
  contract.
- The packaged schemas under `schemas/` — provenance and compatibility.
- The installed `raes` release, at or above the package's minimum version — all
  SDL semantics.
