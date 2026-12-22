"""First-party content policy through its real command (ASP-0007 R1)."""

from __future__ import annotations

import hashlib
import io
import json
import os
import tarfile
import zipfile
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import yaml
from raes_contracts.associated_artifacts import associated_artifact_set_digest
from raes_contracts.contracts import AssociatedArtifactManifestModel

from tests.test_kits import _write_synthetic_kit


def _rebind_kit(root: Path) -> None:
    path = root / "associated-artifacts.json"
    document = json.loads(path.read_text())
    raw = (root / "kit.yaml").read_bytes()
    document["artifacts"]["kit-manifest"].update(
        checksum={"algorithm": "sha256", "value": hashlib.sha256(raw).hexdigest()},
        size_bytes=len(raw))
    manifest = AssociatedArtifactManifestModel.model_validate(document)
    manifest = manifest.model_copy(update={"set_digest": associated_artifact_set_digest(manifest)})
    path.write_text(manifest.model_dump_json(indent=2))


class ContentPolicyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        (self.repo / "kits").mkdir()
        (self.repo / "packs").mkdir()

    def _row(self, **overrides):
        row = dict(id="product", scope="external", kind="language-package",
                   authority="author-declared-external", ref="product", name="Product",
                   license="GPL-2.0-only", license_evidence="https://example.org/v1/LICENSE",
                   description="Synthetic product")
        row.update(overrides)
        return row

    def _pack(self, rows, runtime=None):
        root = self.repo / "packs" / "demo"
        (root / "sdl").mkdir(parents=True, exist_ok=True)
        (root / "docs").mkdir(exist_ok=True)
        ledger = Path(__file__).parents[1] / "src/raes_env_packs/resources/template/docs/provenance-ledger.yaml"
        (root / "docs/provenance-ledger.yaml").write_text(ledger.read_text().replace("<name>", "demo"))
        (root / "pack.yaml").write_text(yaml.safe_dump(dict(name="demo", title="Demo", version="1.0.0",
            publication_supply="publication-supply.yaml", provenance_ledger="docs/provenance-ledger.yaml")))
        (root / "publication-supply.yaml").write_text(yaml.safe_dump(dict(
            schema_version="environment-pack-publication-supply/v1", component_boundary=rows)))
        (root / "sdl" / "demo.sdl.yaml").write_text(yaml.safe_dump(dict(
            name="demo", version="1.0.0", nodes={"host": {"type": "compute", "os": "linux",
                "runtime": runtime or {}}})))
        return root

    def _kit(self, version="1.0.0", **fields):
        root = _write_synthetic_kit(self.repo / "kits" / "infra.example" / version,
                                    kit_id="infra.example", kit_version=version)
        self._kit_fields(root, **fields)
        return root

    def _kit_fields(self, root, **fields):
        document = yaml.safe_load((root / "kit.yaml").read_text())
        for row in document["component_inventory"]:
            row.update(license="GPL-2.0-only", license_evidence="https://example.org/v1/LICENSE")
            row.update(fields)
            for key, value in list(row.items()):
                if value is None:
                    del row[key]
        (root / "kit.yaml").write_text(yaml.safe_dump(document))
        _rebind_kit(root)

    def _run(self):
        from tools import check_licenses
        output = io.StringIO()
        with redirect_stdout(output):
            code = check_licenses.main(["content", "--repo", str(self.repo)])
        return code, output.getvalue()

    def test_content_rejects_missing_invalid_and_noassertion(self):
        kit = self._kit()
        for value, expected in ((None, "license.missing"), ("not a license", "license.expression-invalid"),
                                ("NOASSERTION", "license.noassertion")):
            with self.subTest(value=value):
                row = self._row(license=value)
                if value is None:
                    del row["license"]
                self._pack([row])
                self._kit_fields(kit, license=value)
                code, output = self._run()
                self.assertEqual(code, 1)
                self.assertIn(expected, output)
                self.assertIn("infra.example", output)
                self.assertIn("/nodes/web/source", output)
                self.assertIn("demo", output)
                self.assertIn("product", output)

    def test_content_accepts_declared_copyleft_and_proprietary(self):
        self._kit()
        root = self._pack([self._row(), self._row(id="commercial", ref="commercial",
            license="LicenseRef-Commercial", license_evidence="LICENSE.txt")])
        (root / "LICENSE.txt").write_text("Synthetic proprietary grant.")
        self.assertEqual(self._run()[0], 0)

    def test_content_requires_license_evidence(self):
        kit = self._kit(license_evidence=None)
        row = self._row()
        del row["license_evidence"]
        self._pack([row])
        code, output = self._run()
        self.assertEqual(code, 1)
        self.assertIn("license.evidence-required", output)
        self._kit_fields(kit)
        self._pack([self._row()])
        self.assertEqual(self._run()[0], 0)

    def test_sdl_inventory_component_requires_row(self):
        inventories = (
            {"packages": [{"manager": "apt", "name": "unlisted", "version": "*"}]},
            {"software_components": [{"component_id": "unlisted", "name": "Unlisted product",
                                        "component_type": "application", "presence": "required"}]},
            {"orchestration_authorities": [{"orchestration_authority_id": "orchestrator",
                "engine": "docker", "scope": {"environment_name": "Demo"},
                "spawn_templates": [{"template_id": "worker", "image_ref": "example.org/unlisted:1"}]}]},
        )
        for runtime in inventories:
            with self.subTest(inventory=next(iter(runtime))):
                self._pack([self._row()], runtime)
                code, output = self._run()
                self.assertEqual(code, 1)
                self.assertIn("license.sdl-component-unmapped", output)
                self._pack([self._row(ref="unlisted", name="Unlisted product"),
                            self._row(id="worker", ref="example.org/unlisted:1")], runtime)
                self.assertEqual(self._run()[0], 0)

    def test_content_checks_newest_kit_only(self):
        self._kit("1.9.0", license="not a license")
        self._kit("1.10.0")
        self.assertEqual(self._run()[0], 0)
        newest = self.repo / "kits" / "infra.example" / "1.10.0"
        self._kit_fields(newest, license="NOASSERTION")
        self.assertEqual(self._run()[0], 1)

    def test_spawn_image_requires_exact_ref(self):
        runtime = {"orchestration_authorities": [{"orchestration_authority_id": "orchestrator",
            "engine": "docker", "scope": {"environment_name": "Demo"},
            "spawn_templates": [{"template_id": "worker", "image_ref": "example.org/app:V1"}]}]}
        self._pack([self._row(ref="example.org/app:v1")], runtime)
        code, output = self._run()
        self.assertEqual(code, 1)
        self.assertIn("license.sdl-component-unmapped", output)
        self._pack([self._row(ref="example.org/app:V1")], runtime)
        self.assertEqual(self._run()[0], 0)

    def test_license_diagnostics_do_not_echo_payloads(self):
        sentinel = "ghp_SYNTHETIC_NOT_A_CREDENTIAL_1234567890"
        self._pack([self._row(license=sentinel, description=sentinel,
                              license_evidence=f"https://user:{sentinel}@example.org/LICENSE")])
        kit = self._kit(license=sentinel)
        code, output = self._run()
        self.assertEqual(code, 1)
        self.assertNotIn(sentinel, output)
        self.assertIn("license.", output)
        self._kit_fields(kit)
        self._pack([self._row()])
        self.assertEqual(self._run()[0], 0)


