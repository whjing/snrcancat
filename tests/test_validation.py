from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from snrcancat.schema import repository_root
from snrcancat.validation import validate_catalog


def test_valid_synthetic_catalogue_passes_and_accepts_upper_limit(catalog_root: Path) -> None:
    result = validate_catalog(catalog_root)
    assert result.valid, result.report()


def test_header_only_production_catalogue_passes() -> None:
    result = validate_catalog(repository_root())
    assert result.valid, result.report()


def test_duplicate_source_id_fails(catalog_root: Path) -> None:
    path = catalog_root / "data/catalog/sources.csv"
    with path.open("a", encoding="utf-8") as stream:
        stream.write("SNRTEST001,Second Synthetic,Test Galaxy,0,0,96.3372833697,-60.1885519469,,,,REFTEST001,\n")
    result = validate_catalog(catalog_root)
    assert any(issue.field == "source_id" and "duplicate primary key" in issue.message for issue in result.errors)


def test_missing_required_value_fails(catalog_root: Path) -> None:
    path = catalog_root / "data/catalog/sources.csv"
    path.write_text(path.read_text(encoding="utf-8").replace("Synthetic Remnant A", ""), encoding="utf-8")
    result = validate_catalog(catalog_root)
    assert any(issue.field == "primary_name" and "required value" in issue.message for issue in result.errors)


def test_invalid_classification_value_fails(catalog_root: Path) -> None:
    path = catalog_root / "data/catalog/classifications.csv"
    path.write_text(path.read_text(encoding="utf-8").replace(",possible,unknown,", ",invented,unknown,"), encoding="utf-8")
    result = validate_catalog(catalog_root)
    assert any(issue.field == "status" and "unsupported value" in issue.message for issue in result.errors)


def test_invalid_measurement_unit_fails(catalog_root: Path) -> None:
    path = catalog_root / "data/catalog/measurements.csv"
    path.write_text(path.read_text(encoding="utf-8").replace(",mJy,whole,1400", ",bananas,whole,1400"), encoding="utf-8")
    result = validate_catalog(catalog_root)
    assert any(issue.field == "unit" and "unsupported unit" in issue.message for issue in result.errors)


def test_flux_density_without_frequency_fails(catalog_root: Path) -> None:
    path = catalog_root / "data/catalog/measurements.csv"
    path.write_text(path.read_text(encoding="utf-8").replace(",whole,1400,,,,", ",whole,,,,,"), encoding="utf-8")
    result = validate_catalog(catalog_root)
    assert any("flux_density requires" in issue.message for issue in result.errors)


def test_duplicate_alias_fails(catalog_root: Path) -> None:
    path = catalog_root / "data/catalog/aliases.csv"
    with path.open("a", encoding="utf-8") as stream:
        stream.write("SNRTEST001,TEST G000.0+00.0,REFTEST001\n")
    result = validate_catalog(catalog_root)
    assert any("duplicate alias" in issue.message for issue in result.errors)


def test_ambiguous_alias_is_a_manual_review_warning(catalog_root: Path) -> None:
    sources = catalog_root / "data/catalog/sources.csv"
    with sources.open("a", encoding="utf-8") as stream:
        stream.write("SNRTEST002,Synthetic Remnant B,Test Galaxy,0,0,96.3372833697,-60.1885519469,,,REFTEST001,\n")
    aliases = catalog_root / "data/catalog/aliases.csv"
    with aliases.open("a", encoding="utf-8") as stream:
        stream.write("SNRTEST002,TEST G000.0+00.0,REFTEST001\n")
    result = validate_catalog(catalog_root)
    assert result.valid, result.report()
    assert any("ambiguous alias" in issue.message and "manual review required" in issue.message for issue in result.warnings)


def test_unexpected_column_is_warning(catalog_root: Path) -> None:
    path = catalog_root / "data/catalog/evidence.csv"
    lines = path.read_text(encoding="utf-8").splitlines()
    lines[0] += ",unexpected"
    lines[1] += ",value"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    result = validate_catalog(catalog_root)
    assert result.valid
    assert any(issue.severity == "warning" and issue.field == "unexpected" for issue in result.warnings)


def test_validation_script_returns_nonzero_for_invalid_catalogue(catalog_root: Path) -> None:
    path = catalog_root / "data/catalog/measurements.csv"
    path.write_text(path.read_text(encoding="utf-8").replace(",mJy,whole,1400", ",badunit,whole,1400"), encoding="utf-8")
    command = [sys.executable, str(repository_root() / "scripts/validate.py"), "--root", str(catalog_root)]
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    assert completed.returncode == 1
    assert "measurements.csv:2: unit" in completed.stdout

