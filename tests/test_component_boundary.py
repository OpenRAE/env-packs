"""Tests for the pack-controlled component boundary gate (ADR 0037, ASP-0004)."""

from __future__ import annotations

import hashlib
import dataclasses
import io
import tarfile
import json
import os
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import yaml

from raes_env_packs import component_boundary as cb
from raes_env_packs import digest as digest_module
from raes_env_packs import sbom
from raes_env_packs import _pack_fs

_HERE = os.path.dirname(os.path.abspath(__file__))
_TECHVAULT = os.path.join(os.path.dirname(_HERE), "packs", "techvault")


def _techvault_with_associated_component(tmp: str, ref: str) -> str:
    """Copy TechVault, opt it into a component boundary with an associated-artifact
    row, and rebind its content-identity manifest so the pack still byte-binds.

    This is the only way to exercise the ``authority: associated-artifact``
    reconciliation branch of ``pack_component_boundary`` against a real
    content-identified pack, where ``_associated_artifact_ids`` is non-empty.
    """

    pack = os.path.join(tmp, "techvault")
    shutil.copytree(_TECHVAULT, pack)
    supply = {
        "schema_version": cb.SUPPLY_SCHEMA_VERSION,
        "component_boundary": [{
            "id": "assoc-c1", "scope": "shipped", "kind": "other",
            "authority": "associated-artifact", "ref": ref,
            "digest": "sha256:" + "0" * 64, "description": "an associated artifact",
        }],
    }
    with open(os.path.join(pack, "publication-supply.yaml"), "w", encoding="utf-8") as fh:
        yaml.safe_dump(supply, fh)
    pack_yaml = os.path.join(pack, "pack.yaml")
    with open(pack_yaml, encoding="utf-8") as fh:
        manifest_yaml = yaml.safe_load(fh)
    manifest_yaml["publication_supply"] = "publication-supply.yaml"
    with open(pack_yaml, "w", encoding="utf-8") as fh:
        yaml.safe_dump(manifest_yaml, fh, sort_keys=False)
    # Cover the new file in the associated-artifact manifest, then rebind
    # checksums/sizes/set-digest from the actual bytes so the pack byte-binds.
    aa_path = os.path.join(pack, "associated-artifacts.json")
    with open(aa_path, encoding="utf-8") as fh:
        aa = json.load(fh)
    with open(os.path.join(pack, "publication-supply.yaml"), "rb") as fh:
        raw = fh.read()
    # Replace the record of the pack's own declaration; one record owns each file.
    aa["artifacts"] = {
        key: record for key, record in aa["artifacts"].items()
        if record["uri"] != "raes-environment-pack:/publication-supply.yaml"
    }
    aa["artifacts"]["techvault-publication-supply"] = {
        "artifact_id": "techvault-publication-supply", "role": "other",
        "media_type": "application/yaml",
        "uri": "raes-environment-pack:/publication-supply.yaml",
        "checksum": {"algorithm": "sha256", "value": hashlib.sha256(raw).hexdigest()},
        "size_bytes": len(raw), "created_at": "2026-08-02T00:00:00Z",
        "source": "environment-pack-author", "satisfies_refs": [],
        "sensitivity": "public", "description": None,
    }
    with open(aa_path, "w", encoding="utf-8") as fh:
        json.dump(aa, fh)
    derived = digest_module.derive_pack_content_manifest(pack)
    with open(aa_path, "w", encoding="utf-8") as fh:
        fh.write(derived.model_dump_json(indent=2) + "\n")
    return pack


def _codes(diagnostics) -> set[str]:
    return {d.code for d in diagnostics}


def _component(**overrides) -> dict:
    row = {
        "id": "comp-a",
        "scope": "pinned",
        "kind": "container-image",
        "authority": "raes-artifact",
        "ref": "registry.example/app",
        "digest": "sha256:" + "a" * 64,
        "description": "the application image",
    }
    row.update(overrides)
    return row


def _supply(**overrides) -> dict:
    document = {"schema_version": cb.SUPPLY_SCHEMA_VERSION}
    document.update(overrides)
    return document


