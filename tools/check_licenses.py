#!/usr/bin/env python3
"""Check first-party component declarations without imposing policy on consumers."""

from __future__ import annotations

import argparse
import dataclasses
import email
import hashlib
import json
import re
import stat
import tarfile
import tomllib
import zipfile
from urllib.parse import urlsplit
from collections.abc import Mapping, Sequence
from pathlib import Path

import yaml
from packaging.tags import sys_tags
from packaging.utils import canonicalize_name, parse_wheel_filename
from semantic_version import Version

from raes_env_packs import _pack_fs, component_boundary, content_ci, kits, licensing, validation


def _identifier(value: object) -> str:
    """Quote control characters in committed component identifiers only."""
    return json.dumps(str(value or "unknown"), ensure_ascii=True)[1:-1]


def _license_codes(row: Mapping[str, object], *, root: Path | None = None) -> list[str]:
    """Apply the first-party declaration policy; return no authored values."""
    codes = licensing.validate_declaration(row, root=root)
    value = row.get("license")
    if value is None:
        codes.append("license.missing")
    elif value == "NOASSERTION":
        codes.append("license.noassertion")
    evidence = row.get("license_evidence")
    if not evidence:
        codes.append("license.evidence-required")
    elif isinstance(evidence, str) and not licensing.is_https_url(evidence):
        if root is None and not row.get("license_text"):
            codes.append("license.evidence-unreadable")
    return sorted(set(codes))


def _current_kits(repo: Path) -> list[Path]:
    """Use catalog discovery, selecting the newest SemVer before loading releases."""
    source = kits.KitSource(id="first-party", revision="local-license-check", root=str(repo))
    newest: dict[str, tuple[Version, str]] = {}
    for relative in kits._source_release_roots(source):
        _, kit_id, version = relative.split("/")
        parsed = Version(version)
        if kit_id not in newest or parsed > newest[kit_id][0]:
            newest[kit_id] = (parsed, relative)
    return [repo / newest[key][1] for key in sorted(newest)]


def _check_kit(root: Path, location: str) -> list[str]:
    """Check declarations, then use the existing loader to bind the examined bytes."""
    document = component_boundary._read_member_yaml(root, "kit.yaml")
    rows = document.get("component_inventory") if isinstance(document, dict) else None
    if not isinstance(rows, list) or not rows:
        return [f"{location}: license.inventory-missing"]
    failures = []
    for row in rows:
        if not isinstance(row, dict):
            failures.append(f"{location}: license.declaration-invalid")
            continue
        failures.extend(f"{location}#{_identifier(row.get('ref'))}: {code}"
                        for code in _license_codes(row, root=root))
    if not failures:
        try:
            kits.inspect_kit(kits.load_kit_release(root))
        except (kits.KitError, OSError, ValueError):
            failures.append(f"{location}: license.kit-invalid")
    return failures


def _inventory_names(scenarios: Sequence[object]) -> list[set[str]]:
    """Read the three upstream SDL inventories; define no scenario semantics."""
    required = []
    for scenario in scenarios:
        for node in getattr(scenario, "nodes", {}).values():
            runtime = getattr(node, "runtime", None)
            for package in getattr(runtime, "packages", ()):
                required.append({package.name})
            for component in getattr(runtime, "software_components", ()):
                required.append({component.component_id, component.name})
            for authority in getattr(runtime, "orchestration_authorities", ()):
                for template in authority.spawn_templates:
                    if template.image_ref:
                        required.append({template.image_ref})
    return required


def _check_pack(root: Path, repo: Path, location: str) -> list[str]:
    """Check the reconciled boundary and require rows for named SDL components."""
    result, scenarios = validation._validate_pack_for_author_ci(root)
    if not result.ok:
        return [f"{location}: license.pack-invalid"]
    components, diagnostics = component_boundary.pack_component_boundary(
        root, scenarios=scenarios,
        kit_source_resolver=lambda *_identity: str(repo))
    failures = [f"{location}#{_identifier(diagnostic.path)}: {diagnostic.code}"
                for diagnostic in diagnostics]
    for component in components:
        failures.extend(f"{location}#{_identifier(component.ref)}: {code}"
                        for code in _license_codes(dataclasses.asdict(component)))
    declared_names = {value for component in components
                      for value in (component.ref, component.name) if value}
    for names in _inventory_names(scenarios):
        if not names & declared_names:
            failures.append(f"{location}#{_identifier(sorted(names)[0])}: license.sdl-component-unmapped")
    return failures


