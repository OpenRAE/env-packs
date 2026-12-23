# Distribute and verify a pack

A published pack release carries a version, content identity, SBOM, and provenance.
Its publisher signs the release separately: `raes-pack-release build --publish` creates no signature.
Consumers can check this evidence before they run the pack. Distribution reuses the identity, lock,
and trust authorities RAES already owns — it adds no second identity, lock, trust
class, or cryptography
([ADR 0037](https://github.com/OpenRAE/env-packs/blob/main/docs/decisions/adrs/0037-compose-verified-pack-distribution-from-existing-authorities.md)).

## The pieces

- **Subject** — the pack's content identity, the validator-derived RAES
  associated-artifact *set digest*. An OCI manifest
  digest is a transport address, never the pack's identity; results always say
  which a `sha256:` value is.
  A signature on an OCI artifact covers its manifest digest and thus the files in it.
  The provenance in that artifact connects the signature to the set digest.
- **SBOM** — a CycloneDX 1.5 JSON inventory bound to the subject.
  It includes all selected kit components and pack additions, including `external` and `unresolved` scope.
  It makes no safety or vulnerability claim.
- **Provenance** — an in-toto statement binding the version, semantic parent,
  source revision, builder, lock state, view identities, and SBOM digest to the
  subject.
- **`release.yaml`** — the single publication carrier. A published release
  references the SBOM and provenance from its `evidence` block; both sit beside
  the release, never inside the identity they describe.

## Publish

Publication requires content identity. Build the release and its evidence:

```sh
raes-pack-release build --pack packs/techvault --out dist/ --publish
```

This validates the pack, generates the SBOM and provenance, and writes them next
to the boundary-split views with `release.yaml`. Use `publication-supply.yaml` for components that the tool cannot derive from the SDL, lock, or kits.
See the [pack reference](environment-packs.md) for external and vendored software.
A component that conflicts with a derived digest or license fails the build.
A new shipped or pinned row needs a digest unless its `ref` matches a derived component.

Signing and pushing to a registry use established tooling (cosign, oras) and a
keyless Sigstore identity, so they run in CI, not on a laptop. The
`Pack distribution rehearsal` workflow does the full publish → sign → install →
verify pass against an ephemeral registry, for the pack directory named by its
`pack` input (default `packs/techvault`).

## Verify

Check an acquired release before you trust its bytes:

```sh
raes-pack-verify --pack ./techvault --release ./dist/techvault-0.1.0
```

Verification keeps five evidence states distinct rather than collapsing them into
a yes/no:

| State | Meaning |
|---|---|
| `verified` | checked and passed under the subject |
| `failed` | checked and did not pass |
| `unverified` | evidence is present; no check result exists |
| `unavailable` | a verifier, registry, or policy authority was not reachable |
| `absent` | the release contains no evidence |

Verification *accepts* a release when static validation, content byte-binding, the
publication profile, the SBOM, and the provenance all verify. Verification reports signature authenticity separately.
`raes-pack-verify` has no signature verifier, so it reports `release-signature` as `unavailable`.
With `--require-signature`, it therefore rejects every release.
To verify a signature, use the Python route in [Verify the signature and install](#verify-the-signature-and-install).

```python
from raes_env_packs import verify_pack_release, load_release_evidence

profile, sbom, provenance = load_release_evidence(release_dir)
result = verify_pack_release(pack_root, release_profile=profile,
                             sbom_document=sbom, provenance_document=provenance)
if not result.accepted:
    reject(result.evidence)
```

## Read component licenses

Use the pack SBOM before you redistribute the pack or any of its parts.
The published release directory contains `<pack-name>-<version>.cdx.json` beside `release.yaml`.
The `evidence.sbom` entry in `release.yaml` gives its path and digest.
The package's GitHub Release also carries an SBOM for each first-party pack.

The separate `raes-env-packs.cdx.json` describes the Python package and its runtime dependencies.
It excludes build tools and SBOM tools.

Read `components` in the pack SBOM:

| Field | Meaning |
| --- | --- |
| `name`, `version` | Named component and examined release, when available. |
| Property `raes:component-ref` | Original component reference, including when `name` gives the product name. |
| `purl` | Package URL when the component reference starts with `pkg:`. |
| `licenses[0].expression` | SPDX license expression, including any `LicenseRef-` identifiers. |
| `licenses[0].license.name` | `NOASSERTION` when the license is unknown or invalid. |
| `externalReferences`, type `license` | License evidence URL. |
| `evidence.licenses[0].license.text.content` | Bundled license text. |
| `externalReferences`, type `distribution`, comment `source` | Matching source URL. |
| Property `raes:component-scope` | Pack scope, including `shipped`, `pinned`, `external`, and `unresolved`. |
| Property `raes:license-permissive` | Calculated category, `true` or `false`, for known expressions. |

The metadata property `raes:license-list` identifies the pinned list as `blue-oak-council/16`.
Authors do not supply the category.

Model, Gold, Silver, and Bronze ratings count as permissive; Lead does not.
For `OR`, one permissive choice is sufficient.
For `AND`, each part must be permissive.
For `WITH`, the base license decides the category.
This calculation does not select a license for you.

`LicenseRef-` identifies text outside the SPDX list and needs your own review of that text.
`NOASSERTION` needs your own review because the SBOM makes no license assertion.
It has no `raes:license-permissive` property.
A component from an older kit without declarations appears as `NOASSERTION`.
For older pack free text, the SBOM also preserves the value in `raes:component-license-declared`.

A named-product declaration does not describe the full contents of a container or virtual machine image.
If you redistribute an image, obtain its image SBOM.
The pack SBOM references separate upstream SBOMs; it does not merge their contents.
Publication and verification reject a pack SBOM above 8 MiB or 200,000 JSON values.

Preserve the third-party copyright and license notices with the content that they describe.
These fields describe inventory and declarations; they give no legal advice.

## Install, update, lock

`raes-pack-dist` plans every operation before it changes the target.
A plan lists the resolved digests, the changes, the verification states, and the classified effects
(network, filesystem, signing, registry).

### Which calls verify a signature

The package contains no signature verifier. You supply one as a Python function.

| Call | Signature check |
| --- | --- |
| `verify_pack_release`, `plan_install`, `plan_update` | Uses the function in `signature_verifier`. |
| `apply_install` | Uses the function in `PromotionPolicy.signature_verifier`. It does not reuse the plan's result. |
| `plan_verify`, `plan_lock`, `plan_publish` | None. These calls accept no verifier. |
| `raes-pack-verify`, `raes-pack-dist` | None. These commands accept no verifier. |

The `release-signature` state shows the result:

- `unavailable`: you supplied no verifier.
- `verified`: your function returned `True`.
- `failed`: your function returned `False` or raised an exception. The plan is then `NOT-APPLICABLE`.
- `absent`: the pack content did not match its identity, so your function did not run. The plan is `NOT-APPLICABLE`.

### Which operations change files

| Operation | File changes |
| --- | --- |
| `raes-pack-release build` | Writes the release under `--out`. |
| `raes-pack-verify`; `raes-pack-dist verify`, `lock`, `publish` | None. `publish` shows a plan only; it does not sign or push. |
| `install` or `update` without `--apply` | None at the target. Verification uses a temporary copy, then removes it. |
| `install` or `update` with `--apply`; `apply_install` | Creates or replaces the target pack and writes a receipt beside it. |

A refused `apply_install` leaves the target unchanged, but it can create the target's parent directory.

### Inspect the plan

```sh
raes-pack-dist install --pack ./techvault --release ./dist/techvault-0.1.0 \
  --target ./environments/techvault
```

The plan contains these lines, and the command exits with code 0:

```text
  [verified    ] provenance
  [unavailable ] release-signature
APPLICABLE
```

`APPLICABLE` means that the content checks passed. It does not show that the signature is valid.
If you add `--apply` to this command, it prints the plan, exits with code 1, and does not install the pack:

```text
raes-pack-dist: release is not authenticated; supply a signature verifier or set require_signature=False to accept an unsigned release
```

### Verify the signature and install

This example uses [oras](https://oras.land/docs/commands/oras_pull/) to pull an OCI artifact and
[cosign](https://docs.sigstore.dev/cosign/verifying/verify/) to check its keyless signature.
The artifact must contain these files at its root:

- the pack archive, here `techvault-0.1.0.tar.gz`
- `release.yaml`, and the SBOM and provenance files that it names

Before you start:

1. Install `oras` and `cosign`.
2. Get the artifact digest, signer identity, and OIDC issuer from a source that you trust.

Replace the uppercase values with the publisher's values:

```python
import subprocess
import tempfile
from pathlib import Path

from raes_env_packs.distribution import (
    PromotionPolicy, apply_install, plan_install, stage_pack_archive)

ARTIFACT = "registry.example/techvault@sha256:<digest>"
ARCHIVE = "techvault-0.1.0.tar.gz"
IDENTITY = "https://github.com/example/packs/.github/workflows/release.yml@refs/heads/main"
ISSUER = "https://token.actions.githubusercontent.com"

target = "./environments/techvault"

# Use only files from the signed digest: a new directory and a pull by digest.
work = Path(tempfile.mkdtemp())
release = work / "release"
pack = work / "techvault"
subprocess.run(["oras", "pull", "--output", str(release), ARTIFACT], check=True)
stage_pack_archive(release / ARCHIVE, pack)


def cosign_verifier(set_digest, provenance):
    """Return True when cosign verifies the artifact and its provenance names this pack."""

    signed = subprocess.run(
        ["cosign", "verify", "--certificate-identity", IDENTITY,
         "--certificate-oidc-issuer", ISSUER, ARTIFACT],
        capture_output=True, check=False)
    subject = provenance["subject"][0]["digest"]["raesAssociatedArtifactSet"]
    return signed.returncode == 0 and set_digest == f"sha256:{subject}"


plan = plan_install(pack, release, target, signature_verifier=cosign_verifier)
print(plan.render_human())
```

Do not replace `pack` or `release` with other local paths. The signature does not cover those files.

This code writes the pulled files to a new temporary directory and changes nothing at the target.
`oras` and `cosign` use the network.
Continue only if the plan shows `release-signature` as `verified` and ends with `APPLICABLE`.
Then apply the same plan with the same verifier:

```python
apply_install(
    plan, pack, release, target, authorized=True,
    policy=PromotionPolicy(signature_verifier=cosign_verifier))
```

You can then delete the temporary directory.

### Apply rules

An `install` or `update` with `--apply` needs Linux: it promotes the staged pack
with the Linux `renameat2` system call, which macOS does not provide. A plan
without `--apply` does not use `renameat2`.

Apply uses the exact authorized plan: the same operation, target, and resolved subject.
It **fails closed on authenticity**: by default, a release must verify its signature before promotion.
Keep this check enabled. Two options accept a release without a verified signature:

- `--allow-unsigned` checks no signature, so it also accepts a release with an invalid signature.
- `require_signature=False` in Python accepts a missing check. It still refuses a check that failed.

Apply re-verifies the staged bytes and promotes them atomically — the live target is
never deleted or overlaid first. It writes a receipt beside the pack with the resolved reference, subject, evidence digests, and verification observations.
An update can show changes, and a rollback can identify the prior release.

`lock` surfaces the reproducible subject and module-lock digests a consumer pins
against; `update` shows the version, dependency, SBOM-scope, and compatibility
changes before applying them. Every command returns stable human or `--json`
output for Hub and MCP delegation.