class SchemaValidationTests(unittest.TestCase):
    def test_valid_minimal_document_has_no_diagnostics(self) -> None:
        diagnostics, components = cb.validate_publication_supply_document(_supply())
        self.assertEqual(diagnostics, [])
        self.assertEqual(components, ())

    def test_missing_schema_version_is_a_required_violation(self) -> None:
        diagnostics, _ = cb.validate_publication_supply_document({})
        self.assertIn("publication-supply.schema.required", _codes(diagnostics))

    def test_wrong_schema_version_is_a_const_violation(self) -> None:
        diagnostics, _ = cb.validate_publication_supply_document(
            {"schema_version": "environment-pack-publication-supply/v99"}
        )
        self.assertIn("publication-supply.schema.const", _codes(diagnostics))

    def test_unknown_top_level_field_is_rejected(self) -> None:
        diagnostics, _ = cb.validate_publication_supply_document(_supply(sbom="x"))
        self.assertIn("publication-supply.schema.unknown", _codes(diagnostics))

    def test_unknown_component_scope_is_rejected(self) -> None:
        diagnostics, _ = cb.validate_publication_supply_document(
            _supply(component_boundary=[_component(scope="whenever")])
        )
        self.assertIn("publication-supply.schema.enum", _codes(diagnostics))

    def test_component_missing_required_field_is_rejected(self) -> None:
        row = _component()
        del row["description"]
        diagnostics, _ = cb.validate_publication_supply_document(
            _supply(component_boundary=[row])
        )
        self.assertIn("publication-supply.schema.required", _codes(diagnostics))

    def test_valid_component_parses(self) -> None:
        diagnostics, components = cb.validate_publication_supply_document(
            _supply(component_boundary=[_component()])
        )
        self.assertEqual(diagnostics, [])
        self.assertEqual(len(components), 1)
        self.assertEqual(components[0].ref, "registry.example/app")


class ComponentSemanticsTests(unittest.TestCase):
    def test_controlled_component_without_digest_is_blocked(self) -> None:
        row = _component(scope="shipped", authority="raes-source")
        del row["digest"]
        diagnostics, declared = cb.validate_publication_supply_document(
            _supply(component_boundary=[row])
        )
        self.assertEqual(diagnostics, [])
        _, diagnostics = cb.merge_components([], declared)
        self.assertIn("component-boundary.missing-digest", _codes(diagnostics))

    def test_controlled_component_declared_external_is_blocked(self) -> None:
        diagnostics, _ = cb.validate_publication_supply_document(
            _supply(component_boundary=[
                _component(scope="pinned", authority="author-declared-external")
            ])
        )
        self.assertIn(
            "component-boundary.external-authority-on-controlled", _codes(diagnostics)
        )

    def test_external_component_may_lack_a_digest(self) -> None:
        row = _component(scope="external", authority="author-declared-external")
        del row["digest"]
        diagnostics, _ = cb.validate_publication_supply_document(
            _supply(component_boundary=[row])
        )
        self.assertEqual(diagnostics, [])

    def test_malformed_digest_is_rejected(self) -> None:
        diagnostics, _ = cb.validate_publication_supply_document(
            _supply(component_boundary=[_component(digest="sha256:nothex")])
        )
        self.assertIn("component-boundary.digest-invalid", _codes(diagnostics))

    def test_duplicate_component_id_is_rejected(self) -> None:
        diagnostics, _ = cb.validate_publication_supply_document(
            _supply(component_boundary=[_component(), _component(ref="other")])
        )
        self.assertIn("component-boundary.duplicate-id", _codes(diagnostics))

    def test_empty_description_is_rejected(self) -> None:
        diagnostics, _ = cb.validate_publication_supply_document(
            _supply(component_boundary=[_component(description="   ")])
        )
        self.assertIn("component-boundary.empty-field", _codes(diagnostics))


class _FakeLockRecord(object):
    def __init__(self, module_id: str, module_version: str, content_digest: str) -> None:
        self.module_id = module_id
        self.module_version = module_version
        self.content_digest = content_digest


class _FakeLockfile(object):
    def __init__(self, imports) -> None:
        self.imports = imports