def check_content(repo: Path) -> list[str]:
    """Check current first-party releases with bounded, payload-free diagnostics."""
    try:
        current = _current_kits(repo)
    except (kits.KitError, OSError, ValueError):
        return ["kits: license.collection-unreadable"]
    failures = []
    for root in current:
        failures.extend(_check_kit(root, f"kit:{_identifier(root.parent.name)}"))
    discovery_errors: list[str] = []
    names = content_ci._packs(str(repo / "packs"), discovery_errors, require_root=True)
    if discovery_errors:
        failures.append("packs: license.collection-unreadable")
    for name in names:
        try:
            failures.extend(_check_pack(repo / "packs" / name, repo, f"pack:{_identifier(name)}"))
        except (OSError, ValueError):
            failures.append(f"pack:{_identifier(name)}: license.pack-unreadable")
    return failures


@dataclasses.dataclass(frozen=True)
class Wheel:
    path: Path
    name: str
    version: str
    sha256: str
    metadata: email.message.Message
    members: tuple[str, ...]


def read_wheel(path: Path) -> Wheel:
    """Inspect bounded wheel data; never extract or import its contents."""
    name, version, _, tags = parse_wheel_filename(path.name)
    if not tags.intersection(sys_tags()):
        raise ValueError("license.wheel-platform-mismatch")
    with zipfile.ZipFile(path) as archive:
        limits = _pack_fs.ArchiveLimits()
        entries = archive.infolist()
        if len(entries) > limits.max_members:
            raise ValueError("license.archive-limit")
        seen = set()
        total = 0
        for entry in entries:
            relative = _pack_fs.normalize_relpath(entry.filename.rstrip("/"))
            mode = entry.external_attr >> 16
            if relative.casefold() in seen or stat.S_ISLNK(mode):
                raise ValueError("license.archive-unsafe")
            seen.add(relative.casefold())
            total += entry.file_size
            if entry.file_size > limits.max_member_bytes or total > limits.max_total_bytes:
                raise ValueError("license.archive-limit")
        members = tuple(entry.filename for entry in entries if not entry.is_dir())
        metadata_paths = [member for member in members if member.endswith(".dist-info/METADATA")]
        if len(metadata_paths) != 1:
            raise ValueError("license.metadata-invalid")
        metadata = email.message_from_bytes(archive.read(metadata_paths[0]))
        if canonicalize_name(metadata.get("Name", "")) != name or metadata.get("Version") != str(version):
            raise ValueError("license.identity-mismatch")
    with path.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    return Wheel(path, str(name), str(version), digest, metadata, members)


def locked_wheels(directory: Path, lock: Path) -> list[Wheel]:
    """Require exactly one hash-matching wheel for every pinned requirement."""
    pins = {}
    logical = lock.read_text().replace("\\\n", " ")
    for line in logical.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        match = re.fullmatch(r"([A-Za-z0-9._-]+)==([^\s]+)\s+((?:--hash=sha256:[a-f0-9]{64}\s*)+)", line)
        if not match:
            raise ValueError("license.lock-invalid")
        name = canonicalize_name(match[1])
        if name in pins:
            raise ValueError("license.lock-invalid")
        pins[name] = (match[2], set(re.findall(r"sha256:([a-f0-9]{64})", match[3])))
    wheels = [read_wheel(path) for path in sorted(directory.glob("*.whl"))]
    if not pins or len(wheels) != len(pins) or {wheel.name for wheel in wheels} != set(pins):
        raise ValueError("license.lock-closure-mismatch")
    for wheel in wheels:
        version, hashes = pins[wheel.name]
        if wheel.version != version or wheel.sha256 not in hashes:
            raise ValueError("license.lock-hash-mismatch")
    return wheels


