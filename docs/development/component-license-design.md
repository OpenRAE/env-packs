# Component license design

Issue #708 adds component licenses to kits, packs, and SBOMs.
It also adds a license gate for the repository code and its Python dependencies.
[ADR 0050](../decisions/adrs/0050-declare-component-licenses-and-check-them-before-release.md) records the decisions.

## Removed kit

`infrastructure.application-api-service` declares the source `application-service`.
That source names no product, so no license evidence can exist.
No pack selects the kit. This change removes all its versions from the current collection.
Published package releases keep them. The removal is a breaking change.

## Components and contracts

| Component | Change |
| --- | --- |
| `licensing.py`, new package module | Parse a license expression. Calculate the permissive category from the pinned list. |
| `resources/licensing/blue-oak-council-list-16.json`, new | Exact upstream bytes, SHA-256 `297781e229eb912a48ace40e4643cda6b3f683ac0e3124fa998d35891e63f1c4`. |
| `kit.schema.yaml`, `kit-catalog.schema.yaml` | Add the five optional component fields. State the limit of the kit `license` field. |
| `publication-supply.schema.yaml` | Add `name`, `license_evidence`, and `source_url`. `version` and `license` exist. |
| `kits.py` | Validate the new fields of a component row. |
| `component_boundary.py` | Keep every kit scope. Carry the new fields. Read bundled npm locks. |
| `_pack_fs.py`, `distribution.py` | Share the existing archive limits and member checks. |
| `sbom.py` | Write the expression, the evidence, the source location, and the calculated category. |
| `tools/check_licenses.py`, new | Apply the first-party content policy and the dependency policy. |
| `requirements/license-evidence.yaml`, new | Hold the reviewed dependency records. |
| `ci.yml`, `release-please.yml` | Run the checks before merge and before the tag. |

The permissive calculation is in the package because the SBOM generator uses it.
The policy is in `tools/` because third-party catalogs must not receive it.

### Expression parser

`licensing.py` uses `packaging.licenses.canonicalize_license_expression`.
`packaging` is already in the runtime lock through `raes`.
`pyproject.toml` and `requirements/runtime.in` declare it as `packaging>=24.2`, the first release with that function.
The two locks do not get a new package.

The preflight proposed `license-expression`.
Its wheel contains license data under CC-BY-4.0, which the Blue Oak list does not include.
As a runtime dependency, it would fail the policy that this issue adds.

`packaging` validates an expression but does not return a tree.
A small evaluator reads the canonical tokens with the SPDX order `WITH`, `AND`, `OR`.
It does not use substring matches or `eval`.

The preflight also asked for a recorded choice for `OR`.
The design keeps the full expression and records no choice, because the consumer makes that choice.
The category states only that a permissive choice exists.

## Component declaration

| Field | Meaning |
| --- | --- |
| `name` | Product name. |
| `version` | Release that the author examined for its license. |
| `license` | SPDX expression or `NOASSERTION`. |
| `license_evidence` | An `https` URL at an exact revision, or the path of a bundled license file. |
| `source_url` | An `https` URL of the matching source. Omit it when no source is available. |

These rules apply:

- A `LicenseRef-` license requires a bundled file in `license_evidence`. One file can hold more than one text.
- A URL has no user information. A path must be a member of the kit or pack.
- When a selector matches more than one release, `version` names the newest match at authoring time.
  The license is that of the named release.
- A file header has priority over the root license file of its repository.
- An operating system image uses the license statement that the distribution ships.
  Debian and Ubuntu supply that text, so the declaration uses `LicenseRef-` with that text.
  A product image adds the product license with `AND`.
- One row describes one product. A row that names several products becomes several rows.

### Schema compatibility

All new kit fields are optional, so each existing v1 manifest stays valid.
Kit rows did not have a license before, so the kit loader can reject an invalid value.

The pack `license` field accepted free text before.
The package therefore does not reject a free-text value.
The SBOM shows `NOASSERTION` and keeps the text in the property `raes:component-license-declared`.
The first-party policy rejects that value.

## Component boundary

