# snrcancat

snrcancat is a planned, literature-based database of Galactic supernova
remnants (SNRs) and SNR candidates. Its data model keeps reported
classifications and measurements separate, and attaches published evidence to
its bibliographic provenance.

This repository is at Milestone 6: it provides an empty, documented data
schema; validation and build tools; a static catalogue and source-detail
website; and GitHub Actions automation for validation and Pages deployment.
It intentionally contains no astronomical source records, measurements,
classifications, or bibliographic metadata.

## Scientific principles

- Preserve source provenance and historical classifications.
- Keep observations, evidence, and interpretation distinct.
- Use stable internal identifiers rather than names as primary keys.
- Never treat absent evidence as a non-detection.

## Installation

Python 3.11 or later is required. Create an isolated environment, then install
the package and development tools:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

The project declares bounded dependencies for Astropy, pandas, PyYAML, and
pytest, which support validation, deterministic builds, and testing.

## Local development

Run validation, build website data, and execute the test suite:

```bash
python scripts/validate.py
python scripts/build.py
python -m pytest
```

The production CSV files in `data/catalog/` are intentionally header-only.
The validator checks CSV headers, required values, identifiers, foreign keys,
coordinates, controlled vocabularies, measurement units, and basic
bibliographic formats. The build produces `catalog.json`, source-detail JSON,
a catalogue CSV download, and metadata under `website/data/`. Do not manually
edit generated files in that directory.

Preview the static site locally after a build:

```bash
python -m http.server 8000 --directory website
```

Then open `http://localhost:8000`. Source links open provenance-preserving
detail pages and include an Aladin Lite sky viewer when a source has
coordinates.

For byte-for-byte reproducible build metadata, supply a date explicitly:

```bash
python scripts/build.py --build-date 2026-10-24
```

## Data and citations

See [the data model](docs/DATA_MODEL.md) and
[data policy](docs/DATA_POLICY.md) before contributing records. Cite the
software using [CITATION.cff](CITATION.cff). This project currently has no
release DOI and does not claim an associated publication.

## Contributing and deployment

Read [CONTRIBUTING.md](CONTRIBUTING.md) and
[the development guide](docs/DEVELOPMENT.md). Enable GitHub Pages with the
GitHub Actions source in repository settings to activate the included deploy
workflow.

