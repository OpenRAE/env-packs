---
id: ASP-0007
title: "Declared component licenses and permissive tooling"
status: ACTIVE
type: CONSTRAINT
priority: MUST
created_at: 2026-12-22T00:00:00Z
updated_at: 2026-12-22T00:00:00Z
---

# ASP-0007 — Declared component licenses and permissive tooling

## Statement

Each component of a current first-party kit or pack shall declare a valid SPDX
license expression and its evidence. The pack SBOM shall contain every component
of every selected kit and every component that the pack adds. It shall record an
unknown license as `NOASSERTION`. CI shall reject a first-party component with a
missing, invalid, or unknown license, and shall accept a correctly declared
copyleft or proprietary license. The repository code and its required Python
dependencies shall have permissive licenses, calculated from a pinned Blue Oak
Council License List. The release workflow shall complete the license checks
before it creates the release tag, and shall publish the files that it checked.

## Rationale

Issue #708 lets consumers select, reject, or redistribute components from the
license data in the SBOM. This requirement anchors the CI and release license
checks. ADR 0048 records the decisions.

## Traceability

- IMPLEMENTS → GITHUB_ISSUE `708`
- IMPLEMENTS → CODE_FILE `src/raes_env_packs/licensing.py`
- IMPLEMENTS → CODE_FILE `src/raes_env_packs/kits.py`
- IMPLEMENTS → CODE_FILE `src/raes_env_packs/component_boundary.py`
- IMPLEMENTS → CODE_FILE `src/raes_env_packs/sbom.py`
- IMPLEMENTS → CODE_FILE `src/raes_env_packs/_pack_fs.py`
- IMPLEMENTS → CODE_FILE `tools/check_licenses.py`
- IMPLEMENTS → CODE_FILE `tools/distribution_sbom.py`
- IMPLEMENTS → CODE_FILE `tools/release_tag_gate.py`
- IMPLEMENTS → SPEC `src/raes_env_packs/resources/schemas/kit.schema.yaml`
- IMPLEMENTS → SPEC `src/raes_env_packs/resources/schemas/kit-catalog.schema.yaml`
- IMPLEMENTS → SPEC `src/raes_env_packs/resources/schemas/publication-supply.schema.yaml`
- IMPLEMENTS → CONFIG `src/raes_env_packs/resources/licensing/blue-oak-council-list-16.json`
- IMPLEMENTS → CONFIG `requirements/license-evidence.yaml`
- IMPLEMENTS → CONFIG `pyproject.toml`
- IMPLEMENTS → CONFIG `.github/workflows/ci.yml`
- IMPLEMENTS → CONFIG `.github/workflows/release-please.yml`
- IMPLEMENTS → CONFIG `packs/ai-escape-lab/publication-supply.yaml`
- IMPLEMENTS → CONFIG `packs/techvault/publication-supply.yaml`
- IMPLEMENTS → CONFIG `packs/techvault-participant-study/publication-supply.yaml`
- IMPLEMENTS → ADR `docs/decisions/adrs/0048-declare-component-licenses-and-check-them-before-release.md`
- IMPLEMENTS → DOCUMENTATION `docs/public/kits.md`
- IMPLEMENTS → DOCUMENTATION `docs/public/environment-packs.md`
- IMPLEMENTS → DOCUMENTATION `docs/public/distribution.md`
- TESTS → TEST `tests/test_licensing.py`
- TESTS → TEST `tests/test_license_policy.py`
- TESTS → TEST `tests/test_component_boundary.py`
- TESTS → TEST `tests/test_sbom.py`
- TESTS → TEST `tests/test_distribution_sbom.py`
- TESTS → TEST `tests/test_release_license_gate.py`
- TESTS → TEST `tests/test_release_publish.py`
- TESTS → TEST `tests/test_ci_topology.py`
- TESTS → TEST `tests/test_workflow_permissions.py`
- TESTS → TEST `tests/test_published_kits.py`
- TESTS → TEST `tests/test_owlbear_kit.py`
- TESTS → TEST `tests/test_ai_escape_lab_pack.py`
- TESTS → TEST `tests/test_techvault_pack.py`
- TESTS → TEST `tests/test_techvault_study_pack.py`
- TESTS → TEST `tests/test_package_metadata.py`
