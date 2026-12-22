"""Component license contracts and the pinned permissive calculation (ASP-0007)."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import yaml

from raes_env_packs import kits, licensing
from tests.test_kits import _write_synthetic_kit


class LicensingTests(unittest.TestCase):
    def test_component_license_expression_validation(self):
        self.assertEqual(licensing.canonical_expression("mit AND (bsd-2-clause OR GPL-2.0-only)"),
                         "MIT AND (BSD-2-Clause OR GPL-2.0-only)")
        for value in ("", "made-up", "MIT OR", "MIT; print(1)", "(MIT", "NONE"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                licensing.canonical_expression(value)

    def test_noassertion_is_explicit_and_not_permissive(self):
        self.assertEqual(licensing.canonical_expression("NOASSERTION"), "NOASSERTION")
        self.assertFalse(licensing.is_permissive("NOASSERTION"))

    def test_expression_category(self):
        cases = {"MIT": True, "GPL-2.0-only": False, "MIT OR GPL-2.0-only": True,
                 "MIT AND GPL-2.0-only": False, "LicenseRef-Commercial": False,
                 "GPL-2.0-only WITH Linux-syscall-note": False,
                 "Apache-2.0 WITH LLVM-exception": True,
                 "(MIT OR GPL-2.0-only) AND BSD-2-Clause": True,
                 "MIT OR (GPL-2.0-only AND LicenseRef-X)": True}
        for expression, expected in cases.items():
            with self.subTest(expression=expression):
                self.assertEqual(licensing.is_permissive(expression), expected)

    def test_blue_oak_bytes_and_ratings(self):
        raw = licensing.LIST_PATH.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         "297781e229eb912a48ace40e4643cda6b3f683ac0e3124fa998d35891e63f1c4")
        document = json.loads(raw)
        self.assertEqual(str(document["version"]), "16")
        for rating in document["ratings"]:
            for entry in rating["licenses"]:
                with self.subTest(license=entry["id"]):
                    self.assertEqual(licensing.is_permissive(entry["id"]),
                                     rating["name"] != "Lead")

    def test_licenseref_requires_bundled_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            row = {"license": "LicenseRef-Commercial"}
            self.assertIn("license.text-required", licensing.validate_declaration(row, root=root))
            row["license_evidence"] = "https://example.org/v1/LICENSE"
            self.assertIn("license.text-required", licensing.validate_declaration(row, root=root))
            row["license_evidence"] = "LICENSE.txt"
            self.assertIn("license.evidence-unreadable", licensing.validate_declaration(row, root=root))
            (root / "LICENSE.txt").write_text("Synthetic license grant.\n")
            self.assertEqual(licensing.validate_declaration(row, root=root), [])
            (root / "LICENSE.txt").unlink()
            (root / "LICENSE.txt").symlink_to(root.parent / "foreign")
            self.assertIn("license.evidence-unreadable", licensing.validate_declaration(row, root=root))

    def test_non_string_values_and_blank_text_are_rejected(self):
        self.assertEqual(licensing.validate_declaration({"license": 7}), ["license.expression-invalid"])
        self.assertEqual(licensing.validate_declaration({"license_evidence": ""}), ["license.evidence-invalid"])
        self.assertEqual(licensing.validate_declaration({"source_url": 7}), ["license.source-invalid"])
        self.assertFalse(licensing.is_https_url("https://[broken"))
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "LICENSE.txt").write_text(" \n")
            self.assertEqual(licensing.validate_declaration(
                {"license": "MIT", "license_evidence": "LICENSE.txt"}, root=tmp),
                ["license.evidence-unreadable"])

    def test_lowercase_licenseref_requires_text(self):
        self.assertIn("license.text-required", licensing.validate_declaration(
            {"license": "licenseref-Commercial"}))

    def test_component_evidence_and_source_validation(self):
        for field in ("license_evidence", "source_url"):
            for value in ("https://user:password@example.org/LICENSE", "http://example.org/x",
                          "file:///tmp/x", "https://example.org/\nsecret"):
                with self.subTest(field=field, value=value):
                    self.assertTrue(licensing.validate_declaration({"license": "MIT", field: value}))
        for path in ("../foreign", "/tmp/foreign", "a/../LICENSE", "a\\LICENSE", "--flag"):
            with self.subTest(path=path):
                self.assertTrue(licensing.validate_declaration({"license": "MIT", "license_evidence": path}))
        self.assertEqual(licensing.validate_declaration({"license": "MIT",
            "license_evidence": "https://example.org/v1/LICENSE",
            "source_url": "https://example.org/v1/src"}), [])


class KitLicenseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = _write_synthetic_kit(Path(self.tmp.name) / "kit")
        self.document = yaml.safe_load((self.root / "kit.yaml").read_text())

    def test_component_license_expression_validation(self):
        row = self.document["component_inventory"][0]
        row.update(name="Example", version="1", license="GPL-2.0-only",
                   license_evidence="https://example.org/v1/LICENSE",
                   source_url="https://example.org/v1")
        self.assertEqual(kits.validate_kit_document(self.document), [])
        row["license"] = "not an SPDX expression"
        self.assertTrue(any("license.expression-invalid" in code
                            for code in kits.validate_kit_document(self.document)))

    def test_author_category_is_rejected(self):
        self.document["component_inventory"][0]["permissive"] = True
        self.assertTrue(kits.validate_kit_document(self.document))

    def test_kit_file_license_does_not_supply_component_license(self):
        self.assertEqual(kits.validate_kit_document(self.document), [])
        row = self.document["component_inventory"][0]
        row["license"] = "invalid"
        self.assertTrue(kits.validate_kit_document(self.document))
        schema = yaml.safe_load((Path(kits.__file__).with_name("resources") / "schemas/kit.schema.yaml").read_text())
        self.assertIn("kit files only", schema["properties"]["license"]["description"])

    def test_missing_or_blank_bundled_evidence_stops_the_kit_load(self):
        self.document["component_inventory"][0].update(
            name="Example", version="1", license="LicenseRef-Example",
            license_evidence="licenses/example.txt")
        (self.root / "kit.yaml").write_text(yaml.safe_dump(self.document, sort_keys=False))
        with self.assertRaisesRegex(kits.KitError, "license evidence could not be read"):
            kits.load_kit_release(self.root)
        (self.root / "licenses").mkdir()
        (self.root / "licenses/example.txt").write_text(" \n")
        with self.assertRaisesRegex(kits.KitError, "license evidence could not be read"):
            kits.load_kit_release(self.root)
