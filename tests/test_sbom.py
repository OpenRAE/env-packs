"""Tests for per-pack CycloneDX SBOM generation (ADR 0037, ASP-0004)."""

from __future__ import annotations

import pathlib
import tempfile
import unittest
from unittest import mock

from raes_env_packs import sbom, validation, verify
from raes_env_packs.component_boundary import Component

_SET_DIGEST = "sha256:" + "a" * 64


def _component(**overrides) -> Component:
    base = {
        "id": "comp-image",
        "scope": "pinned",
        "kind": "container-image",
        "authority": "raes-artifact",
        "ref": "registry.example/app",
        "version": "1.2.3",
        "digest": "sha256:" + "b" * 64,
        "license": "Apache-2.0",
        "provenance": None,
        "upstream_sbom": None,
        "description": "app image",
    }
    base.update(overrides)
    return Component(**base)


def _generate(components) -> dict:
    return sbom.generate_sbom(
        pack_name="techvault",
        pack_version="0.1.0",
        set_digest=_SET_DIGEST,
        components=components,
    )


class GenerationTests(unittest.TestCase):
    def test_named_component_keeps_its_reference(self):
        entry = _generate([_component(name="Product")])["components"][0]
        self.assertEqual(entry["name"], "Product")
        self.assertIn({"name": "raes:component-ref", "value": "registry.example/app"},
                      entry["properties"])
        self.assertNotIn("purl", entry)

    def test_npm_component_has_a_purl(self):
        ref = "pkg:npm/%40scope/demo@1.2.3"
        entry = _generate([_component(name="@scope/demo", ref=ref)])["components"][0]
        self.assertEqual(entry.get("purl"), ref)
        self.assertIn({"name": "raes:component-ref", "value": ref}, entry["properties"])

    def test_sbom_license_encoding(self):
        for value in ("MIT", "GPL-2.0-only OR Apache-2.0", "LicenseRef-Commercial"):
            entry = _generate([_component(license=value)])["components"][0]
            self.assertEqual(entry["licenses"], [{"expression": value}])
        props = {p["name"]: p["value"] for p in _generate([_component()])["components"][0]["properties"]}
        self.assertEqual(props["raes:license-permissive"], "true")
        self.assertEqual(_generate([])["metadata"]["properties"],
                         [{"name": "raes:license-list", "value": "blue-oak-council/16"}])

    def test_legacy_kit_license_is_noassertion(self):
        entry = _generate([_component(license=None, authority="kit")])["components"][0]
        self.assertEqual(entry["licenses"], [{"license": {"name": "NOASSERTION"}}])
        self.assertNotIn("raes:license-permissive", {p["name"] for p in entry["properties"]})

    def test_pack_free_text_license_is_preserved_as_noassertion(self):
        entry = _generate([_component(license="a historical free text grant")])["components"][0]
        self.assertEqual(entry["licenses"], [{"license": {"name": "NOASSERTION"}}])
        self.assertIn({"name": "raes:component-license-declared", "value": "a historical free text grant"}, entry["properties"])

    def test_sbom_license_evidence_and_source(self):
        entry = _generate([_component(name="Product", license="LicenseRef-Commercial",
            license_evidence="LICENSE.txt", license_text="Synthetic grant.",
            source_url="https://example.org/v1", upstream_sbom="upstream")])["components"][0]
        self.assertEqual(entry["name"], "Product")
        self.assertEqual(entry["evidence"]["licenses"], [{"license": {
            "name": "LicenseRef-Commercial", "text": {"content": "Synthetic grant.", "contentType": "text/plain"}}}])
        self.assertIn({"type": "distribution", "url": "https://example.org/v1", "comment": "source"}, entry["externalReferences"])
        self.assertIn({"type": "bom", "url": "raes-associated-artifact:upstream"}, entry["externalReferences"])
        entry = _generate([_component(license_evidence="https://example.org/v1/LICENSE")])["components"][0]
        self.assertIn({"type": "license", "url": "https://example.org/v1/LICENSE"}, entry["externalReferences"])

    def test_document_has_cyclonedx_shape(self) -> None:
        doc = _generate([_component()])
        self.assertEqual(doc["bomFormat"], "CycloneDX")
        self.assertEqual(doc["specVersion"], "1.5")
        self.assertTrue(doc["serialNumber"].startswith("urn:uuid:"))
        self.assertEqual(doc["metadata"]["component"]["name"], "techvault")
        self.assertEqual(doc["metadata"]["component"]["version"], "0.1.0")

    def test_subject_is_bound_to_the_set_digest(self) -> None:
        props = {
            item["name"]: item["value"]
            for item in _generate([])["metadata"]["component"]["properties"]
        }
        self.assertEqual(
            props["raes:associated-artifact-set-digest"], _SET_DIGEST
        )
        self.assertEqual(props["raes:digest-domain"], "raes-associated-artifact-set")

    def test_rejects_non_canonical_set_digest(self) -> None:
        with self.assertRaises(ValueError):
            sbom.generate_sbom(
                pack_name="p", pack_version="1", set_digest="deadbeef", components=[]
            )

    def test_component_mapping(self) -> None:
        entry = _generate([_component()])["components"][0]
        self.assertEqual(entry["type"], "container")
        self.assertEqual(entry["scope"], "required")
        self.assertEqual(entry["version"], "1.2.3")
        self.assertEqual(entry["hashes"], [{"alg": "SHA-256", "content": "b" * 64}])
        self.assertEqual(entry["licenses"], [{"expression": "Apache-2.0"}])

    def test_external_component_is_optional_and_hashless(self) -> None:
        entry = _generate([
            _component(scope="external", authority="author-declared-external", digest=None)
        ])["components"][0]
        self.assertEqual(entry["scope"], "optional")
        self.assertNotIn("hashes", entry)

    def test_upstream_sbom_is_referenced_not_flattened(self) -> None:
        entry = _generate([_component(upstream_sbom="techvault-upstream-cdx")])["components"][0]
        refs = entry["externalReferences"]
        self.assertEqual(refs[0]["type"], "bom")
        self.assertIn("techvault-upstream-cdx", refs[0]["url"])

    def test_output_is_deterministic(self) -> None:
        a = sbom.sbom_bytes(_generate([_component()]))
        b = sbom.sbom_bytes(_generate([_component()]))
        self.assertEqual(a, b)

    def test_digest_is_canonical_sha256(self) -> None:
        digest = sbom.sbom_digest(_generate([_component()]))
        self.assertRegex(digest, r"^sha256:[0-9a-f]{64}$")

    def test_timestamp_is_omitted_by_default(self) -> None:
        self.assertNotIn("timestamp", _generate([])["metadata"])


