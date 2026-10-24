"""Milestone 1 tests for the empty production-table schema."""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from snrcancat.schema import load_schema, repository_root


ROOT = repository_root()


def _header(path: Path) -> list[str]:
    with path.open(encoding="utf-8", newline="") as stream:
        return next(csv.reader(stream))


def test_schema_declares_the_seven_catalogue_tables() -> None:
    schema = load_schema()
    assert set(schema["tables"]) == {
        "sources",
        "aliases",
        "classifications",
        "measurements",
        "evidence",
        "observations",
        "references",
    }


@pytest.mark.parametrize("table_name", sorted(load_schema()["tables"]))
def test_csv_header_matches_canonical_schema(table_name: str) -> None:
    table = load_schema()["tables"][table_name]
    path = ROOT / table["file"]
    assert path.exists(), f"missing production table: {path}"
    assert _header(path) == list(table["fields"])


def test_production_catalogue_has_no_data_rows() -> None:
    for table in load_schema()["tables"].values():
        path = ROOT / table["file"]
        with path.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.reader(stream))
        assert len(rows) == 1, f"Milestone 1 production table must be empty: {path}"


def test_controlled_vocabularies_are_declared() -> None:
    schema = load_schema()["tables"]
    assert schema["classifications"]["fields"]["status"]["values"] == [
        "confirmed", "probable", "possible", "disputed", "rejected", "unknown"
    ]
    assert schema["evidence"]["fields"]["result"]["values"] == [
        "detected", "not_detected", "inconclusive", "not_assessed"
    ]

