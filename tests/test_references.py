from __future__ import annotations

from pathlib import Path

from snrcancat.validation import validate_catalog


def test_missing_reference_id_fails(catalog_root: Path) -> None:
    path = catalog_root / "data/catalog/sources.csv"
    path.write_text(path.read_text(encoding="utf-8").replace("REFTEST001,REFTEST001", "MISSINGREF,"), encoding="utf-8")
    result = validate_catalog(catalog_root)
    assert any(issue.field == "position_ref_id" and "missing references.reference_id" in issue.message for issue in result.errors)


def test_duplicate_bibliographic_doi_fails(catalog_root: Path) -> None:
    path = catalog_root / "data/catalog/references.csv"
    with path.open("a", encoding="utf-8") as stream:
        stream.write("REFTEST002,,10.1234/synthetic-reference,,,,,\n")
    result = validate_catalog(catalog_root)
    assert any(issue.field == "doi" and "duplicate DOI" in issue.message for issue in result.errors)


def test_non_normalized_doi_fails(catalog_root: Path) -> None:
    path = catalog_root / "data/catalog/references.csv"
    path.write_text(path.read_text(encoding="utf-8").replace("10.1234/synthetic-reference", "https://doi.org/10.1234/synthetic-reference"), encoding="utf-8")
    result = validate_catalog(catalog_root)
    assert any(issue.field == "doi" and "normalized DOI" in issue.message for issue in result.errors)

