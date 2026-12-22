#!/usr/bin/env python3
"""Generate a distribution SBOM from an isolated, offline runtime environment."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from packaging.utils import canonicalize_name

if __package__:
    from tools import check_licenses
else:
    import check_licenses


def finalize(document: dict, project: Path, wheels: list[Path], licenses: dict[str, str]) -> None:
    """Require the exact runtime closure and apply byte-reviewed licenses."""
    main = check_licenses.read_wheel(project)
    expected = {item.name: item.version for item in map(check_licenses.read_wheel, wheels)}
    component = document["metadata"]["component"]
    if canonicalize_name(component["name"]) != main.name or component.get("version") != main.version:
        raise ValueError("sbom.main-component-mismatch")
    components = document.get("components", [])
    # cyclonedx-py also lists the installed main package. Keep its references
    # pointing to the metadata component when removing that duplicate.
    project_rows = [item for item in components if canonicalize_name(item["name"]) == main.name]
    if len(project_rows) > 1 or any(item.get("version") != main.version for item in project_rows):
        raise ValueError("sbom.runtime-closure-mismatch")
    if project_rows:
        old_ref = project_rows[0].get("bom-ref")
        new_ref = component.get("bom-ref")
        for dependency in document.get("dependencies", []):
            if old_ref and new_ref:
                if dependency.get("ref") == old_ref:
                    dependency["ref"] = new_ref
                dependency["dependsOn"] = [new_ref if ref == old_ref else ref for ref in dependency.get("dependsOn", [])]
    components = [item for item in components if canonicalize_name(item["name"]) != main.name]
    actual = {canonicalize_name(item["name"]): item.get("version") for item in components}
    if actual != expected or len(components) != len(expected):
        raise ValueError("sbom.runtime-closure-mismatch")
    for item in components:
        expression = licenses[canonicalize_name(item["name"])]
        if not check_licenses._permissive(expression):
            raise ValueError("sbom.license-not-permissive")
        item["licenses"] = [{"expression": expression}]
    component["licenses"] = [{"expression": check_licenses.wheel_license(main)}]
    document["components"] = components


def generate(project: Path, wheels: list[Path], pyproject: Path, output: Path,
             licenses: dict[str, str], *, tool: str = "cyclonedx-py",
             temporary_root: Path | None = None) -> None:
    """Use external pip and CycloneDX tools; install neither in the target."""
    with tempfile.TemporaryDirectory(prefix="distribution-sbom-", dir=temporary_root) as temporary:
        environment = Path(temporary) / "runtime"
        python = environment / "bin/python"
        commands = [
            [sys.executable, "-m", "venv", "--without-pip", str(environment)],
            [sys.executable, "-m", "pip", "--python", str(python), "install", "--no-index",
             "--no-deps", "--only-binary=:all:", *[str(path.resolve()) for path in wheels], str(project.resolve())],
            [sys.executable, "-m", "pip", "--python", str(python), "check"],
            [tool, "environment", "--pyproject", str(pyproject.resolve()), "--output-format", "JSON",
             "--output-file", str(output.resolve()), str(python)],
        ]
        # Do not let inherited Python paths contaminate the inspected environment.
        environment_vars = {key: value for key, value in os.environ.items()
                            if key not in {"PYTHONPATH", "PYTHONHOME"}}
        for command in commands:
            subprocess.run(command, check=True, capture_output=True, env=environment_vars)
        document = json.loads(output.read_text())
        finalize(document, project, wheels, licenses)
        output.write_text(json.dumps(document, indent=2) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    for flag in ("wheel", "wheels", "output"):
        parser.add_argument(f"--{flag}", type=Path, required=True)
    for flag in ("lock", "evidence", "pyproject", "temporary-root"):
        parser.add_argument(f"--{flag}", type=Path)
    parser.add_argument("--tool", default="cyclonedx-py")
    args = parser.parse_args(argv)
    try:
        lock = args.lock or args.repo / "requirements/runtime.txt"
        failures, licenses = check_licenses.check_runtime(args.wheels, lock,
            args.evidence or args.repo / "requirements/license-evidence.yaml")
        if failures:
            for failure in failures:
                print(failure)
            return 1
        generate(args.wheel, [item.path for item in check_licenses.locked_wheels(args.wheels, lock)],
            args.pyproject or args.repo / "pyproject.toml", args.output, licenses,
            tool=args.tool, temporary_root=args.temporary_root)
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError):
        print("distribution: sbom.generation-failed")
        return 1
    print("distribution SBOM OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
