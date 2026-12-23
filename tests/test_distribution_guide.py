"""Run the install examples in docs/public/distribution.md as a reader would (issue #704).

Stub ``oras`` and ``cosign`` executables stand in for the external tools, so these
tests cover the documented calls and their results, not a registry or Sigstore.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import shlex
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from raes_env_packs import distribution as dist
from raes_env_packs import release, verify

_ROOT = Path(__file__).resolve().parents[1]
_GUIDE = (_ROOT / "docs" / "public" / "distribution.md").read_text(encoding="utf-8")
_INSTALL_GUIDE = _GUIDE[_GUIDE.index("## Install, update, lock"):]
_TARGET = Path("environments", "techvault")
# One stub stands in for both tools: oras pull copies the store, cosign only exits.
_STUB = """#!{python}
import json, os, shutil, sys
tool, args = os.path.basename(sys.argv[0]), sys.argv[1:]
with open({log!r}, "a", encoding="utf-8") as log:
    log.write(json.dumps([tool, *args]) + "\\n")
if tool == "oras":
    shutil.copytree({store!r}, args[args.index("--output") + 1])
else:
    sys.exit({cosign_exit})
"""


def _blocks(language: str) -> list[str]:
    return re.findall(rf"^```{language}\n(.*?)^```$", _INSTALL_GUIDE, re.DOTALL | re.MULTILINE)


class DistributionGuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._published = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls._published.cleanup)
        root = Path(cls._published.name)
        shutil.copytree(_ROOT / "packs" / "techvault", root / "techvault")
        _meta, failures = release.build_release(root / "techvault", root / "build", publish=True)
        assert not failures, failures
        (built,) = (root / "build").iterdir()
        # The guide names an example version; the hosted pack carries a placeholder.
        (root / "dist").mkdir()
        built.rename(root / "dist" / "techvault-0.1.0")
        # What `oras pull` returns: the archive and the release evidence at the root.
        store = root / "store"
        store.mkdir()
        dist.export_pack_archive(root / "techvault", store / "techvault-0.1.0.tar.gz")
        for path in (root / "dist" / "techvault-0.1.0").iterdir():
            if path.is_file():
                shutil.copy(path, store)

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name, "work")
        shutil.copytree(self._published.name, self.work)
        previous = os.getcwd()
        os.chdir(self.work)
        self.addCleanup(os.chdir, previous)

    def _install(self, *extra: str) -> tuple[int, str, str]:
        (command,) = _blocks("sh")
        program, *argv = shlex.split(command.replace("\\\n", " "))
        self.assertEqual(program, "raes-pack-dist")
        out, err = io.StringIO(), io.StringIO()
        code = dist.main([*argv, *extra], stdout=out, stderr=err)
        return code, out.getvalue(), err.getvalue()

    def _run_python(self, source: str, namespace: dict, *, cosign_exit: int) -> str:
        """Run one Python example with a stub cosign that exits with ``cosign_exit``."""

        stubs = self.work.parent / "bin"
        stubs.mkdir(exist_ok=True)
        for tool in ("oras", "cosign"):
            stub = stubs / tool
            stub.write_text(_STUB.format(
                python=sys.executable, log=str(stubs / "calls.jsonl"),
                store=str(self.work / "store"), cosign_exit=cosign_exit), encoding="utf-8")
            stub.chmod(0o700)
        out = io.StringIO()
        # The example leaves its download for the reader to delete; keep it in this test's directory.
        with (mock.patch.dict(os.environ, {"PATH": str(stubs)}),
              mock.patch.object(tempfile, "tempdir", str(self.work.parent)),
              contextlib.redirect_stdout(out)):
            exec(compile(source, "distribution.md", "exec"), namespace)
        return out.getvalue()

    def test_inspection_plan_reports_the_documented_states_and_writes_nothing(self) -> None:
        code, plan, _err = self._install()

        self.assertEqual(code, dist.EXIT_OK)
        for line in _blocks("text")[0].splitlines():
            self.assertIn(line, plan.splitlines())
        self.assertFalse(_TARGET.parent.exists())

    def test_apply_without_a_verifier_refuses_with_the_documented_message(self) -> None:
        code, _plan, err = self._install("--apply")

        self.assertEqual(code, dist.EXIT_BLOCKING)
        self.assertEqual(err, _blocks("text")[1])
        self.assertEqual(list(_TARGET.parent.iterdir()), [])

    def test_verify_command_rejects_every_release_when_a_signature_is_required(self) -> None:
        out = io.StringIO()
        code = verify.main(["--pack", "techvault", "--release", "dist/techvault-0.1.0",
                            "--require-signature"], stdout=out)

        self.assertEqual(code, verify.EXIT_BLOCKING)
        self.assertRegex(out.getvalue(), r"\[unavailable \] release-signature")

    def test_verified_signature_installs_the_pack(self) -> None:
        plan_example, apply_example = _blocks("python")
        namespace: dict = {}

        plan = self._run_python(plan_example, namespace, cosign_exit=0)
        self.assertIn("  [verified    ] release-signature", plan.splitlines())
        self.assertEqual(plan.splitlines()[-1], "APPLICABLE")
        self.assertFalse(_TARGET.parent.exists())

        self._run_python(apply_example, namespace, cosign_exit=0)
        self.assertTrue((_TARGET / "pack.yaml").is_file())
        self.assertIsNotNone(dist.read_receipt(_TARGET))
        calls = [json.loads(line) for line in
                 (self.work.parent / "bin" / "calls.jsonl").read_text(encoding="utf-8").splitlines()]
        cosign_call = ["cosign", "verify", "--certificate-identity", namespace["IDENTITY"],
                       "--certificate-oidc-issuer", namespace["ISSUER"], namespace["ARTIFACT"]]
        self.assertEqual(calls, [
            ["oras", "pull", "--output", str(namespace["release"]), namespace["ARTIFACT"]],
            cosign_call, cosign_call])

    def test_verified_route_uses_the_pulled_files_and_not_local_copies(self) -> None:
        # A local pack and release that did not come from the signed artifact.
        Path("techvault", "pack.yaml").write_text("name: other\n", encoding="utf-8")
        shutil.rmtree("dist")
        plan_example, apply_example = _blocks("python")
        namespace: dict = {}

        self._run_python(plan_example, namespace, cosign_exit=0)
        self._run_python(apply_example, namespace, cosign_exit=0)
        self.assertEqual((_TARGET / "pack.yaml").read_bytes(),
                         (_ROOT / "packs" / "techvault" / "pack.yaml").read_bytes())

    def test_altered_pack_content_reports_the_signature_as_absent(self) -> None:
        Path("techvault", "pack.yaml").write_text("name: other\n", encoding="utf-8")
        verifier = mock.Mock(return_value=True)
        plan = dist.plan_install(
            "techvault", "dist/techvault-0.1.0", _TARGET, signature_verifier=verifier)

        self.assertFalse(plan.applicable)
        self.assertEqual(plan.verification.by_gate()["release-signature"].state, "absent")
        verifier.assert_not_called()

    def test_failed_signature_blocks_the_plan_and_the_apply(self) -> None:
        plan_example, apply_example = _blocks("python")
        namespace: dict = {}

        plan = self._run_python(plan_example, namespace, cosign_exit=1)
        self.assertIn("  [failed      ] release-signature", plan.splitlines())
        self.assertEqual(plan.splitlines()[-1], "NOT-APPLICABLE")
        with self.assertRaises(dist.DistributionError):
            self._run_python(apply_example, namespace, cosign_exit=1)
        self.assertFalse(_TARGET.exists())

    def test_accepting_unsigned_releases_does_not_accept_a_failed_signature(self) -> None:
        pack, evidence = "techvault", "dist/techvault-0.1.0"
        plan = dist.plan_install(pack, evidence, _TARGET)
        policy = dist.PromotionPolicy(
            signature_verifier=lambda _subject, _provenance: False, require_signature=False)

        with self.assertRaises(dist.DistributionError):
            dist.apply_install(plan, pack, evidence, _TARGET, authorized=True, policy=policy)
        self.assertFalse(_TARGET.exists())


if __name__ == "__main__":
    unittest.main()