A kit reference such as `/nodes/gateway/source` is local to its kit.
Two selected kits can use the same local reference. Their rows must remain separate.
The boundary key of a kit row becomes `<kit id>@<version>#<ref>`, with `:<name>` when a name exists.

Percent-encode reserved characters in the reference and name before joining them.
Keep slashes in the reference so a JSON pointer remains readable.
This prevents a colon in either field from merging two different products.
Two materializations of one kit release give one component.

A pack row can complete a missing, invalid, or `NOASSERTION` license.
Only a valid SPDX expression other than `NOASSERTION` counts as a declared license.
Two different declared licenses give `component-boundary.license-mismatch`.
The license, evidence, and bundled text come from the same row.
For equal expressions, an authored row can supply the license data when the derived row has no evidence.
An authored unknown license preserves derived free text.

Authored rows with the same reference and different names remain separate components.
A repeated authored reference with the same or no name gives `component-boundary.duplicate-ref`.
An authored row can still complete a derived component by reference.
Component identifiers remain unique.
Unreadable kit license text gives `license.evidence-unreadable` and stops publication.

A `shipped` or `pinned` pack row needs a digest only when no derived component has the same reference.
This rule moves from the row check to the merge.
Pack authors thus do not copy digests that the SDL already holds.

### Bundled npm locks

The TechVault MCP archives contain nine npm locks with more than 300 different packages.
The boundary derives these components from each `package-lock.json` in a bundled tar archive.

- The key is the package URL, for example `pkg:npm/zod@3.25.76`.
- The scope is `pinned`. It includes development entries because the lock pins them.
- The license and the source location come from the lock entry.
- The `resolved` HTTPS URL supplies evidence; provenance identifies the bundled lock member.
- Link entries, workspace targets, and the root package are not registry dependencies. The reader ignores them.
- Pack declarations cover bundled local products separately.
- When two locks have the same package, the first license that is present applies.
- Some entries have no license in any lock. A pack row supplies each one.

The reader uses the existing archive limits and member checks of `distribution.py`.
That module already imports the component boundary through `verify.py` and `sbom.py`.
The limits and checks thus move to `_pack_fs.py`, which prevents an import cycle.

`distribution.py` imports them from there, and its public `ArchiveLimits` name stays.
The reader accepts a `.` directory, repeated directories, and file names that differ only by case.
Exact duplicate files still fail, and the count, type, path, and size limits remain.

The reader keeps lock members in memory. It extracts and executes nothing.
A nested, unsafe, unreadable, or oversized archive gives one `opaque` component without a license.
A third-party pack can still publish, and the SBOM shows the unknown contents.
The first-party policy fails on that component.

## Pack SBOM

The format stays CycloneDX 1.5 JSON.

| Value | Location |
| --- | --- |
| Component reference | Property `raes:component-ref` |
| Package URL | `purl`, when the reference starts with `pkg:` |
| License | `licenses[0].expression` |
| Unknown license | `licenses[0].license.name` with the value `NOASSERTION` |
| Evidence URL | `externalReferences` with the type `license` |
| Bundled license text | `evidence.licenses[0].license.text`, with the declared license as the name |
| Source location | `externalReferences` with the type `distribution` and the comment `source` |
| Calculated category | Property `raes:license-permissive`, `true` or `false` |
| List version | Metadata property `raes:license-list` with the value `blue-oak-council/16` |

An SPDX expression in CycloneDX 1.5 cannot hold text, so the text uses the evidence field.
A `NOASSERTION` component has no category property.

The release attaches the SBOM of each first-party pack to the GitHub Release.
`raes-pack-release build --publish` already makes these files.

## First-party content policy

`tools/check_licenses.py content` examines the newest release of each kit and each pack.
Each component must have a valid license that is not `NOASSERTION`, and must have evidence.
The tool also compares pack rows with three SDL inventories: `packages`, `software_components`, and spawn-template images.
A reference comparison preserves case, including case-sensitive image tags.
A name without a row is a failure. Review covers products in other SDL fields.

A component is in scope when the pack content ships, pins, installs, runs, or imports it.
Unused optional extras in a bundled `pyproject.toml` are not in scope.

## Python dependency policy