class IncumbentTests(unittest.TestCase):
    def _kit_rows(self, **overrides):
        row = {"scope": "external", "ref": "/nodes/gateway/source",
               "description": "synthetic product", "__kit_id": "infra.one",
               "__kit_version": "1.0.0", "license": "MIT", "name": "Example",
               "version": "2", "license_evidence": "https://example.org/v2/LICENSE",
               "source_url": "https://example.org/v2"}
        row.update(overrides)
        return row

    def _merged_kits(self, rows):
        derived = cb.incumbent_components(lockfile=None, kit_inventories=rows, scenarios=())
        components, diagnostics = cb.merge_components(derived, [])
        self.assertEqual(diagnostics, [])
        return components

    def test_all_kit_scopes_reach_sbom(self):
        scopes = ("shipped", "pinned", "external", "runtime-selected", "opaque", "unresolved")
        components = self._merged_kits([self._kit_rows(scope=s, ref=s) for s in scopes])
        document = sbom.generate_sbom(pack_name="x", pack_version="1",
                                    set_digest="sha256:" + "a" * 64, components=components)
        self.assertEqual({dict((p["name"], p["value"]) for p in c["properties"])
                          ["raes:component-scope"] for c in document["components"]}, set(scopes))

    def test_kit_local_refs_do_not_collide(self):
        components = self._merged_kits([self._kit_rows(), self._kit_rows(__kit_id="infra.two")])
        self.assertEqual({c.ref for c in components}, {
            "infra.one@1.0.0#/nodes/gateway/source:Example",
            "infra.two@1.0.0#/nodes/gateway/source:Example"})

    def test_kit_key_delimiters_cannot_hide_components(self):
        components = self._merged_kits([self._kit_rows(ref="/foo:bar", name="baz"),
                                        self._kit_rows(ref="/foo", name="bar:baz")])
        self.assertEqual(len(components), 2)
        self.assertEqual(len({c.ref for c in components}), 2)

    def test_repeated_materialization_is_deduplicated(self):
        components = self._merged_kits([self._kit_rows(), self._kit_rows()])
        self.assertEqual(len(components), 1)
        self.assertEqual(components[0].license, "MIT")
        self.assertEqual(components, self._merged_kits([self._kit_rows()]))

    def test_kit_license_fields_are_carried(self):
        component = self._merged_kits([self._kit_rows()])[0]
        self.assertEqual(component.version, "2")
        self.assertEqual(component.name, "Example")
        self.assertEqual(component.license_evidence, "https://example.org/v2/LICENSE")
        self.assertEqual(component.source_url, "https://example.org/v2")

    def test_lock_module_becomes_a_pinned_incumbent(self) -> None:
        components = cb.incumbent_components(
            lockfile=_FakeLockfile([_FakeLockRecord("infra.identity", "1.0.0", "b" * 64)]),
            kit_inventories=[],
            scenarios=(),
        )
        self.assertEqual(len(components), 1)
        module = components[0]
        self.assertEqual(module.ref, "infra.identity")
        self.assertEqual(module.scope, "pinned")
        self.assertEqual(module.authority, "module-lock")
        self.assertEqual(module.digest, "sha256:" + "b" * 64)

    def test_shipped_and_external_kit_components_are_included(self) -> None:
        components = cb.incumbent_components(
            lockfile=None,
            kit_inventories=[
                {"scope": "shipped", "authority": "raes-source",
                 "ref": "kit.file.a", "description": "shipped file", "__kit_id": "k"},
                {"scope": "external", "authority": "author-declared-external",
                 "ref": "kit.file.b", "description": "external", "__kit_id": "k"},
            ],
            scenarios=(),
        )
        refs = {c.ref for c in components}
        self.assertIn("k@#kit.file.a", refs)
        self.assertIn("k@#kit.file.b", refs)


