from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

from snrcancat.build import ValidationBuildError, build_catalog
from snrcancat.schema import repository_root


def _json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def test_build_generates_resolved_catalogue_and_detail_data(catalog_root: Path, tmp_path: Path) -> None:
    output = build_catalog(catalog_root, tmp_path / "output", build_date="2026-10-24")

    catalogue = _json(output / "catalog.json")
    assert catalogue == {
        "schema_version": "0.1.0",
        "sources": [
            {
                "source_id": "SNRTEST001",
                "primary_name": "Synthetic Remnant A",
                "host_galaxy": "Test Galaxy",
                "ra_deg": 0.0,
                "dec_deg": 0.0,
                "glon_deg": 96.3372833697,
                "glat_deg": -60.1885519469,
                "major_arcmin": 12.0,
                "minor_arcmin": 8.0,
                "aliases": ["TEST G000.0+00.0"],
                "adopted_status": "possible",
                "adopted_morphology": "unknown",
                "detail_url": "source.html?id=SNRTEST001",
            }
        ],
    }
    detail = _json(output / "sources/SNRTEST001.json")
    assert detail["adopted_classification"]["classification_id"] == "CLSTEST001"
    assert detail["measurements"][1]["limit_type"] == "upper_limit"
    assert detail["references"] == [
        {
            "arxiv_id": None,
            "authors": "Synthetic Author",
            "bibcode": None,
            "doi": "10.1234/synthetic-reference",
            "reference_id": "REFTEST001",
            "title": "Synthetic validation reference",
            "url": "https://example.org/synthetic-reference",
            "year": 2026,
        }
    ]
    metadata = _json(output / "metadata.json")
    assert metadata == {
        "build_date": "2026-10-24",
        "candidate_count": 1,
        "database_version": "0.1.0",
        "schema_version": "0.1.0",
        "source_count": 1,
    }
    with (output / "downloads/catalog.csv").open(encoding="utf-8", newline="") as stream:
        downloaded = list(csv.DictReader(stream))
    assert downloaded[0]["source_id"] == "SNRTEST001"
    assert downloaded[0]["aliases"] == "TEST G000.0+00.0"


def test_repeated_builds_are_identical_with_fixed_build_date(catalog_root: Path, tmp_path: Path) -> None:
    first = build_catalog(catalog_root, tmp_path / "first", build_date="2026-10-24")
    second = build_catalog(catalog_root, tmp_path / "second", build_date="2026-10-24")
    first_files = sorted(path.relative_to(first) for path in first.rglob("*") if path.is_file())
    second_files = sorted(path.relative_to(second) for path in second.rglob("*") if path.is_file())
    assert first_files == second_files
    assert all((first / path).read_bytes() == (second / path).read_bytes() for path in first_files)


def test_invalid_catalogue_stops_build_before_output(catalog_root: Path, tmp_path: Path) -> None:
    measurements = catalog_root / "data/catalog/measurements.csv"
    measurements.write_text(measurements.read_text(encoding="utf-8").replace(",mJy,whole,1400", ",invalid,whole,1400"), encoding="utf-8")
    output = tmp_path / "output"
    with pytest.raises(ValidationBuildError):
        build_catalog(catalog_root, output, build_date="2026-10-24")
    assert not output.exists()


def test_header_only_production_catalogue_builds_empty_outputs(tmp_path: Path) -> None:
    output = build_catalog(repository_root(), tmp_path / "output", build_date="2026-10-24")
    assert _json(output / "catalog.json")["sources"] == []
    assert _json(output / "metadata.json")["source_count"] == 0
    assert (output / "downloads/catalog.csv").exists()


def test_build_script_returns_nonzero_for_invalid_input(catalog_root: Path, tmp_path: Path) -> None:
    measurements = catalog_root / "data/catalog/measurements.csv"
    measurements.write_text(measurements.read_text(encoding="utf-8").replace(",mJy,whole,1400", ",invalid,whole,1400"), encoding="utf-8")
    command = [
        sys.executable,
        str(repository_root() / "scripts/build.py"),
        "--root", str(catalog_root),
        "--output-dir", str(tmp_path / "output"),
        "--build-date", "2026-10-24",
    ]
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    assert completed.returncode == 1
    assert "measurements.csv:2: unit" in completed.stdout