`tools/check_licenses.py distribution` examines the built wheel and sdist, and each locked runtime wheel.
The wheel set is the closure for CPython 3.14 on Linux x86-64.
The tool does not verify the native contents of wheels for other platforms.

The tool uses the first applicable source:

1. `License-Expression` in the wheel metadata.
2. The older `License` field, only when it is a valid SPDX expression.
3. A reviewed record for the same name, version, and wheel SHA-256.

Classifiers are not evidence, because values such as `BSD License` are ambiguous.
A record without a matching wheel is a failure.

### Nested components

| Wheel content | Requirement |
| --- | --- |
| Embedded SBOM in `.dist-info/sboms/` | Check `metadata.component`, its nested components, and top-level components recursively. Each needs a permissive license or matching reviewed evidence. |
| Native code without an embedded SBOM | A record lists the third-party components. An empty list means that review found none. |
| Libraries in a `.libs/` directory | An `auditwheel` SBOM or a record lists them. |
| Nested archive | A record lists its components. |

The archives in the `raes-env-packs` files are pack content. The content policy covers them.

The current closure has 51 packages. These wheels need records:

- No valid license metadata: `defusedxml`, `markdown-it-py`, `mdurl`, `raes`, `rfc8785`, `semantic-version`, `shellingham`, `uvloop`, `z3-solver`.
- Native code without an SBOM: `cffi`, `httptools`, `PyYAML`, `uvloop`, `websockets`, `z3-solver`.
- Embedded SBOM components without licenses: `blake3` 1.0.11 in `blake3`; OpenSSL 4.0.3 and `cryptography_rust` 0.50.2 in `cryptography`.
- Other embedded targets without licenses: `_pydantic_core` 2.50.1 in `pydantic-core`; `rpds-py` and `rpds` 2026.9.1 in `rpds-py`.
- The `_rust_notify` 1.3.0 target in `watchfiles` also needs evidence.

These entries match `requirements/license-evidence.yaml`.
The reader checks the embedded SBOM's `metadata.component` and its nested targets as well as top-level components.

### RAES evidence

| Fact | Value |
| --- | --- |
| Package | `raes` 0.15.0, `raes-0.15.0-py3-none-any.whl` |
| Wheel SHA-256 | `9cabc2362c16c56bac1e0ebf6efa5f897e29dd75c22bfa3189fe3b7ad5a82b49` |
| Source commit | `ca2efb5289b28d09f006825f941e9a435f9cb03f`, tag `v0.15.0` in `OpenRAE/rae` |
| License | MIT, `LICENSE` at that commit, SHA-256 `fa51e511ad8df1c0a68f50872e220a4d5e7afe1b4fa97a39d652d93b7ece262c` |
| Bundled MITRE ATLAS data | Apache-2.0, stated in the data file. The recorded expression is `MIT AND Apache-2.0`. |
| Bundled MITRE ATT&CK data | MITRE ATT&CK terms of use, stated in the data file |

The PyPI provenance record for the wheel names that digest and that commit.
It connects the wheel bytes to the source that has the MIT license.
The Blue Oak policy covers software. The ATT&CK data is not software, so the record names its terms and the expression does not include them.
A later RAES wheel fails until it has its own record or valid license metadata.

### Scope of required dependencies

The policy covers the closure of `[project].dependencies`.
A build from the sdist also installs `hatchling`, which uses `pathspec` under MPL-2.0.
Build tools are not dependencies of the installed package and are not in its SBOM.

`pyproject.toml` changes to `license = "MIT"` with `license-files`.
The built metadata then has a `License-Expression` that the tool can read.

### Distribution SBOM

1. `pip download --require-hashes --no-deps --only-binary :all:` gets the locked wheels.
2. The license check reads those wheels and the built files.
3. A clean virtual environment without `pip` receives those wheels and the built wheel. The install uses no index.
4. `pip check` confirms that no dependency is missing.
5. `cyclonedx-py environment` runs from the tool environment and examines the clean environment.
   `--pyproject` sets the main component.
6. The license tool adds the reviewed licenses to components that have none.

A trial with the current locks gave 51 dependencies and the main component.
It contained no build tool and no SBOM tool. Only `raes` and `z3-solver` had no license.