class MergeTests(unittest.TestCase):
    def test_pack_completes_unknown_derived_license_with_matching_evidence(self):
        for authority, value in (("kit", "NOASSERTION"),
                                 ("associated-artifact", "SEE LICENSE IN LICENSE.md")):
            with self.subTest(authority=authority, license=value):
                incumbent = dataclasses.replace(
                    self._incumbent("pkg:npm/demo@1", "sha256:" + "a" * 64),
                    authority=authority, license=value,
                    license_evidence="old.txt", license_text="Old terms")
                declared = dataclasses.replace(
                    self._declared(ref=incumbent.ref, license="MIT"),
                    license_evidence="new.txt", license_text="New terms")
                (component,), diagnostics = cb.merge_components([incumbent], [declared])
                self.assertEqual(diagnostics, [])
                self.assertEqual((component.license, component.license_evidence,
                                  component.license_text), ("MIT", "new.txt", "New terms"))

    def test_authored_unknown_keeps_derived_free_text(self):
        incumbent = dataclasses.replace(
            self._incumbent("demo", "sha256:" + "a" * 64),
            license="SEE LICENSE IN LICENSE.md", license_evidence="old.txt",
            license_text="Old terms")
        for value in (None, "NOASSERTION", "unknown terms"):
            with self.subTest(license=value):
                declared = dataclasses.replace(self._declared(ref="demo", license=value),
                                               license_evidence="new.txt", license_text="New terms")
                (component,), diagnostics = cb.merge_components([incumbent], [declared])
                self.assertEqual(diagnostics, [])
                self.assertEqual((component.license, component.license_evidence,
                                  component.license_text),
                                 (incumbent.license, "old.txt", "Old terms"))

    def test_license_evidence_does_not_cross_rows(self):
        incumbent = dataclasses.replace(self._incumbent("demo", "sha256:" + "a" * 64),
                                       license=None, license_evidence="old.txt",
                                       license_text="Old terms")
        declared = self._declared(ref="demo", license="MIT")
        (component,), diagnostics = cb.merge_components([incumbent], [declared])
        self.assertEqual(diagnostics, [])
        self.assertEqual((component.license, component.license_evidence, component.license_text),
                         ("MIT", None, None))

    def test_same_license_can_complete_missing_derived_evidence(self):
        incumbent = dataclasses.replace(self._incumbent("demo", "sha256:" + "a" * 64),
                                       license="MIT", license_text="Unpaired old terms")
        declared = dataclasses.replace(self._declared(ref="demo", license="MIT"),
                                       license_evidence="new.txt", license_text="New terms")
        (component,), diagnostics = cb.merge_components([incumbent], [declared])
        self.assertEqual(diagnostics, [])
        self.assertEqual((component.license, component.license_evidence, component.license_text),
                         ("MIT", "new.txt", "New terms"))

    def test_second_named_row_still_checks_the_derived_digest(self):
        incumbent = self._incumbent("shared", "sha256:" + "a" * 64)
        first = self._declared(id="first", ref="shared", name="First")
        second = self._declared(id="second", ref="shared", name="Second",
                                digest="sha256:" + "b" * 64)
        components, diagnostics = cb.merge_components([incumbent], [first, second])
        self.assertEqual([(d.code, d.path) for d in diagnostics],
                         [("component-boundary.digest-mismatch", "second")])
        self.assertEqual(len(components), 1)

    def test_authored_products_with_one_ref_stay_separate(self):
        first = self._declared(id="first", ref="shared", name="First", license="MIT")
        second = self._declared(id="second", ref="shared", name="Second", license="Apache-2.0")
        components, diagnostics = cb.merge_components([], [first, second])
        self.assertEqual(diagnostics, [])
        self.assertEqual(components, [first, second])
        document = sbom.generate_sbom(pack_name="demo", pack_version="1",
            set_digest="sha256:" + "a" * 64, components=components)
        self.assertEqual(len({entry["bom-ref"] for entry in document["components"]}), 2)

    def test_repeated_authored_ref_has_a_stable_diagnostic(self):
        for first_name, second_name in (("First", "First"), ("First", None),
                                        (None, "Second"), (None, None)):
            with self.subTest(names=(first_name, second_name)):
                first = dataclasses.replace(self._declared(id="first", ref="shared"), name=first_name)
                second = dataclasses.replace(self._declared(id="second", ref="shared"), name=second_name)
                components, diagnostics = cb.merge_components([], [first, second])
                self.assertEqual([(d.code, d.path) for d in diagnostics],
                                 [("component-boundary.duplicate-ref", "second")])
                self.assertEqual(components, [first])

    def test_authored_id_cannot_duplicate_a_derived_bom_ref(self):
        incumbent = self._incumbent("derived", "sha256:" + "a" * 64)
        declared = self._declared(id=incumbent.id, ref="authored")
        components, diagnostics = cb.merge_components([incumbent], [declared])
        self.assertIn("component-boundary.duplicate-id", _codes(diagnostics))
        self.assertEqual(len({c.id for c in components}), len(components))

    def test_pack_cannot_replace_kit_license(self):
        incumbent = dataclasses.replace(self._incumbent("kit#product", "sha256:" + "a" * 64),
                                        authority="kit", license="GPL-2.0-only")
        declared = self._declared(ref=incumbent.ref, license="MIT")
        components, diagnostics = cb.merge_components([incumbent], [declared])
        self.assertIn("component-boundary.license-mismatch", _codes(diagnostics))
        self.assertEqual(components[0].license, "GPL-2.0-only")

    def test_pack_can_complete_legacy_kit_license(self):
        incumbent = dataclasses.replace(self._incumbent("kit#product", "sha256:" + "a" * 64),
                                        authority="kit")
        declared = self._declared(ref=incumbent.ref, license="MIT", name="Product",
                                  license_evidence="https://example.org/v1/LICENSE",
                                  source_url="https://example.org/v1")
        components, diagnostics = cb.merge_components([incumbent], [declared])
        self.assertEqual(diagnostics, [])
        self.assertEqual(components[0].license_evidence, "https://example.org/v1/LICENSE")
        self.assertEqual(components[0].source_url, "https://example.org/v1")

    def test_derived_digest_satisfies_pack_row(self):
        row = _component(digest=None)
        diagnostics, declared = cb.validate_publication_supply_document(_supply(component_boundary=[row]))
        self.assertEqual(diagnostics, [])
        components, diagnostics = cb.merge_components(
            [self._incumbent(row["ref"], "sha256:" + "a" * 64)], declared)
        self.assertEqual(diagnostics, [])
        self.assertEqual(components[0].digest, "sha256:" + "a" * 64)

    def test_unmatched_controlled_row_still_requires_digest(self):
        _, declared = cb.validate_publication_supply_document(
            _supply(component_boundary=[_component(digest=None)]))
        _, diagnostics = cb.merge_components([], declared)
        self.assertIn("component-boundary.missing-digest", _codes(diagnostics))

    def _declared(self, **overrides) -> cb.Component:
        _diag, components = cb.validate_publication_supply_document(
            _supply(component_boundary=[_component(**overrides)])
        )
        return components[0]

    def _incumbent(self, ref: str, digest: str) -> cb.Component:
        return cb.Component(
            id="artifact-x", scope="pinned", kind="container-image",
            authority="raes-artifact", ref=ref, version=None, digest=digest,
            license=None, provenance="sdl-source", upstream_sbom=None,
            description="pinned",
        )

    def test_author_only_component_is_added(self) -> None:
        declared = self._declared(
            scope="external", authority="author-declared-external",
            ref="pypi/example", digest=None,
        )
        components, diagnostics = cb.merge_components([], [declared])
        self.assertEqual(diagnostics, [])
        self.assertIn("pypi/example", {c.ref for c in components})

    def test_author_digest_contradicting_incumbent_is_rejected(self) -> None:
        incumbent = self._incumbent("registry.example/app", "sha256:" + "b" * 64)
        declared = self._declared(
            ref="registry.example/app", authority="raes-artifact",
            digest="sha256:" + "c" * 64,
        )
        _components, diagnostics = cb.merge_components([incumbent], [declared])
        self.assertIn("component-boundary.digest-mismatch", _codes(diagnostics))

    def test_author_enrichment_keeps_incumbent_identity(self) -> None:
        incumbent = self._incumbent("registry.example/app", "sha256:" + "b" * 64)
        declared = self._declared(
            ref="registry.example/app", authority="raes-artifact",
            digest="sha256:" + "b" * 64, license="Apache-2.0",
        )
        components, diagnostics = cb.merge_components([incumbent], [declared])
        self.assertEqual(diagnostics, [])
        self.assertEqual(len(components), 1)
        self.assertEqual(components[0].digest, "sha256:" + "b" * 64)
        self.assertEqual(components[0].license, "Apache-2.0")


