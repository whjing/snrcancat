from __future__ import annotations

from snrcancat.schema import repository_root


WORKFLOWS = repository_root() / ".github/workflows"


def test_validation_workflow_runs_validation_tests_build_and_output_check() -> None:
    workflow = (WORKFLOWS / "validate.yml").read_text(encoding="utf-8")
    for required in ("pull_request:", "branches: [main]", "python scripts/validate.py", "python -m pytest", "python scripts/build.py", "website/data/catalog.json"):
        assert required in workflow
    assert "contents: read" in workflow


def test_deployment_workflow_uses_official_pages_actions_and_least_privilege() -> None:
    workflow = (WORKFLOWS / "deploy.yml").read_text(encoding="utf-8")
    for required in ("actions/configure-pages@v5", "actions/upload-pages-artifact@v3", "actions/deploy-pages@v4", "path: website", "pages: write", "id-token: write"):
        assert required in workflow


def test_pull_request_template_requests_scientific_and_technical_evidence() -> None:
    template = (repository_root() / ".github/PULL_REQUEST_TEMPLATE.md").read_text(encoding="utf-8")
    for required in ("Sources and records changed", "References added or used", "Scientific justification", "python scripts/validate.py", "scientific review"):
        assert required in template
