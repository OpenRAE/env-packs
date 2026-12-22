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
    """Return the identifiers that the pinned list rates as permissive."""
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
        """Evaluate one license or one parenthesized expression."""
        nonlocal position
        token = tokens[position]
        position += 1
        if token == "(":
            result = disjunction()
            # Skip the closing parenthesis, which packaging already validated.
            position += 1
        else:
            result = token.casefold() in allowed
        if position < len(tokens) and tokens[position] == "WITH":
            # The base license decides, so skip the validated exception.
            position += 2
        return result

    def conjunction() -> bool:
        """Evaluate terms joined by AND."""
        nonlocal position
        result = atom()
        while position < len(tokens) and tokens[position] == "AND":
            position += 1
            other = atom()
            result = result and other
        return result

    def disjunction() -> bool:
        """Evaluate conjunctions joined by OR."""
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


def _read_expression(value: object) -> tuple[str, bool]:
    """Return the canonical expression, or the given text, and its validity."""
    if not isinstance(value, str):
        return "", False
    try:
        return canonical_expression(value), True
    except ValueError:
        return value, False


def _is_bundled_path(evidence: object) -> bool:
    """Return whether evidence is a safe relative path, not a URL or an option."""
    if not isinstance(evidence, str) or not evidence or ":" in evidence or evidence.startswith("-"):
        return False
    try:
        return bool(_pack_fs.normalize_relpath(evidence))
    except ValueError:
        return False


def _has_readable_text(root: str | os.PathLike[str], relative: str) -> bool:
    """Return whether the bundled file holds readable, non-empty text."""
    try:
        return bool(read_license_text(root, relative).strip())
    except (OSError, ValueError):
        return False


def _evidence_codes(
    evidence: object, bundled: bool, root: str | os.PathLike[str] | None
) -> list[str]:
    """Return the codes for one evidence location."""
    codes: list[str] = []
    if bundled:
        if root is not None and not _has_readable_text(root, str(evidence)):
            codes.append("license.evidence-unreadable")
    elif evidence is not None and not (isinstance(evidence, str) and is_https_url(evidence)):
        codes.append("license.evidence-invalid")
    return codes


def validate_declaration(
    row: Mapping[str, object], *, root: str | os.PathLike[str] | None = None,
    allow_free_text: bool = False,
) -> list[str]:
    """Return stable codes; optional old declarations remain valid."""
    errors: list[str] = []
    expression, valid = "", True
    if row.get("license") is not None:
        expression, valid = _read_expression(row["license"])
    if not valid and not allow_free_text:
        errors.append("license.expression-invalid")
    evidence = row.get("license_evidence")
    bundled = _is_bundled_path(evidence)
    errors.extend(_evidence_codes(evidence, bundled, root))
    if "LicenseRef-" in expression and not bundled:
        errors.append("license.text-required")
    source = row.get("source_url")
    if source is not None and not (isinstance(source, str) and is_https_url(source)):
        errors.append("license.source-invalid")
    return errors