class PackLoaderTests(unittest.TestCase):
    def test_kit_license_read_error_is_a_stable_diagnostic(self):
        for raw in (b"x" * (1024 * 1024 + 1), b"\xff", b"Synthetic terms"):
            with self.subTest(size=len(raw)), tempfile.TemporaryDirectory() as tmp:
                pack = self._write_pack(tmp, None)
                with open(os.path.join(pack, "LICENSE.txt"), "wb") as handle:
                    handle.write(raw)
                record = {"kit_id": "infra.demo", "kit_version": "1.0.0",
                          "source": {"id": "catalog", "revision": "abc"}}
                with open(os.path.join(pack, "kit.materializations.json"), "w") as handle:
                    json.dump({"materializations": [record]}, handle)
                release = SimpleNamespace(root=pack, document={"component_inventory": [{
                    "ref": "demo", "scope": "external", "license": "MIT",
                    "license_evidence": "LICENSE.txt"}]})
                with patch.object(cb.kits_module, "source_release", return_value=release):
                    components, diagnostics = cb.pack_component_boundary(
                        pack, scenarios=(), kit_source_resolver=lambda *args: tmp)
                if raw == b"Synthetic terms":
                    self.assertEqual(diagnostics, [])
                    self.assertEqual(len(components), 1)
                    self.assertEqual(components[0].license_text, "Synthetic terms")
                else:
                    self.assertEqual(components, ())
                    self.assertEqual([(d.code, d.path) for d in diagnostics],
                                     [("license.evidence-unreadable", "kit.materializations.json[0]")])

    def test_pack_can_complete_bundled_npm_license(self):
        with tempfile.TemporaryDirectory() as tmp:
            pack = _techvault_with_associated_component(tmp, "techvault-publication-supply")
            supply_path = os.path.join(pack, "publication-supply.yaml")
            with open(supply_path) as handle:
                supply = yaml.safe_load(handle)
            row = supply["component_boundary"][0]
            row.update(ref="pkg:npm/zod@3.25.76", license="MIT",
                       license_evidence="https://example.org/v3/LICENSE")
            del row["digest"]
            with open(supply_path, "w") as handle:
                yaml.safe_dump(supply, handle)
            derived = digest_module.derive_pack_content_manifest(pack)
            with open(os.path.join(pack, "associated-artifacts.json"), "w") as handle:
                handle.write(derived.model_dump_json(indent=2))
            components, diagnostics = cb.pack_component_boundary(pack, scenarios=())
            self.assertEqual(diagnostics, [])
            self.assertEqual(len([c for c in components if c.ref == row["ref"]]), 1)

    def test_pack_license_evidence_is_read_safely(self):
        with tempfile.TemporaryDirectory() as tmp:
            pack = self._write_pack(tmp, _supply(component_boundary=[_component(
                scope="external", authority="author-declared-external", digest=None,
                license="LicenseRef-Test", license_evidence="LICENSE.txt")]))
            components, diagnostics = cb.pack_component_boundary(pack, scenarios=())
            self.assertIn("license.evidence-unreadable", _codes(diagnostics))
            foreign = os.path.join(tmp, "foreign")
            with open(foreign, "w") as handle:
                handle.write("Synthetic foreign text")
            text = os.path.join(pack, "LICENSE.txt")
            os.symlink(foreign, text)
            self.assertIn("license.evidence-unreadable", _codes(cb.pack_component_boundary(pack, scenarios=())[1]))
            os.unlink(text)
            with open(text, "w") as handle:
                handle.write("Synthetic grant.")
            components, diagnostics = cb.pack_component_boundary(pack, scenarios=())
            self.assertEqual(diagnostics, [])
            self.assertEqual(components[0].license_text, "Synthetic grant.")
            with open(foreign) as handle:
                self.assertEqual(handle.read(), "Synthetic foreign text")

    def test_a_malformed_module_lock_has_no_incumbents(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "sdl"))
            with open(os.path.join(tmp, "sdl", "raes.lock.json"), "w", encoding="utf-8") as fh:
                fh.write("{not json")
            self.assertIsNone(cb._load_lockfile(tmp))

    def _write_pack(self, tmp: str, supply: dict | None) -> str:
        pack = os.path.join(tmp, "demo")
        os.makedirs(pack)
        manifest = {"name": "demo", "version": "0.1.0"}
        if supply is not None:
            manifest["publication_supply"] = "publication-supply.yaml"
            with open(os.path.join(pack, "publication-supply.yaml"), "w",
                      encoding="utf-8") as fh:
                yaml.safe_dump(supply, fh)
        with open(os.path.join(pack, "pack.yaml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump(manifest, fh)
        return pack

    def test_pack_without_publication_supply_has_no_boundary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pack = self._write_pack(tmp, None)
            components, diagnostics = cb.pack_component_boundary(pack, scenarios=())
            self.assertEqual(components, ())
            self.assertEqual(diagnostics, [])

    def test_pack_with_valid_boundary_and_no_incumbents_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pack = self._write_pack(
                tmp, _supply(component_boundary=[
                    _component(scope="external",
                               authority="author-declared-external",
                               digest=None)
                ])
            )
            components, diagnostics = cb.pack_component_boundary(pack, scenarios=())
            self.assertEqual(diagnostics, [])
            self.assertEqual(len(components), 1)

    def test_materializations_without_resolver_report_unavailable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pack = self._write_pack(tmp, _supply())
            with open(os.path.join(pack, "kit.materializations.json"), "w",
                      encoding="utf-8") as fh:
                fh.write(yaml.safe_dump({
                    "schema_version": "environment-pack-kit-materializations/v1",
                    "materializations": [{
                        "kit_id": "infra.identity", "kit_version": "1.0.0",
                        "source": {"id": "first-party", "revision": "abc"},
                    }],
                }))
            components, diagnostics = cb.pack_component_boundary(pack, scenarios=())
            self.assertIn(
                "component-boundary.kit-source-unavailable", _codes(diagnostics)
            )

    def test_declared_associated_artifact_ref_must_exist_in_the_manifest(self) -> None:
        # The exact mechanism ADR 0037 leans on to stop an author claiming a
        # component maps to byte-identified content the pack does not contain.
        with tempfile.TemporaryDirectory() as tmp:
            pack = _techvault_with_associated_component(tmp, "ghost-not-in-manifest")
            _components, diagnostics = cb.pack_component_boundary(pack, scenarios=())
            self.assertIn("component-boundary.artifact-unknown", _codes(diagnostics))

    def test_declared_associated_artifact_ref_that_exists_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pack = _techvault_with_associated_component(tmp, "techvault-publication-supply")
            _components, diagnostics = cb.pack_component_boundary(pack, scenarios=())
            self.assertNotIn("component-boundary.artifact-unknown", _codes(diagnostics))


class LicenseEvidencePairTests(unittest.TestCase):
    def _merge(self, incumbent_license):
        base = dict(id="npm-1", scope="pinned", kind="language-package",
                    authority="associated-artifact", ref="pkg:npm/demo@1.0.0", version="1.0.0",
                    digest=None, provenance="lock", upstream_sbom=None, description="demo")
        incumbent = cb.Component(**base, license=incumbent_license,
                                 license_evidence="https://registry.example/demo-1.0.0.tgz")
        declared = cb.Component(**base, license="MIT AND LicenseRef-Demo",
                                license_evidence="licenses/demo.txt", license_text="demo terms")
        return cb.merge_components([incumbent], [declared])

    def test_supplied_license_keeps_its_own_evidence_and_text(self) -> None:
        (component,), diagnostics = self._merge(None)
        self.assertEqual(diagnostics, [])
        self.assertEqual(
            (component.license, component.license_evidence, component.license_text),
            ("MIT AND LicenseRef-Demo", "licenses/demo.txt", "demo terms"))

    def test_incumbent_license_is_not_replaced(self) -> None:
        (component,), diagnostics = self._merge("MIT")
        self.assertEqual(_codes(diagnostics), {"component-boundary.license-mismatch"})
        self.assertEqual(component.license, "MIT")
        self.assertEqual(component.license_evidence, "https://registry.example/demo-1.0.0.tgz")


class NpmArchiveTests(unittest.TestCase):
    def _archive(self, members, *, limits=None):
        with tempfile.TemporaryDirectory() as tmp:
            archive = os.path.join(tmp, "source.tar")
            with tarfile.open(archive, "w") as tar:
                for info, data in members:
                    info.size = len(data)
                    tar.addfile(info, io.BytesIO(data))
            _, root_fd = _pack_fs.open_root(tmp)
            try:
                return cb._npm_archive_components(root_fd, "source.tar", limits=limits)
            finally:
                os.close(root_fd)

    def _lock(self, packages):
        return json.dumps({"lockfileVersion": 3, "packages": {"": {"name": "root"}, **packages}}).encode()

    def test_npm_locks_include_dev_dependencies_and_skip_links(self):
        rows = self._archive([(tarfile.TarInfo("app/package-lock.json"), self._lock({
            "node_modules/@scope/dev": {"version": "2", "dev": True, "license": "MIT"},
            "node_modules/link": {"link": True, "resolved": "../local"},
            "node_modules/zod": {"version": "3", "license": "MIT", "resolved": "https://example.org/zod.tgz"}}))])
        self.assertEqual({c.ref for c in rows}, {"pkg:npm/%40scope/dev@2", "pkg:npm/zod@3"})
        self.assertTrue(all(c.scope == "pinned" and c.license == "MIT" for c in rows))
        self.assertEqual(next(c for c in rows if c.name == "zod").source_url, "https://example.org/zod.tgz")

    def test_npm_duplicate_uses_first_present_license(self):
        members = [(tarfile.TarInfo(f"app{i}/package-lock.json"), self._lock({
            "node_modules/zod": {"version": "3", **fields}}))
            for i, fields in enumerate(({}, {"license": "MIT"}, {"license": "GPL-2.0-only"}))]
        rows = self._archive(members)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].license, "MIT")

    def test_npm_component_ids_do_not_collide(self):
        rows = self._archive([(tarfile.TarInfo("package-lock.json"), self._lock({
            "node_modules/@x/a": {"version": "1", "license": "MIT"},
            "node_modules/40x-a": {"version": "1", "license": "MIT"}}))])
        self.assertEqual(len({c.id for c in rows}), 2)

    def test_npm_workspace_target_is_not_a_registry_dependency(self):
        rows = self._archive([(tarfile.TarInfo("package-lock.json"), self._lock({
            "../workspace": {"version": "1", "license": "MIT"},
            "node_modules/local": {"link": True, "resolved": "../workspace"},
            "node_modules/zod": {"version": "3", "license": "MIT"}}))])
        self.assertEqual([c.ref for c in rows], ["pkg:npm/zod@3"])

    def test_hostile_archive_becomes_opaque(self):
        good = (tarfile.TarInfo("package-lock.json"), self._lock({"node_modules/good": {"version": "1", "license": "MIT"}}))
        symlink = tarfile.TarInfo("link")
        symlink.type = tarfile.SYMTYPE
        hardlink = tarfile.TarInfo("hard")
        hardlink.type = tarfile.LNKTYPE
        special = tarfile.TarInfo("dev")
        special.type = tarfile.CHRTYPE
        cases = [([good, (symlink, b"")], None), ([good, (hardlink, b"")], None),
                 ([good, (special, b"")], None), ([good, (tarfile.TarInfo("../foreign"), b"x")], None),
                 ([good, good], None), ([good, (tarfile.TarInfo("nested.tar"), b"x")], None),
                 ([(tarfile.TarInfo("package-lock.json"), b"{")], None),
                 ([good], _pack_fs.ArchiveLimits(max_member_bytes=8)),
                 ([good], _pack_fs.ArchiveLimits(max_total_bytes=8)),
                 ([good], _pack_fs.ArchiveLimits(max_members=0))]
        for members, limits in cases:
            with self.subTest(members=[m.name for m, _ in members], limits=limits):
                rows = self._archive(members, limits=limits)
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0].scope, "opaque")
                self.assertIsNone(rows[0].license)


if __name__ == "__main__":
    unittest.main()