def _expression(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    try:
        return licensing.canonical_expression(value)
    except ValueError:
        return None


def wheel_license(wheel: Wheel, record: Mapping | None = None) -> str | None:
    for key in ("License-Expression", "License"):
        expression = _expression(wheel.metadata.get(key))
        if expression is not None:
            return expression
    return _expression(record.get("license")) if record else None


def _permissive(expression: str | None) -> bool:
    return bool(expression and licensing.is_permissive(expression))


def _pinned_url(value: object) -> bool:
    if not isinstance(value, str) or not licensing.is_https_url(value):
        return False
    parts = urlsplit(value).path.split("/")
    if any(part.casefold() in {"main", "master", "head", "latest"} for part in parts):
        return False
    return any(re.fullmatch(r"(?:[a-fA-F0-9]{40,64}|v?\d+(?:[._-]\d+)+(?:[A-Za-z0-9._-]*))", part)
               for part in parts)


def _evidence_records(path: Path) -> dict[tuple[str, str, str], dict]:
    document = yaml.safe_load(path.read_text())
    if not isinstance(document, dict) or document.get("schema_version") != "license-evidence/v1" or not isinstance(document.get("records"), list):
        raise ValueError("license.evidence-invalid")
    records = {}
    for row in document["records"]:
        if not isinstance(row, dict):
            raise ValueError("license.evidence-invalid")
        name, version, digest = (row.get(key) for key in ("name", "version", "sha256"))
        if (not isinstance(name, str) or name != canonicalize_name(name)
                or not isinstance(version, str) or not version
                or not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest)
                or not _pinned_url(row.get("evidence_url"))
                or not isinstance(row.get("review"), str) or not row["review"].strip()
                or ("license" in row and _expression(row["license"]) is None)):
            raise ValueError("license.evidence-invalid")
        if "components" in row:
            if not isinstance(row["components"], list):
                raise ValueError("license.evidence-invalid")
            identities = set()
            for component in row["components"]:
                if (not isinstance(component, dict) or not isinstance(component.get("name"), str)
                        or not component["name"] or "version" not in component
                        or component["version"] is not None and not isinstance(component["version"], str)
                        or _expression(component.get("license")) is None
                        or not licensing.is_https_url(str(component.get("evidence_url", "")))):
                    raise ValueError("license.evidence-invalid")
                identity = (component["name"], component["version"])
                if identity in identities:
                    raise ValueError("license.evidence-invalid")
                identities.add(identity)
        key = (name, version, digest)
        if key in records:
            raise ValueError("license.evidence-invalid")
        records[key] = row
    return records


def _component_expression(component: Mapping) -> str | None:
    expressions = []
    for item in component.get("licenses", []):
        expression = _expression(item.get("expression") or item.get("license", {}).get("id"))
        if expression is None:
            return None
        expressions.append(f"({expression})")
    return " AND ".join(expressions) or None


def _embedded_licenses(document: dict, reviewed: dict) -> list[str | None]:
    """Require a license for each embedded component, including nested targets."""
    expressions = []
    def visit(component):
        expression = _component_expression(component)
        if expression is None:
            expression = reviewed.get((component.get("name"), component.get("version")))
        expressions.append(expression)
        for child in component.get("components", []):
            visit(child)
    if document.get("bomFormat") == "CycloneDX":
        parent = document.get("metadata", {}).get("component")
        if parent:
            visit(parent)
        for component in document.get("components", []):
            visit(component)
    elif "spdxVersion" in document:
        for component in document.get("packages", []):
            expressions.append(_expression(component.get("licenseConcluded"))
                or _expression(component.get("licenseDeclared"))
                or reviewed.get((component.get("name"), component.get("versionInfo"))))
    else:
        raise ValueError("license.sbom-invalid")
    if not expressions:
        raise ValueError("license.sbom-empty")
    return expressions


def _check_wheel(wheel: Wheel, record: Mapping | None, *, project=False) -> list[str]:
    failures = []
    if not _permissive(wheel_license(wheel, record)):
        failures.append("license.not-permissive")
    if project:
        if not any(".dist-info/licenses/" in name for name in wheel.members):
            failures.append("license.packaged-notice-missing")
        return failures  # bundled packs are checked by the content policy
    reviewed = {(item["name"], item["version"]): item["license"] for item in (record or {}).get("components", [])}
    if any(not _permissive(value) for value in reviewed.values()):
        failures.append("license.nested-not-permissive")
    sboms = [name for name in wheel.members if ".dist-info/sboms/" in name]
    native = any(re.search(r"\.(?:so(?:\.\d+)*|pyd|dll|dylib|a|lib)$", name, re.I) for name in wheel.members)
    libs = any(any(part.endswith(".libs") for part in Path(name).parts) for name in wheel.members)
    nested = any(name.lower().endswith((".zip", ".whl", ".tar", ".tar.gz", ".tgz", ".tar.bz2", ".tar.xz", ".7z", ".gz", ".bz2", ".xz", ".zst", ".egg", ".jar", ".rar")) for name in wheel.members)
    with zipfile.ZipFile(wheel.path) as archive:
        for name in wheel.members:
            with archive.open(name) as member:
                header = member.read(512)
            native = native or header.startswith((b"\x7fELF", b"MZ", b"\xcf\xfa\xed\xfe", b"\xfe\xed\xfa\xcf"))
            nested = nested or header.startswith((b"PK\x03\x04", b"\x1f\x8b", b"BZh", b"\xfd7zXZ", b"7z\xbc\xaf\x27\x1c", b"Rar!", b"!<arch>")) or header[257:262] == b"ustar"
    if (((native or libs) and not sboms) or nested) and (record is None or "components" not in record):
        failures.append("license.components-evidence-required")
    with zipfile.ZipFile(wheel.path) as archive:
        for name in sboms:
            try:
                expressions = _embedded_licenses(json.loads(archive.read(name)), reviewed)
                if any(not _permissive(expression) for expression in expressions):
                    failures.append("license.nested-not-permissive")
            except (ValueError, KeyError, TypeError, AttributeError):
                failures.append("license.sbom-invalid")
    return sorted(set(failures))


