from __future__ import annotations

from pathlib import Path

from snrcancat.validation import validate_catalog


def _replace(path: Path, old: str, new: str) -> None:
    path.write_text(path.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")


def test_valid_synthetic_coordinates_pass(catalog_root: Path) -> None:
    assert validate_catalog(catalog_root).valid


def test_invalid_coordinate_range_fails(catalog_root: Path) -> None:
    sources = catalog_root / "data/catalog/sources.csv"
    _replace(sources, ",0,0,96.3372833697,", ",360,0,96.3372833697,")
    result = validate_catalog(catalog_root)
    assert any(issue.field == "ra_deg" and "[0, 360)" in issue.message for issue in result.errors)


def test_inconsistent_coordinate_systems_fail(catalog_root: Path) -> None:
    sources = catalog_root / "data/catalog/sources.csv"
    _replace(sources, "96.3372833697,-60.1885519469", "0,0")
    result = validate_catalog(catalog_root)
    assert any("ICRS and Galactic coordinates differ" in issue.message for issue in result.errors)


def test_invalid_angular_sizes_fail(catalog_root: Path) -> None:
    sources = catalog_root / "data/catalog/sources.csv"
    _replace(sources, ",12,8,REFTEST001", ",8,12,REFTEST001")
    result = validate_catalog(catalog_root)
    assert any(issue.field == "major_arcmin" and "greater than or equal" in issue.message for issue in result.errors)

