from __future__ import annotations

from snrcancat.schema import repository_root


WEBSITE = repository_root() / "website"


def _read(relative_path: str) -> str:
    return (WEBSITE / relative_path).read_text(encoding="utf-8")


def test_catalogue_pages_and_assets_are_present() -> None:
    for path in ("index.html", "catalog.html", "source.html", "css/style.css", "js/app.js", "js/catalog.js", "js/source.js", "js/aladin.js"):
        assert (WEBSITE / path).is_file(), f"missing website asset: {path}"


def test_homepage_loads_generated_counts_without_hard_coding_them() -> None:
    homepage = _read("index.html")
    app = _read("js/app.js")
    assert 'id="source-count"' in homepage
    assert 'id="candidate-count"' in homepage
    assert 'id="database-version"' in homepage
    assert 'loadJson("data/catalog.json")' in app
    assert 'loadJson("data/metadata.json")' in app


def test_catalogue_has_required_controls_and_safe_dom_rendering() -> None:
    page = _read("catalog.html")
    script = _read("js/catalog.js")
    for identifier in ("catalogue-search", "status-filter", "morphology-filter", "reset-filters", "export-csv"):
        assert f'id="{identifier}"' in page
    assert "textContent = source.primary_name" in script
    assert "encodeURIComponent(source.source_id)" in script
    assert ".replace(/[−–—]/g, \"-\")" in script
    assert ".replace(/\\s*([+-])\\s*/g, \"$1\")" in script
    assert "source.html?id=" in script


def test_website_uses_relative_generated_data_paths() -> None:
    for script_path in ("js/app.js", "js/catalog.js"):
        script = _read(script_path)
        assert "data/" in script
        assert 'fetch("/data/' not in script


def test_source_detail_page_preserves_provenance_and_has_sky_viewer_fallback() -> None:
    page = _read("source.html")
    script = _read("js/source.js")
    aladin = _read("js/aladin.js")
    for identifier in ("general-information", "classifications-body", "measurements-body", "evidence-groups", "observations-body", "references-list", "aladin-fallback"):
        assert f'id="{identifier}"' in page
    assert "AladinLite" in page
    assert "encodeURIComponent(id)" in script
    assert "ui.adsabs.harvard.edu" in script
    assert "https://doi.org" in script
    assert "textContent" in script
    assert "window.A" in aladin
    assert "fallback.hidden = false" in aladin