## Release sequence

```mermaid
sequenceDiagram
    participant D as detect-release
    participant B as build (read-only)
    participant P as publish (pypi environment)
    participant G as GitHub Release
    participant I as PyPI
    D->>B: release target commit
    alt GitHub Release exists
        B->>G: download files
        B->>B: verify file attestations
    else no GitHub Release
        B->>B: write the pack versions, then build files and SBOMs
    end
    B->>B: check content and dependency licenses
    B->>P: files and SHA-256 list
    P->>P: compare SHA-256 values
    P->>P: sign, verify, and push the tag
    P->>P: attest every file and its release target
    P->>G: create Release with all files
    P->>I: upload the same wheel and sdist
```

The `build` job has `contents: read` and `attestations: read`, with no signing secret or OIDC permission.
The SHA-256 list is a job output, so the file transfer cannot replace it.
`publish` fails when a file is missing, added, or different.

It attests every file with standard build provenance and a release-target predicate.
Recovery requires both attestations with the exact repository, workflow identity, issuer, main ref, and GitHub-hosted runner policy.
The signed release-target predicate contains the authorized target commit and release version.
The certificate source digest identifies the workflow run commit, which can differ from the checked-out target during historical recovery.
It cannot serve as the release-target check.
Recovery compares the verified release-target predicate with the authorized target instead.

| Interruption | Retry |
| --- | --- |
| Check fails. | No tag exists. Fix the source and release again. |
| After the tag, before the Release. | No file is public. `build` makes and checks the files again. `publish` verifies and uses the existing tag. |
| A draft Release remains. | A draft is not public. `publish` deletes the draft and creates the Release again. The tag does not change. |
| After the Release, before PyPI is complete. | `build` uses the Release files. `publish` changes no Release file and uploads the missing PyPI files. |

PyPI receives files only after the GitHub Release is public. The two locations thus have the same bytes.
Two local builds of the current commit also gave identical wheels and sdists.
The retry does not rely on that result.

The workflow no longer uses `--clobber`.
A Release without the expected files fails closed.
A release target older than ADR 0050 has no license tool and also fails closed.

## Pull request checks

A new `licenses` job in `ci.yml` builds the files, gets the locked wheels, and runs both checks.
The job has read-only access, uses hashed installs, and joins the `verify` gate.
The existing `audit` job does not change.

## Content corrections

### Kits

Each of the 45 remaining kits gets a new minor version with declarations. Published versions do not change.

- `linux` sources declare the Linux kernel as `GPL-2.0-only WITH Linux-syscall-note`.
- The mail kit declares Postfix and Dovecot as separate components of its one source.
- The Owlbear kit declares its source outputs as `GPL-2.0-only` where the file headers state it.
  Its provenance file states the difference from the MIT root license.
  Its kernel, libbpf, libelf, zlib, and ncurses entry becomes one row for each product.

### Falco rules

Both TechVault packs get new rules in `falco_rules.xml`. The file path and the content identifiers do not change.
The author uses only the Falco JSON output reference and the Wazuh rule syntax reference.

| Rule | Condition | Level |
| --- | --- | --- |
| 305000 | JSON event with the Falco fields `rule`, `priority`, and `source` | 0 |
| 305001 | Priority Debug, Informational, or Notice | 3 |
| 305002 | Priority Warning or Error | 7 |
| 305003 | Priority Critical, Alert, or Emergency | 12 |

Three severity groups replace one rule for each priority.
The rules do not use the blog's custom marker field, identifiers, or description text.
The unused identifiers continue the series of the other pack rules.
The new file is original work under the MIT license.

### MISP sync source and AsyncSSH

`misp-sync-src.tar` gets the upstream `LICENSE` at its root. The other members do not change.
Both packs keep identical archive bytes.

The source imports `asyncssh` in `aptl/core/host_keys.py` and `aptl/api/routers/terminal.py`.
The MISP sync entry point does not import those modules.
The bundled project lists `asyncssh` only in the optional `web` extra, so the pack does not ship or install it.
The packs declare it as an `external` component with `EPL-2.0 OR GPL-2.0-or-later`.
Removal of the import would change pinned upstream source and is not necessary for a correct declaration.

