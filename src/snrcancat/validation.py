"""Validation for the version-controlled snrcancat CSV catalogue."""

from __future__ import annotations

import csv
import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import astropy.units as u
from astropy.coordinates import SkyCoord

from snrcancat.schema import load_schema, repository_root


DOI_PATTERN = re.compile(r"^10\.\d{4,9}/\S+$", re.IGNORECASE)
ARXIV_PATTERN = re.compile(r"^(?:\d{4}\.\d{4,5}(?:v\d+)?|[\w.-]+/[\w.-]+)$")
# An ADS bibcode is exactly 19 characters and begins with its four-digit year.
BIBCODE_PATTERN = re.compile(r"^\d{4}[A-Za-z0-9.&]{14}[A-Za-z0-9.]$")

SUPPORTED_UNITS: dict[str, set[str]] = {
    "flux_density": {"Jy", "mJy", "uJy"},
    "spectral_index": {"1"},
    "rotation_measure": {"rad m-2"},
    "distance": {"pc", "kpc"},
    "age": {"yr", "kyr"},
    "polarization_fraction": {"1", "%"},
    "angular_size": {"arcmin", "arcsec", "deg"},
}
LIMIT_TYPES = {"upper_limit", "lower_limit"}


@dataclass(frozen=True)
class Issue:
    """One validation diagnostic tied to a CSV location when possible."""

    severity: str
    file: str
    row: int | None
    field: str | None
    message: str

    def __str__(self) -> str:
        location = self.file
        if self.row is not None:
            location += f":{self.row}"
        if self.field:
            location += f": {self.field}"
        return f"{self.severity.upper()} {location}: {self.message}"


@dataclass
class ValidationResult:
    """Validation findings, with a truthy ``valid`` property for callers."""

    errors: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)

    @property
    def valid(self) -> bool:
        return not self.errors

    def report(self) -> str:
        return "\n".join(str(issue) for issue in [*self.errors, *self.warnings])


@dataclass
class TableData:
    name: str
    path: Path
    headers: list[str]
    rows: list[dict[str, str]]


def _issue(
    result: ValidationResult,
    severity: str,
    table: TableData,
    row: int | None,
    field: str | None,
    message: str,
) -> None:
    issue = Issue(severity, table.path.name, row, field, message)
    (result.errors if severity == "error" else result.warnings).append(issue)


def _is_empty(value: str | None) -> bool:
    return value is None or not value.strip()


def _as_finite_float(
    value: str, table: TableData, row: int, field: str, result: ValidationResult
) -> float | None:
    try:
        number = float(value)
    except ValueError:
        _issue(result, "error", table, row, field, "must be a finite number")
        return None
    if not math.isfinite(number):
        _issue(result, "error", table, row, field, "must not be NaN or infinity")
        return None
    return number


