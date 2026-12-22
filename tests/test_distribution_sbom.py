"""Runtime-only distribution SBOM command (ASP-0007 R2)."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.test_license_policy import write_wheel


class DistributionSbomTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.project = write_wheel(self.root, "raes-env-packs")
        self.wheels = self.root / "wheels"
        self.wheels.mkdir()
        self.dependency = write_wheel(self.wheels)
        self.pyproject = self.root / "pyproject.toml"
        self.pyproject.write_text('[project]\nname="raes-env-packs"\nversion="1.0"\nlicense="MIT"\n')
        self.output = self.root / "distribution.cdx.json"

    def _document(self, extra=()):
        return {"bomFormat": "CycloneDX", "specVersion": "1.6", "metadata": {"component": {
            "name": "raes-env-packs", "version": "1.0"}}, "components": [
            {"name": "raes-env-packs", "version": "1.0"}, {"name": "dependency", "version": "1.0"}, *extra]}

    def test_distribution_sbom_matches_runtime_closure(self):
        from tools import distribution_sbom
        document = self._document()
        distribution_sbom.finalize(document, self.project, [self.dependency], {"dependency": "MIT"})
        self.assertEqual({item["name"] for item in document["components"]}, {"dependency"})
        self.assertEqual(document["metadata"]["component"]["name"], "raes-env-packs")
        self.assertEqual(document["components"][0]["licenses"], [{"expression": "MIT"}])
        document["components"] = []
        with self.assertRaises(ValueError):
            distribution_sbom.finalize(document, self.project, [self.dependency], {"dependency": "MIT"})

    def test_distribution_sbom_excludes_tools(self):
        from tools import distribution_sbom
        for name in ("pip", "hatchling", "cyclonedx-bom"):
            document = self._document([{"name": name, "version": "1.0"}])
            with self.subTest(name=name), self.assertRaises(ValueError):
                distribution_sbom.finalize(document, self.project, [self.dependency], {"dependency": "MIT"})

    def test_clean_environment_command_is_offline_and_uses_separate_tool(self):
        from tools import distribution_sbom
        commands = []
        def run(command, **kwargs):
            commands.append(command)
            if "environment" in command:
                self.output.write_text(json.dumps(self._document()))
        with patch.object(distribution_sbom.subprocess, "run", side_effect=run):
            distribution_sbom.generate(self.project, [self.dependency], self.pyproject, self.output,
                {"dependency": "MIT"}, tool="/tools/cyclonedx-py", temporary_root=self.root)
        create, install, check, sbom = commands
        self.assertIn("--without-pip", create)
        self.assertIn("--no-index", install)
        self.assertIn("--no-deps", install)
        self.assertIn("--python", install)
        self.assertEqual(check[-1], "check")
        self.assertEqual(sbom[0], "/tools/cyclonedx-py")
        self.assertIn("--pyproject", sbom)
        self.assertEqual({item["name"] for item in json.loads(self.output.read_text())["components"]}, {"dependency"})

    def test_real_clean_environment_has_no_pip_or_tools(self):
        from tools import distribution_sbom
        # Only synthetic metadata wheels are installed; no supplied dependency is executed.
        tool = self.root / "synthetic-cyclonedx"
        tool.write_text(f'#!{sys.executable}\nimport json,sys,importlib.metadata as m\n'
            'from pathlib import Path\n'
            'target=Path(sys.argv[-1]).parent.parent\n'
            'site=next(target.glob("lib/python*/site-packages"))\n'
            'components=[{"name": d.metadata["Name"], "version": d.version} for d in m.distributions(path=[str(site)])]\n'
            'doc={"metadata":{"component":{"name":"raes-env-packs","version":"1.0"}},"components":components}\n'
            'Path(sys.argv[sys.argv.index("--output-file")+1]).write_text(json.dumps(doc))\n')
        tool.chmod(0o700)
        lock = self.root / "runtime.txt"
        lock.write_text("dependency==1.0 --hash=sha256:" + hashlib.sha256(self.dependency.read_bytes()).hexdigest())
        evidence = self.root / "evidence.yaml"
        evidence.write_text("schema_version: license-evidence/v1\nrecords: []\n")
        self.assertEqual(distribution_sbom.main(["--wheel", str(self.project), "--wheels", str(self.wheels),
            "--pyproject", str(self.pyproject), "--output", str(self.output), "--tool", str(tool),
            "--lock", str(lock), "--evidence", str(evidence), "--temporary-root", str(self.root)]), 0)
        self.assertEqual({c["name"] for c in json.loads(self.output.read_text())["components"]}, {"dependency"})


if __name__ == "__main__":
    unittest.main()