def write_wheel(root, name="dependency", version="1.0", license="MIT", files=None, requires=()):
    path = root / f"{name.replace('-', '_')}-{version}-py3-none-any.whl"
    info = f"{name.replace('-', '_')}-{version}.dist-info"
    metadata = f"Metadata-Version: 2.4\nName: {name}\nVersion: {version}\n"
    if license is not None:
        metadata += f"License-Expression: {license}\n"
    metadata += "".join(f"Requires-Dist: {item}\n" for item in requires)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(f"{info}/METADATA", metadata)
        archive.writestr(f"{info}/WHEEL", "Wheel-Version: 1.0\nGenerator: fixture\nRoot-Is-Purelib: true\nTag: py3-none-any\n")
        archive.writestr(f"{info}/RECORD", "")
        archive.writestr(f"{info}/licenses/LICENSE", "Synthetic MIT license notice")
        for member, value in (files or {}).items():
            archive.writestr(member, value)
    return path


class DistributionPolicyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.wheels = self.root / "wheels"
        self.wheels.mkdir()
        self.project = write_wheel(self.root, "raes-env-packs", requires=["dependency==1.0"])
        self.dep = write_wheel(self.wheels)
        self.evidence = self.root / "evidence.yaml"
        self.lock = self.root / "runtime.txt"
        self.sdist = self.root / "raes_env_packs-1.0.tar.gz"
        with tarfile.open(self.sdist, "w:gz") as archive:
            for name, value in {"PKG-INFO": "Metadata-Version: 2.4\nName: raes-env-packs\nVersion: 1.0\nLicense-Expression: MIT\n", "LICENSE": "Synthetic MIT license notice"}.items():
                raw = value.encode()
                member = tarfile.TarInfo(f"raes_env_packs-1.0/{name}")
                member.size = len(raw)
                archive.addfile(member, io.BytesIO(raw))
        self._records([])

    def _records(self, records):
        self.evidence.write_text(yaml.safe_dump(dict(schema_version="license-evidence/v1", records=records)))

    def _record(self, path=None, **changes):
        path = path or self.dep
        record = dict(name="dependency", version="1.0", sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                      license="MIT", evidence_url="https://example.org/v1.0/LICENSE", review="Examined synthetic release license.")
        record.update(changes)
        return record

    def _run(self):
        from tools import check_licenses
        lines = []
        for path in sorted(self.wheels.glob("*.whl")):
            name, version = path.name.split("-")[:2]
            lines.append(f"{name}=={version} --hash=sha256:{hashlib.sha256(path.read_bytes()).hexdigest()}")
        self.lock.write_text("\n".join(lines))
        output = io.StringIO()
        with redirect_stdout(output):
            code = check_licenses.main(["distribution", "--wheel", str(self.project), "--sdist", str(self.sdist),
                "--wheels", str(self.wheels), "--lock", str(self.lock), "--evidence", str(self.evidence),
                "--repo", str(self.root)])
        return code, output.getvalue()

    def test_project_license_must_be_permissive(self):
        self.project = write_wheel(self.root, "raes-env-packs", license="LGPL-3.0-only")
        self.assertEqual(self._run()[0], 1)

    def test_direct_lgpl_rejected(self):
        write_wheel(self.wheels, license="LGPL-3.0-only")
        self.assertEqual(self._run()[0], 1)

    def test_transitive_lgpl_rejected(self):
        write_wheel(self.wheels, requires=["transitive==1.0"])
        write_wheel(self.wheels, "transitive", license="LGPL-2.1-only")
        self.assertEqual(self._run()[0], 1)

    def test_nested_lgpl_rejected(self):
        write_wheel(self.wheels, files={"dependency-1.0.dist-info/sboms/bom.json": json.dumps({
            "bomFormat": "CycloneDX", "components": [{"name": "nested", "version": "1", "licenses": [{"expression": "LGPL-3.0-only"}]}]})})
        self.assertEqual(self._run()[0], 1)

    def test_unknown_license_rejected(self):
        for value in (None, "NOASSERTION", "BSD License", "ghp_SYNTHETIC_SECRET"):
            with self.subTest(value=value):
                write_wheel(self.wheels, license=value)
                code, output = self._run()
                self.assertEqual(code, 1)
                self.assertNotIn("ghp_SYNTHETIC_SECRET", output)

    def test_evidence_requires_exact_name_version_and_digest(self):
        write_wheel(self.wheels, license=None)
        for field, value in (("name", "other"), ("version", "2.0"), ("sha256", "0" * 64)):
            self._records([self._record(**{field: value})])
            self.assertEqual(self._run()[0], 1)
        self._records([self._record()])
        self.assertEqual(self._run()[0], 0)

    def test_unused_evidence_record_rejected(self):
        self._records([self._record(name="foreign")])
        self.assertEqual(self._run()[0], 1)

    def test_native_and_nested_contents_require_evidence(self):
        for member in ("dependency/native.so", "dependency.libs/libexample.so.1", "dependency/data.zip"):
            with self.subTest(member=member):
                write_wheel(self.wheels, files={member: b"synthetic"})
                self._records([])
                self.assertEqual(self._run()[0], 1)
                self._records([self._record(components=[])])
                self.assertEqual(self._run()[0], 0)
                self._records([self._record(components=[dict(name="native", version=None,
                    license="LGPL-3.0-only", evidence_url="https://example.org/v1/LICENSE")])])
                self.assertEqual(self._run()[0], 1)

    def test_reviewed_missing_embedded_license_is_applied(self):
        write_wheel(self.wheels, files={"dependency-1.0.dist-info/sboms/bom.json": json.dumps({
            "bomFormat": "CycloneDX", "components": [{"name": "nested", "version": "1"}]})})
        self.assertEqual(self._run()[0], 1)
        self._records([self._record(components=[dict(name="nested", version="1", license="MIT",
            evidence_url="https://example.org/v1/LICENSE")])])
        self.assertEqual(self._run()[0], 0)

    def test_safe_wheel_members_and_hashes(self):
        from tools import check_licenses
        write_wheel(self.wheels, files={"../outside": "synthetic"})
        self.assertEqual(self._run()[0], 1)
        write_wheel(self.wheels)
        self._run()
        self.lock.write_text("dependency==1.0 --hash=sha256:" + "0" * 64)
        with self.assertRaises(ValueError):
            check_licenses.locked_wheels(self.wheels, self.lock)

    def test_embedded_child_needs_its_own_license_evidence(self):
        write_wheel(self.wheels, files={"dependency-1.0.dist-info/sboms/bom.json": json.dumps({
            "bomFormat": "CycloneDX", "components": [{"name": "parent", "version": "1",
                "licenses": [{"expression": "MIT"}], "components": [{"name": "child", "version": "1"}]}]})})
        self.assertEqual(self._run()[0], 1)
        self._records([self._record(components=[dict(name="child", version="1", license="MIT",
            evidence_url="https://example.org/v1/LICENSE")])])
        self.assertEqual(self._run()[0], 0)

    def test_embedded_sbom_covers_libs(self):
        write_wheel(self.wheels, files={"dependency.libs/libexample.so": b"synthetic",
            "dependency-1.0.dist-info/sboms/auditwheel.json": json.dumps({"bomFormat": "CycloneDX",
                "components": [{"name": "example", "version": "1", "licenses": [{"expression": "MIT"}]}]})})
        self.assertEqual(self._run()[0], 0)

    def test_native_and_archive_magic_require_evidence_without_suffix(self):
        for payload in (b"\x7fELFsynthetic", b"PK\x03\x04synthetic", b"\x1f\x8bsynthetic"):
            with self.subTest(payload=payload):
                write_wheel(self.wheels, files={"dependency/opaque.data": payload})
                self._records([])
                self.assertEqual(self._run()[0], 1)
                self._records([self._record(components=[])])
                self.assertEqual(self._run()[0], 0)

    def test_evidence_cannot_override_valid_nonpermissive_metadata(self):
        write_wheel(self.wheels, license="LGPL-3.0-only")
        self._records([self._record()])
        self.assertEqual(self._run()[0], 1)

    def test_evidence_url_requires_pinned_revision(self):
        write_wheel(self.wheels, license=None)
        for url in ("https://example.org/main/LICENSE", "https://example.org/master/LICENSE",
                    "https://user:password@example.org/v1/LICENSE", "https://example.org/LICENSE"):
            self._records([self._record(evidence_url=url)])
            self.assertEqual(self._run()[0], 1)

    def test_bundled_notice_must_match_source(self):
        (self.root / "LICENSE").write_text("Different authored legal notice")
        (self.root / "pyproject.toml").write_text('[project]\nlicense="MIT"\n')
        self.assertEqual(self._run()[0], 1)

    def test_locked_runtime_closure_passes(self):
        directory = os.environ.get("RAES_LICENSE_WHEELS")
        if not directory:
            self.skipTest("set RAES_LICENSE_WHEELS to the hash-checked CPython 3.14 Linux x86-64 wheel directory (CI licenses job)")
        from tools import check_licenses
        repo = Path(__file__).resolve().parents[1]
        failures, _ = check_licenses.check_runtime(Path(directory), repo / "requirements/runtime.txt",
                                                   repo / "requirements/license-evidence.yaml")
        self.assertEqual(failures, [])


if __name__ == "__main__":
    unittest.main()
