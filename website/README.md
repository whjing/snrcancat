# Website

This directory contains the static homepage and searchable catalogue view.
Run the data build before previewing it:

```bash
python scripts/build.py
python -m http.server 8000 --directory website
```

The homepage and catalogue use relative generated-data paths so they can be
served under a GitHub Pages project subpath. Files beneath `website/data/` are
generated and must not be edited manually. Source-detail pages load their
generated JSON records and use Aladin Lite when coordinates are available.