def _read_table(name: str, definition: dict[str, Any], root: Path, result: ValidationResult) -> TableData:
    path = root / definition["file"]
    table = TableData(name, path, [], [])
    if not path.exists():
        _issue(result, "error", table, None, None, "required table is missing")
        return table
    try:
        with path.open("r", encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            table.headers = reader.fieldnames or []
            table.rows = list(reader)
    except UnicodeDecodeError:
        _issue(result, "error", table, None, None, "file must use UTF-8 encoding")
        return table
    except csv.Error as error:
        _issue(result, "error", table, None, None, f"invalid CSV: {error}")
    return table


def _validate_headers(table: TableData, definition: dict[str, Any], result: ValidationResult) -> None:
    expected = list(definition["fields"])
    missing = [field for field in expected if field not in table.headers]
    extras = [field for field in table.headers if field not in definition["fields"]]
    duplicates = sorted({field for field in table.headers if table.headers.count(field) > 1})
    for field in missing:
        _issue(result, "error", table, None, field, "required column is missing")
    for field in duplicates:
        _issue(result, "error", table, None, field, "column appears more than once")
    for field in extras:
        _issue(result, "warning", table, None, field, "unexpected column")


def _validate_field_values(table: TableData, definition: dict[str, Any], result: ValidationResult) -> None:
    fields = definition["fields"]
    required = set(definition.get("required", []))
    for index, row in enumerate(table.rows, start=2):
        for field in required:
            if _is_empty(row.get(field)):
                _issue(result, "error", table, index, field, "required value is missing")
        for field, field_definition in fields.items():
            value = row.get(field)
            if _is_empty(value):
                continue
            assert value is not None
            kind = field_definition["type"]
            if kind == "float":
                _as_finite_float(value, table, index, field, result)
            elif kind == "integer":
                try:
                    if str(int(value)) != value:
                        raise ValueError
                except ValueError:
                    _issue(result, "error", table, index, field, "must be an integer")
            elif kind == "date":
                try:
                    from datetime import date

                    date.fromisoformat(value)
                except ValueError:
                    _issue(result, "error", table, index, field, "must use ISO-8601 date format")
            elif kind == "enum" and value not in field_definition["values"]:
                _issue(result, "error", table, index, field, f"unsupported value {value!r}")
            elif kind == "url":
                parsed = urlparse(value)
                if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                    _issue(result, "error", table, index, field, "must be an absolute HTTP(S) URL")


def _validate_primary_keys(table: TableData, definition: dict[str, Any], result: ValidationResult) -> None:
    primary_key = definition.get("primary_key")
    if not primary_key or primary_key not in table.headers:
        return
    seen: set[str] = set()
    for index, row in enumerate(table.rows, start=2):
        value = row.get(primary_key, "")
        if _is_empty(value):
            continue
        if value in seen:
            _issue(result, "error", table, index, primary_key, f"duplicate primary key {value!r}")
        seen.add(value)


def _validate_source_geometry(table: TableData, result: ValidationResult, tolerance_arcsec: float) -> None:
    for index, row in enumerate(table.rows, start=2):
        numeric: dict[str, float] = {}
        for field in ("ra_deg", "dec_deg", "glon_deg", "glat_deg", "major_arcmin", "minor_arcmin"):
            value = row.get(field)
            if not _is_empty(value):
                number = _as_finite_float(value or "", table, index, field, result)
                if number is not None:
                    numeric[field] = number
        ranges = {"ra_deg": (0, 360, False), "dec_deg": (-90, 90, True), "glon_deg": (0, 360, False), "glat_deg": (-90, 90, True)}
        for field, (lower, upper, inclusive_upper) in ranges.items():
            if field not in numeric:
                continue
            value = numeric[field]
            if value < lower or value > upper or (value == upper and not inclusive_upper):
                _issue(result, "error", table, index, field, f"must be in [{lower}, {upper}{']' if inclusive_upper else ')'}")
        for field in ("major_arcmin", "minor_arcmin"):
            if field in numeric and numeric[field] <= 0:
                _issue(result, "error", table, index, field, "must be positive when present")
        if {"major_arcmin", "minor_arcmin"} <= numeric.keys() and numeric["major_arcmin"] < numeric["minor_arcmin"]:
            _issue(result, "error", table, index, "major_arcmin", "must be greater than or equal to minor_arcmin")
        if {"ra_deg", "dec_deg", "glon_deg", "glat_deg"} <= numeric.keys():
            icrs = SkyCoord(numeric["ra_deg"] * u.deg, numeric["dec_deg"] * u.deg, frame="icrs")
            galactic = SkyCoord(numeric["glon_deg"] * u.deg, numeric["glat_deg"] * u.deg, frame="galactic")
            separation = icrs.galactic.separation(galactic).arcsec
            if separation > tolerance_arcsec:
                _issue(result, "error", table, index, "glon_deg", f"ICRS and Galactic coordinates differ by {separation:.3f} arcsec (tolerance {tolerance_arcsec:g} arcsec)")


def _validate_measurements(table: TableData, result: ValidationResult) -> None:
    for index, row in enumerate(table.rows, start=2):
        quantity = row.get("quantity", "")
        unit = row.get("unit", "")
        if quantity in SUPPORTED_UNITS and unit and unit not in SUPPORTED_UNITS[quantity]:
            _issue(result, "error", table, index, "unit", f"unsupported unit {unit!r} for {quantity}")
        limit_type = row.get("limit_type", "")
        if limit_type and limit_type not in LIMIT_TYPES:
            _issue(result, "error", table, index, "limit_type", f"unsupported limit type {limit_type!r}")
        if quantity == "flux_density" and _is_empty(row.get("frequency_min_mhz")) and _is_empty(row.get("frequency_max_mhz")):
            _issue(result, "error", table, index, "frequency_min_mhz", "flux_density requires frequency_min_mhz or frequency_max_mhz")
        for field in ("frequency_min_mhz", "frequency_max_mhz"):
            value = row.get(field)
            if not _is_empty(value):
                number = _as_finite_float(value or "", table, index, field, result)
                if number is not None and number <= 0:
                    _issue(result, "error", table, index, field, "must be positive when present")


def _validate_references(table: TableData, result: ValidationResult) -> None:
    seen_dois: set[str] = set()
    seen_bibcodes: set[str] = set()
    for index, row in enumerate(table.rows, start=2):
        identifiers = [row.get(field, "") for field in ("bibcode", "doi", "arxiv_id", "url")]
        if not any(not _is_empty(value) for value in identifiers):
            _issue(result, "error", table, index, None, "a reference requires a bibcode, DOI, arXiv ID, or URL")
        doi = row.get("doi", "")
        if doi:
            if not DOI_PATTERN.fullmatch(doi):
                _issue(result, "error", table, index, "doi", "must be a normalized DOI without a resolver prefix")
            normalized = doi.casefold()
            if normalized in seen_dois:
                _issue(result, "error", table, index, "doi", "duplicate DOI")
            seen_dois.add(normalized)
        bibcode = row.get("bibcode", "")
        if bibcode:
            if not BIBCODE_PATTERN.fullmatch(bibcode):
                _issue(result, "error", table, index, "bibcode", "must be a 19-character ADS bibcode without a URL prefix")
            if bibcode in seen_bibcodes:
                _issue(result, "error", table, index, "bibcode", "duplicate bibcode")
            seen_bibcodes.add(bibcode)
        arxiv_id = row.get("arxiv_id", "")
        if arxiv_id and not ARXIV_PATTERN.fullmatch(arxiv_id):
            _issue(result, "error", table, index, "arxiv_id", "has an invalid basic arXiv identifier format")


def _validate_relationships(tables: dict[str, TableData], schema: dict[str, Any], result: ValidationResult) -> None:
    identifiers: dict[str, set[str]] = {}
    for name, table in tables.items():
        key = schema["tables"][name].get("primary_key")
        identifiers[name] = {row.get(key, "") for row in table.rows if key and not _is_empty(row.get(key))}
    for name, table in tables.items():
        for field, field_definition in schema["tables"][name]["fields"].items():
            foreign_key = field_definition.get("foreign_key")
            if not foreign_key or field not in table.headers:
                continue
            foreign_table, _ = foreign_key.split(".", 1)
            for index, row in enumerate(table.rows, start=2):
                value = row.get(field, "")
                if value and value not in identifiers[foreign_table]:
                    _issue(result, "error", table, index, field, f"references missing {foreign_key} value {value!r}")


def _validate_aliases(table: TableData, result: ValidationResult) -> None:
    aliases: dict[str, set[str]] = {}
    pairs: set[tuple[str, str]] = set()
    for index, row in enumerate(table.rows, start=2):
        source_id, alias = row.get("source_id", ""), row.get("alias", "")
        if not source_id or not alias:
            continue
        key = (source_id, alias.casefold())
        if key in pairs:
            _issue(result, "error", table, index, "alias", f"duplicate alias {alias!r} for source {source_id!r}")
        pairs.add(key)
        aliases.setdefault(alias.casefold(), set()).add(source_id)
    for alias, sources in aliases.items():
        if len(sources) > 1:
            _issue(result, "warning", table, None, "alias", f"ambiguous alias {alias!r} is shared by {', '.join(sorted(sources))}; manual review required")


def validate_catalog(root: Path | None = None, schema_path: Path | None = None) -> ValidationResult:
    """Validate catalogue CSVs below *root* without changing any files."""
    root = root or repository_root()
    schema = load_schema(schema_path)
    result = ValidationResult()
    tables = {
        name: _read_table(name, definition, root, result)
        for name, definition in schema["tables"].items()
    }
    for name, table in tables.items():
        definition = schema["tables"][name]
        _validate_headers(table, definition, result)
        _validate_field_values(table, definition, result)
        _validate_primary_keys(table, definition, result)
    _validate_source_geometry(tables["sources"], result, float(schema["coordinate_policy"]["tolerance_arcsec"]))
    _validate_measurements(tables["measurements"], result)
    _validate_references(tables["references"], result)
    _validate_relationships(tables, schema, result)
    _validate_aliases(tables["aliases"], result)
    return result

