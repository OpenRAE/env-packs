"""Source packs carry a placeholder; the release build writes the version (ADR 0048)."""

from __future__ import annotations

import contextlib
import io
import json
import pathlib
import shutil
import tempfile
import unittest

import yaml

from raes_env_packs import validate_pack
from raes_env_packs.digest import validate_pack_content_manifest
from tools import sync_pack_versions as sync


_ROOT = pathlib.Path(__file__).resolve().parents[1]
_PACKS = sorted(path.parent for path in (_ROOT / "packs").glob("*/pack.yaml"))
_WORKFLOW = _ROOT / ".github" / "workflows" / "release-please.yml"
_PLACEHOLDER = "0.0.0"


_versions = sync.declared_versions


class PackVersionTests(unittest.TestCase):
    def test_every_source_pack_carries_the_placeholder_version(self) -> None:
        self.assertTrue(_PACKS)
        for pack in _PACKS:
            for location, declared in _versions(pack).items():
                with self.subTest(pack=pack.name, location=location):
                    self.assertEqual(declared, _PLACEHOLDER)

    def test_sync_changes_only_version_scalars_and_keeps_the_pack_valid(self) -> None:
        source = _ROOT / "packs" / "techvault"
        with tempfile.TemporaryDirectory() as directory:
            pack = pathlib.Path(directory) / "techvault"
            shutil.copytree(source, pack, ignore=shutil.ignore_patterns("__pycache__"))

            self.assertTrue(sync.sync_pack(pack, "99.0.0"))

            self.assertEqual(set(_versions(pack).values()), {"99.0.0"})
            result = validate_pack(pack)
            self.assertTrue(result.ok, result.errors)
            validate_pack_content_manifest(pack)
            for name in ("pack.yaml", "pack.compatibility.yaml", "sdl/techvault.sdl.yaml"):
                with self.subTest(file=name):
                    before = (source / name).read_text(encoding="utf-8").splitlines()
                    after = (pack / name).read_text(encoding="utf-8").splitlines()
                    self.assertEqual(len(before), len(after))
                    changed = [new for old, new in zip(before, after) if old != new]
                    self.assertTrue(changed)
                    for line in changed:
                        self.assertRegex(line, r"^\s*version: 99\.0\.0$")
            self.assertFalse(sync.sync_pack(pack, "99.0.0"))

    def test_declarations_do_not_copy_a_version_that_the_sync_tool_owns(self) -> None:
        for pack in _PACKS:
            manifest = json.loads((pack / "associated-artifacts.json").read_text(encoding="utf-8"))
            (sdl_path,) = sorted((pack / "sdl").glob("*.sdl.yaml"))
            content = yaml.safe_load(sdl_path.read_text(encoding="utf-8")).get("content") or {}
            owned = set()
            for item in content.values():
                source = item.get("source") if isinstance(item, dict) else None
                if not isinstance(source, dict):
                    continue
                exact = (source.get("artifact_requirement") or {}).get("exact_artifact") or {}
                if exact.get("artifact_id") in manifest["artifacts"]:
                    owned.add(source["name"])
            supply = yaml.safe_load((pack / "publication-supply.yaml").read_text(encoding="utf-8"))
            for row in supply["component_boundary"]:
                if row["ref"] in owned:
                    with self.subTest(pack=pack.name, ref=row["ref"]):
                        self.assertNotIn("version", row)

    def test_scalar_replacement_keeps_quoting_and_rejects_a_missing_path(self) -> None:
        text = "a:\n  version: '1.0.0'  # pinned\nb: 2\n"
        self.assertEqual(
            sync.set_yaml_scalars(text, [("a", "version")], "2.0.0"),
            "a:\n  version: '2.0.0'  # pinned\nb: 2\n",
        )
        with self.assertRaisesRegex(ValueError, "missing or duplicated"):
            sync.set_yaml_scalars(text, [("a", "absent")], "2.0.0")

    def test_check_reports_a_stale_pack_and_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            shutil.copy(_ROOT / "pyproject.toml", root / "pyproject.toml")
            pack = root / "packs" / "techvault"
            shutil.copytree(
                _ROOT / "packs" / "techvault",
                pack,
                ignore=shutil.ignore_patterns("__pycache__"),
            )
            sync.sync_pack(pack, "0.0.1")
            before = {path: path.read_bytes() for path in pack.rglob("*") if path.is_file()}

            mismatches = sync.check(root)

            self.assertTrue(mismatches)
            for mismatch in mismatches:
                self.assertIn("is 0.0.1, not ", mismatch)
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(sync.main(["--check"], root), 1)
            after = {path: path.read_bytes() for path in pack.rglob("*") if path.is_file()}
            self.assertEqual(before, after)

            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(sync.main([], root), 0)
            self.assertEqual(sync.main(["--check"], root), 0)


class ReleaseWorkflowPackVersionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.jobs = yaml.safe_load(_WORKFLOW.read_text(encoding="utf-8"))["jobs"]
        self.steps = self.jobs["build"]["steps"]
        self.names = [step.get("name") for step in self.steps]

    def test_only_the_build_job_writes_pack_versions(self) -> None:
        # A later commit to the release PR leaves it mergeable while incomplete.
        writers = [
            name for name, job in self.jobs.items() if "sync_pack_versions" in json.dumps(job)
        ]
        self.assertEqual(writers, ["build"])

    def test_versions_are_written_before_the_tag_and_the_build(self) -> None:
        write = self.names.index("Write the release version into every pack")
        # The publish job signs the tag only after the build job (ADR 0050).
        self.assertIn("build", self.jobs["publish"]["needs"])
        self.assertNotIn("Create, verify, and push the signed tag", self.names)
        self.assertLess(write, self.names.index("Build sdist + wheel"))
        script = self.steps[write]["run"]
        # #544: raes_env_packs reads its own distribution metadata at import.
        self.assertLess(
            script.index("pip install --no-deps --no-build-isolation -e ."),
            script.index("tools/sync_pack_versions.py"),
        )

    def test_built_artifacts_are_checked_before_attestation(self) -> None:
        check = self.names.index("Check the built packs carry the release version")
        self.assertEqual(self.names[check - 1], "Build sdist + wheel")
        self.assertLess(check, self.names.index("Seal checked release files"))
        self.assertNotIn("continue-on-error", self.steps[check])
        self.assertNotIn("if", self.steps[check])