### Shuffle

Shuffle v2.2.0 contains Orborus and the worker under its AGPL-3.0 license.
Upstream later moved Orborus to a repository that has no license file.
The packs declare the examined release `v2.2.0` for Orborus.
The pinned worker image has no source label, so its declaration covers the product and not the image contents.

### Provenance ledgers

- The AI Escape Lab ledger changes its attribution to `Copyright (c) 2026 Samuel (an4kronism)`.
- The two TechVault ledgers record `Copyright (c) 2026 Brad Edwards` for the APTL content.
  The `LICENSE` at the pinned revision says `Copyright (c) 2025 APTL Contributors`. The ledgers change to that text.
- The two TechVault ledgers record the new Falco rules as original work.

## Data flow

```mermaid
flowchart LR
    subgraph content["Untrusted pack and kit content"]
        KIT[(kit.yaml)]
        SUP[(publication-supply.yaml)]
        TAR[(bundled archives)]
    end
    subgraph package["raes-env-packs"]
        CB(component boundary)
        LIC(license evaluator)
        GEN(SBOM generator)
        LIST[(Blue Oak list 16)]
    end
    subgraph ci["Read-only CI and build jobs"]
        POL(license policy tool)
        REC[(reviewed records)]
    end
    subgraph release["Privileged publish job"]
        PUB(publish)
    end
    PYPI[PyPI]
    GH[GitHub Release]
    CON[Consumer]
    KIT -- component rows --> CB
    SUP -- component rows --> CB
    TAR -- npm lock entries --> CB
    LIST -- ratings --> LIC
    CB -- components --> GEN
    LIC -- category --> GEN
    CB -- components --> POL
    PYPI -- hash-checked wheels --> POL
    REC -- digest-bound evidence --> POL
    GEN -- pack SBOMs --> PUB
    POL -- checked files and SHA-256 list --> PUB
    PUB -- files and SBOMs --> GH
    PUB -- wheel and sdist --> PYPI
    GH -- SBOM --> CON
```

Pack content, the package index, and the privileged job are separate trust boundaries.

## Security analysis

The assets are correct license records, the release files, the signing identity, and the build host.

| Threat | Boundary | Control | Verification |
| --- | --- | --- | --- |
| An author hides or misstates a license. | Pack content to SBOM | The boundary keeps every kit scope. Unknown values become `NOASSERTION`. | Scope, conflict, and free-text tests |
| A hostile archive exhausts memory or escapes its path. | Bundled archive to reader | Archive limits, member checks, memory reads, no execution | Oversized, link, traversal, and nested tests |
| A dependency changes its license or bytes. | Package index to policy tool | Lock hashes and digest-bound records | Changed-digest and LGPL wheel tests |
| Files change between check and publication. | `build` to `publish` | SHA-256 job output and no rebuild | Workflow contract test |
| A retry publishes different bytes. | Release retry | Release files are the source. The job verifies attestations and replaces nothing. | Workflow contract test |
| Build code uses the signing identity. | `build` to `publish` | The `build` job has no `id-token` and no write permission. | Workflow permission test |
| A diagnostic exposes pack content. | Tools to CI log | Output has the component, path, and stable code only. | Secret-shaped input test |

These risks remain:

- A wrong but well-formed declaration passes. Review of `license_evidence` is the control.
- A declaration does not describe the full contents of an image.
- Products outside the three compared SDL inventories depend on review.
- Published packages and kits keep their old license records.

## Guardrail checklist

Each negative test uses synthetic input in a temporary directory. No LGPL fixture ships in the sdist.