def check_runtime(directory: Path, lock: Path, evidence: Path) -> tuple[list[str], dict[str, str]]:
    wheels = locked_wheels(directory, lock)
    records = _evidence_records(evidence)
    failures = []
    licenses = {}
    for wheel in wheels:
        key = (wheel.name, wheel.version, wheel.sha256)
        record = records.pop(key, None)
        failures.extend(f"runtime:{_identifier(wheel.name)}: {code}" for code in _check_wheel(wheel, record))
        expression = wheel_license(wheel, record)
        if expression is not None:
            licenses[wheel.name] = expression
    if records:
        failures.append("runtime: license.evidence-unused")
    return failures, licenses


def check_distribution(repo: Path, wheel: Path, sdist: Path, wheels: Path, lock: Path, evidence: Path) -> list[str]:
    failures, _ = check_runtime(wheels, lock, evidence)
    project = read_wheel(wheel)
    failures.extend(f"project: {code}" for code in _check_wheel(project, None, project=True))
    pyproject = repo / "pyproject.toml"
    if pyproject.exists():
        declaration = tomllib.loads(pyproject.read_text())["project"]["license"]
        if not _permissive(_expression(declaration)):
            failures.append("project: license.not-permissive")
        if not (repo / "LICENSE").is_file():
            failures.append("project: license.source-notice-missing")
    source_notice = (repo / "LICENSE").read_bytes() if (repo / "LICENSE").is_file() else None
    if source_notice is not None:
        with zipfile.ZipFile(wheel) as archive:
            notices = [name for name in project.members if name.endswith(".dist-info/licenses/LICENSE")]
            if len(notices) != 1 or archive.read(notices[0]) != source_notice:
                failures.append("project: license.notice-mismatch")
    with tarfile.open(sdist) as archive:
        members = list(_pack_fs.archive_members(archive))
        metadata = [member for member in members if len(Path(member.name).parts) == 2 and member.name.endswith("/PKG-INFO")]
        notices = [member for member in members if len(Path(member.name).parts) == 2 and Path(member.name).name == "LICENSE"]
        if len(metadata) != 1 or not notices:
            failures.append("sdist: license.packaged-notice-missing")
        else:
            if source_notice is not None and archive.extractfile(notices[0]).read() != source_notice:
                failures.append("sdist: license.notice-mismatch")
            message = email.message_from_bytes(archive.extractfile(metadata[0]).read())
            if (canonicalize_name(message.get("Name", "")) != project.name or message.get("Version") != project.version
                    or not _permissive(_expression(message.get("License-Expression")))):
                failures.append("sdist: license.metadata-invalid")
    return failures


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    content = commands.add_parser("content", help="check current first-party component licenses")
    content.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    distribution = commands.add_parser("distribution", help="check built distributions and exact locked runtime wheels")
    distribution.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    for flag in ("wheel", "sdist", "wheels"):
        distribution.add_argument(f"--{flag}", type=Path, required=True)
    for flag in ("lock", "evidence"):
        distribution.add_argument(f"--{flag}", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "content":
            failures = check_content(args.repo)
        else:
            failures = check_distribution(args.repo, args.wheel, args.sdist, args.wheels,
                args.lock or args.repo / "requirements/runtime.txt",
                args.evidence or args.repo / "requirements/license-evidence.yaml")
    except (OSError, ValueError, KeyError, TypeError, tarfile.TarError, zipfile.BadZipFile, yaml.YAMLError):
        failures = ["distribution: license.input-invalid"]
    for failure in failures:
        print(failure)
    if not failures:
        print(f"{args.command} licenses OK")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