class ValidationTests(unittest.TestCase):
    def _validate(self, doc, **overrides) -> list:
        kwargs = {
            "expected_name": "techvault",
            "expected_version": "0.1.0",
            "expected_set_digest": _SET_DIGEST,
            "expected_component_refs": frozenset({"comp-image"}),
        }
        kwargs.update(overrides)
        return sbom.validate_sbom_document(doc, **kwargs)

    def test_generated_document_passes_its_own_gate(self) -> None:
        self.assertEqual(self._validate(_generate([_component()])), [])

    def test_subject_mismatch_is_flagged(self) -> None:
        codes = {d.code for d in self._validate(_generate([_component()]), expected_name="other")}
        self.assertIn("sbom.subject-mismatch", codes)

    def test_subject_digest_mismatch_is_flagged(self) -> None:
        codes = {
            d.code
            for d in self._validate(
                _generate([_component()]), expected_set_digest="sha256:" + "c" * 64
            )
        }
        self.assertIn("sbom.subject-digest-mismatch", codes)

    def test_missing_component_coverage_is_flagged(self) -> None:
        codes = {
            d.code
            for d in self._validate(
                _generate([]), expected_component_refs=frozenset({"comp-image"})
            )
        }
        self.assertIn("sbom.coverage-missing", codes)

    def test_non_cyclonedx_document_is_rejected(self) -> None:
        codes = {d.code for d in self._validate({"bomFormat": "SPDX", "specVersion": "2.3"})}
        self.assertIn("sbom.format", codes)


class SizeLimitTests(unittest.TestCase):
    """The publisher and the verifier apply the same SBOM limits."""

    def _codes(self, document) -> set[str]:
        refs = frozenset(c["bom-ref"] for c in document["components"])
        return {d.code for d in sbom.validate_sbom_document(
            document, expected_name="techvault", expected_version="0.1.0",
            expected_set_digest=_SET_DIGEST, expected_component_refs=refs)}

    def test_published_sbom_above_the_metadata_limits_is_readable(self) -> None:
        rows = [_component(id=f"c{i}", ref=f"registry.example/app{i}") for i in range(600)]
        document = _generate(rows + [_component(
            id="text", ref="text", license_evidence="licenses/a.txt",
            license_text="a" * validation.PackValidationLimits().max_metadata_bytes)])
        with self.assertRaises(ValueError):
            validation._check_json_shape(document, validation.PackValidationLimits())
        self.assertEqual(self._codes(document), set())
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            (root / "a.cdx.json").write_bytes(sbom.sbom_bytes(document))
            (root / "release.yaml").write_text("evidence:\n  sbom:\n    path: a.cdx.json\n")
            self.assertEqual(verify.load_release_evidence(root)[1], document)

    def test_sbom_above_its_own_limits_is_not_published_or_read(self) -> None:
        document = _generate([_component()])
        for field, value in (("max_metadata_bytes", 100), ("max_yaml_nodes", 10)):
            limits = validation.PackValidationLimits(**{field: value})
            with self.subTest(field=field), mock.patch.object(sbom, "SBOM_LIMITS", limits):
                self.assertEqual(self._codes(document), {"sbom.limit-exceeded"})
                with tempfile.TemporaryDirectory() as directory:
                    root = pathlib.Path(directory)
                    (root / "a.cdx.json").write_bytes(sbom.sbom_bytes(document))
                    (root / "release.yaml").write_text("evidence:\n  sbom:\n    path: a.cdx.json\n")
                    self.assertIsNone(verify.load_release_evidence(root)[1])



if __name__ == "__main__":
    unittest.main()