| Guardrail or boundary | Negative test | Legitimate-caller test |
| --- | --- | --- |
| Free text is not a license. | An invalid kit expression fails. `LicenseRef-` without a bundled text fails. | A valid expression and a bundled text reach the SBOM. |
| Existing v1 content stays valid. | Free text in a pack row becomes `NOASSERTION`. | Every published kit version still loads. |
| No component disappears. | Two kits with one local reference keep two components. An old kit gives `NOASSERTION`. | `unresolved` and `external` rows are in the SBOM. |
| A pack cannot hide a kit license. | A different pack license gives a mismatch. | A pack row completes an old kit row. |
| Archive input is hostile. | Link, traversal, duplicate, oversized, and nested members give an `opaque` component. | The MCP locks give their packages. |
| The tool calculates the category. | A category field in an author input fails. GPL, Lead, `LicenseRef-`, and mixed `AND` are not permissive. | MIT and an `OR` with MIT are permissive. |
| First-party policy is strict. | Missing, invalid, and `NOASSERTION` licenses fail. An SDL package without a row fails. | A declared GPL component passes. |
| Third-party catalogs keep their policy. | None. This guardrail grants access. | A third-party pack with `NOASSERTION` builds a release. |
| Required dependencies are permissive. | Direct, transitive, and nested LGPL wheels fail. An unknown license fails. | The locked closure passes. |
| Evidence is not by name. | The `raes` record with another version or digest fails. An unused record fails. | The locked `raes` wheel passes. |
| The SBOM describes runtime only. | A build or SBOM tool in the component list fails. | The main component and each locked package are present. |
| Checks precede the tag. | A workflow with the check after the tag fails the contract test. | `publish` needs `build` and compares the values. |
| Retry keeps the same bytes. | `--clobber` or a build step in `publish` fails the contract test. | An existing Release supplies the files. |
| CI gate is complete. | A `licenses` job outside `verify` fails the topology test. | The job runs on every pull request. |
| Removed text stays removed. | The old Falco identifiers or marker field fail the pack test. | Each Falco priority matches one new severity rule. |

The four Step 5 checks apply as follows:

- **Credential isolation:** the `build` and `licenses` jobs have no secret and no write permission.
- **Owned identity:** the signing identity stays in `publish`. A retry verifies the repository and workflow identity of each file.
- **Runtime readiness:** this change starts no service. Tests parse the Falco rules but do not load them in Wazuh.
- **Retained-stage compatibility:** every published kit version loads, and existing release targets without the tool fail closed.

The new policy tests join `policy_command` in `.ground-control.yaml`.

## Requirement traceability

[ASP-0007](../requirements/ASP-0007/requirement.md) covers component declarations, permissive tooling dependencies, and checks before release.
The declaration and SBOM contracts have coverage in `test_licensing`, `test_component_boundary`, and `test_sbom`.
`test_license_policy` and `test_distribution_sbom` cover dependency evidence and the runtime inventory.
`test_ci_topology` and `test_release_license_gate` check the CI and release wiring.
Workflow contract tests do not establish live GitHub or PyPI readiness.

## Documentation

- `docs/public/kits.md` and `environment-packs.md` explain the fields and the limit of the kit license.
- `docs/public/distribution.md` explains how a consumer reads the SBOM.
- `docs/public/limitations.md` states that a party that redistributes an image needs the SBOM of that image.
- `pack-layout.md` updates its free-text example and the digest rule.
- `docs/development/ci.md` describes the `licenses` job and the evidence records.

## Variation and limits

A new Blue Oak version replaces the pinned file and the version value in one reviewed change.
A new lock format needs one more reader in the component boundary. The declaration and the SBOM do not change.
No SDL field, RAES contract, pack identity, or trust record changes.

The lock filenames do not change.
`.github/dependabot.yml` adds `packaging` to the runtime dependency allow list and the tooling ignore list.
This keeps its direct runtime declaration in the existing update path.

## References

- [SPDX license expressions](https://spdx.github.io/spdx-spec/v2.3/SPDX-license-expressions/)
- [CycloneDX 1.5 JSON schema](https://github.com/CycloneDX/specification/blob/1.5/schema/bom-1.5.schema.json)
- [Blue Oak Council License List](https://blueoakcouncil.org/list)
- [PEP 639](https://peps.python.org/pep-0639/) and [PEP 770](https://peps.python.org/pep-0770/)
- [Falco output format](https://falco.org/docs/concepts/outputs/formatting/)
- [Wazuh rules syntax](https://documentation.wazuh.com/current/user-manual/ruleset/ruleset-xml-syntax/rules.html)
