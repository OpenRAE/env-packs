"""SPDX declarations and the pinned Blue Oak permissive calculation."""

from __future__ import annotations

import json
import os
import re
from collections.abc import Mapping
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

from packaging.licenses import InvalidLicenseExpression, canonicalize_license_expression

from . import _pack_fs

LIST_PATH = Path(__file__).with_name("resources") / "licensing/blue-oak-council-list-16.json"
LIST_ID = "blue-oak-council/16"
MAX_TEXT_BYTES = 1024 * 1024


def canonical_expression(value: str) -> str:
    """Validate SPDX syntax without including untrusted input in errors."""
    if value == "NOASSERTION":
        return value
    try:
        return str(canonicalize_license_expression(value))
    except InvalidLicenseExpression:
        raise ValueError("license.expression-invalid") from None


@lru_cache(maxsize=1)
def _permissive_ids() -> frozenset[str]:
    document = json.loads(LIST_PATH.read_bytes())
    return frozenset(
        entry["id"].casefold()
        for rating in document["ratings"]
        if rating["name"] in {"Model", "Gold", "Silver", "Bronze"}
        for entry in rating["licenses"]
    )


def is_permissive(expression: str) -> bool:
    """Evaluate canonical tokens with SPDX precedence WITH, AND, then OR."""
    canonical = canonical_expression(expression)
    if canonical == "NOASSERTION":
        return False
    tokens = re.findall(r"\(|\)|[^\s()]+", canonical)
    position = 0
    allowed = _permissive_ids()

    def atom() -> bool:
        nonlocal position
        token = tokens[position]
        position += 1
        if token == "(":
            result = disjunction()
            position += 1  # closing parenthesis, already validated by packaging
        else:
            result = token.casefold() in allowed
        if position < len(tokens) and tokens[position] == "WITH":
            position += 2  # base license decides; skip the validated exception
        return result

    def conjunction() -> bool:
        nonlocal position
        result = atom()
        while position < len(tokens) and tokens[position] == "AND":
            position += 1
            other = atom()
            result = result and other
        return result

    def disjunction() -> bool:
        nonlocal position
        result = conjunction()
        while position < len(tokens) and tokens[position] == "OR":
            position += 1
            other = conjunction()
            result = result or other
        return result

    return disjunction()


def is_https_url(value: str) -> bool:
    """Accept HTTPS locations without credentials or control characters."""
    if any(ord(char) <= 32 or ord(char) == 127 for char in value) or "\\" in value:
        return False
    try:
        parsed = urlsplit(value)
        return (parsed.scheme == "https" and bool(parsed.hostname)
                and parsed.username is None and parsed.password is None
                and parsed.port != 0)
    except ValueError:
        return False


def read_license_text(root: str | os.PathLike[str], relative: str) -> str:
    """Read bundled text through the shared bounded, no-follow boundary."""
    _root, root_fd = _pack_fs.open_root(root)
    try:
        return _pack_fs.read_member_bytes(root_fd, relative, max_bytes=MAX_TEXT_BYTES).decode("utf-8")
    finally:
        os.close(root_fd)


def validate_declaration(
    row: Mapping[str, object], *, root: str | os.PathLike[str] | None = None,
    allow_free_text: bool = False,
) -> list[str]:
    """Return stable codes; optional old declarations remain valid."""
    errors: list[str] = []
    expression = row.get("license")
    if expression is not None:
        try:
            if not isinstance(expression, str):
                raise ValueError
            expression = canonical_expression(expression)
        except ValueError:
            if not allow_free_text:
                errors.append("license.expression-invalid")
    evidence = row.get("license_evidence")
    bundled = False
    if evidence is not None:
        if not isinstance(evidence, str) or not evidence:
            errors.append("license.evidence-invalid")
        elif not is_https_url(evidence):
            try:
                if ":" in evidence or evidence.startswith("-"):
                    raise ValueError
                _pack_fs.normalize_relpath(evidence)
                bundled = True
            except ValueError:
                errors.append("license.evidence-invalid")
            if bundled and root is not None:
                try:
                    if not read_license_text(root, evidence).strip():
                        raise ValueError
                except (OSError, ValueError, UnicodeError):
                    errors.append("license.evidence-unreadable")
    if isinstance(expression, str) and "LicenseRef-" in expression and not bundled:
        errors.append("license.text-required")
    source = row.get("source_url")
    if source is not None and (not isinstance(source, str) or not is_https_url(source)):
        errors.append("license.source-invalid")
    return errors
