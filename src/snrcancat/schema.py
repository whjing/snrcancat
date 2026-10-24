"""Minimal schema helpers used by Milestone 1 structure tests.

The canonical field definitions live in :mod:`data/schema/fields.yaml`.
Runtime CSV validation is intentionally deferred to Milestone 2.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def repository_root() -> Path:
    """Return the repository root when running from a source checkout."""
    return Path(__file__).resolve().parents[2]


def load_schema(path: Path | None = None) -> dict[str, Any]:
    """Load the canonical YAML field schema."""
    schema_path = path or repository_root() / "data" / "schema" / "fields.yaml"
    with schema_path.open(encoding="utf-8") as stream:
        return yaml.safe_load(stream)

