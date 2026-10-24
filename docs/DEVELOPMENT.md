# Development

Use Python 3.11 or later. Install the editable package with development
dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python scripts/validate.py
python scripts/build.py --build-date 2026-10-24
python -m pytest
```

`scripts/validate.py` accepts an optional `--root PATH` for validating a
catalogue tree in tests or a staging checkout. It is read-only, emits
file/row/field diagnostics, and exits nonzero when errors are present.

`scripts/build.py` always validates first. It writes `catalog.json`, per-source
JSON files, `downloads/catalog.csv`, and `metadata.json` to `website/data/` by
default. Its only variable output is `metadata.json.build_date`; use
`--build-date YYYY-MM-DD` or `SOURCE_DATE_EPOCH` for reproducible builds.

Preview the static website after building with:

```bash
python -m http.server 8000 --directory website
```

Open `http://localhost:8000` in a browser. The homepage and catalogue fetch
their generated data with relative paths, so they work under a GitHub Pages
project subpath. The source-detail page loads `data/sources/<source_id>.json`
and uses Aladin Lite with external sky-survey services; it shows a fallback
when those services cannot load.

## Continuous integration and deployment

Pull requests and pushes to `main` run validation, pytest, and the data build.
The Pages workflow repeats validation and build before uploading `website/` as
the Pages artifact. In GitHub repository settings, choose **GitHub Actions**
as the Pages source; no access tokens or runtime secrets are required.

Production catalogue CSV files must be UTF-8 and use the headers declared in
`data/schema/fields.yaml`. Do not manually add generated files to
`website/data/`.

