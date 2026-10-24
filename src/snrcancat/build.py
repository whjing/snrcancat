"""Validated, deterministic CSV-to-JSON build pipeline."""

from __future__ import annotations

import csv
import json
import os
import shutil
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import yaml

from snrcancat import __version__
from snrcancat.schema import load_schema, repository_root
from snrcancat.validation import ValidationResult, validate_catalog


class BuildError(RuntimeError):
    """Raised when invalid input or build configuration prevents generation."""


class ValidationBuildError(BuildError):
    """Raised when catalogue validation fails before any output is written."""

    def __init__(self, result: ValidationResult) -> None:
        self.result = result
        super().__init__(result.report() or "catalogue validation failed")


def _load_rows(root: Path, schema: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    tables: dict[str, list[dict[str, Any]]] = {}
    for name, definition in schema["tables"].items():
        fields = definition["fields"]
        with (root / definition["file"]).open(encoding="utf-8", newline="") as stream:
            rows: list[dict[str, Any]] = []
            for raw_row in csv.DictReader(stream):
                row: dict[str, Any] = {}
                for field, field_definition in fields.items():
                    value = raw_row.get(field, "")
                    if value is None or not value.strip():
                        row[field] = None
                    elif field_definition["type"] == "float":
                        row[field] = float(value)
                    elif field_definition["type"] == "integer":
                        row[field] = int(value)
                    else:
                        row[field] = value
                rows.append(row)
        primary_key = definition.get("primary_key")
        if primary_key:
            rows.sort(key=lambda row: str(row[primary_key]))
        tables[name] = rows
    return tables


def _load_adopted_classifications(root: Path, tables: dict[str, list[dict[str, Any]]]) -> dict[str, str]:
    path = root / "data/schema/adopted_classifications.yaml"
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as stream:
        document = yaml.safe_load(stream) or {}
    mapping = document.get("adopted_classifications", {})
    if not isinstance(mapping, dict) or not all(isinstance(key, str) and isinstance(value, str) for key, value in mapping.items()):
        raise BuildError("adopted_classifications.yaml: adopted_classifications must be a mapping of string IDs")
    source_ids = {row["source_id"] for row in tables["sources"]}
    classifications = {row["classification_id"]: row for row in tables["classifications"]}
    for source_id, classification_id in mapping.items():
        if source_id not in source_ids:
            raise BuildError(f"adopted_classifications.yaml: unknown source_id {source_id!r}")
        classification = classifications.get(classification_id)
        if classification is None:
            raise BuildError(f"adopted_classifications.yaml: unknown classification_id {classification_id!r}")
        if classification["source_id"] != source_id:
            raise BuildError(f"adopted_classifications.yaml: {classification_id!r} does not belong to {source_id!r}")
    return dict(sorted(mapping.items()))


def _write_json(path: Path, document: Any) -> None:
    path.write_text(
        json.dumps(document, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def _build_date(explicit_date: str | None) -> str:
    if explicit_date is not None:
        try:
            return date.fromisoformat(explicit_date).isoformat()
        except ValueError as error:
            raise BuildError("build date must use ISO-8601 YYYY-MM-DD format") from error
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch is not None:
        try:
            return datetime.fromtimestamp(int(epoch), tz=UTC).date().isoformat()
        except ValueError as error:
            raise BuildError("SOURCE_DATE_EPOCH must be an integer Unix timestamp") from error
    return datetime.now(tz=UTC).date().isoformat()


def _group_rows(rows: list[dict[str, Any]], key: str) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(str(row[key]), []).append(row)
    return grouped


def _compact_source(source: dict[str, Any], aliases: list[dict[str, Any]], adopted: dict[str, Any] | None) -> dict[str, Any]:
    return {
        "source_id": source["source_id"],
        "primary_name": source["primary_name"],
        "host_galaxy": source["host_galaxy"],
        "ra_deg": source["ra_deg"],
        "dec_deg": source["dec_deg"],
        "glon_deg": source["glon_deg"],
        "glat_deg": source["glat_deg"],
        "major_arcmin": source["major_arcmin"],
        "minor_arcmin": source["minor_arcmin"],
        "aliases": [row["alias"] for row in aliases],
        "adopted_status": adopted["status"] if adopted else None,
        "adopted_morphology": adopted["morphology"] if adopted else None,
        "detail_url": f"source.html?id={source['source_id']}",
    }


def _download_rows(compact_sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "source_id": source["source_id"],
            "primary_name": source["primary_name"],
            "aliases": " | ".join(source["aliases"]),
            "host_galaxy": source["host_galaxy"],
            "ra_deg": source["ra_deg"],
            "dec_deg": source["dec_deg"],
            "glon_deg": source["glon_deg"],
            "glat_deg": source["glat_deg"],
            "major_arcmin": source["major_arcmin"],
            "minor_arcmin": source["minor_arcmin"],
            "adopted_status": source["adopted_status"],
            "adopted_morphology": source["adopted_morphology"],
        }
        for source in compact_sources
    ]


def _write_download(path: Path, rows: list[dict[str, Any]]) -> None:
    fieldnames = [
        "source_id", "primary_name", "aliases", "host_galaxy", "ra_deg", "dec_deg",
        "glon_deg", "glat_deg", "major_arcmin", "minor_arcmin", "adopted_status", "adopted_morphology",
    ]
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build_catalog(
    root: Path | None = None,
    output_dir: Path | None = None,
    build_date: str | None = None,
) -> Path:
    """Validate and generate compact catalogue, detail documents, downloads, and metadata.

    ``build_date`` is intentionally the sole variable build datum. Supply it or
    ``SOURCE_DATE_EPOCH`` when byte-for-byte reproducibility is required.
    """
    root = root or repository_root()
    result = validate_catalog(root)
    if not result.valid:
        raise ValidationBuildError(result)
    schema = load_schema()
    tables = _load_rows(root, schema)
    adopted_ids = _load_adopted_classifications(root, tables)
    output_dir = output_dir or root / "website/data"

    classifications = {row["classification_id"]: row for row in tables["classifications"]}
    grouped = {
        "aliases": _group_rows(tables["aliases"], "source_id"),
        "classifications": _group_rows(tables["classifications"], "source_id"),
        "measurements": _group_rows(tables["measurements"], "source_id"),
        "evidence": _group_rows(tables["evidence"], "source_id"),
        "observations": _group_rows(tables["observations"], "source_id"),
    }
    references = {row["reference_id"]: row for row in tables["references"]}
    compact_sources = [
        _compact_source(source, grouped["aliases"].get(source["source_id"], []), classifications.get(adopted_ids.get(source["source_id"], "")))
        for source in tables["sources"]
    ]

    details: dict[str, dict[str, Any]] = {}
    for source in tables["sources"]:
        source_id = source["source_id"]
        related = {name: grouped[name].get(source_id, []) for name in grouped if name != "aliases"}
        reference_ids = {source["position_ref_id"]}
        if source["size_ref_id"]:
            reference_ids.add(source["size_ref_id"])
        for alias in grouped["aliases"].get(source_id, []):
            reference_ids.add(alias["reference_id"])
        for records in related.values():
            for record in records:
                reference_id = record.get("reference_id")
                if reference_id:
                    reference_ids.add(reference_id)
        details[source_id] = {
            "source": source,
            "aliases": grouped["aliases"].get(source_id, []),
            "adopted_classification": classifications.get(adopted_ids.get(source_id, "")),
            "classifications": related["classifications"],
            "measurements": related["measurements"],
            "evidence": related["evidence"],
            "observations": related["observations"],
            "references": [references[reference_id] for reference_id in sorted(reference_ids)],
        }

    # Validation and all configuration checks occur before deleting stale generated output.
    sources_dir = output_dir / "sources"
    downloads_dir = output_dir / "downloads"
    if sources_dir.exists():
        shutil.rmtree(sources_dir)
    if downloads_dir.exists():
        shutil.rmtree(downloads_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    sources_dir.mkdir()
    downloads_dir.mkdir()
    _write_json(output_dir / "catalog.json", {"schema_version": schema["schema_version"], "sources": compact_sources})
    for source_id, detail in details.items():
        _write_json(sources_dir / f"{source_id}.json", detail)
    _write_download(downloads_dir / "catalog.csv", _download_rows(compact_sources))
    candidate_count = sum(source["adopted_status"] in {"probable", "possible"} for source in compact_sources)
    _write_json(
        output_dir / "metadata.json",
        {
            "schema_version": schema["schema_version"],
            "database_version": __version__,
            "build_date": _build_date(build_date),
            "source_count": len(compact_sources),
            "candidate_count": candidate_count,
        },
    )
    return output_dir
