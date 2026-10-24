from __future__ import annotations

import shutil
from pathlib import Path

import pytest


@pytest.fixture
def catalog_root(tmp_path: Path) -> Path:
    """Copy the explicitly fictional valid catalogue fixture for a test."""
    source = Path(__file__).parent / "fixtures" / "valid_catalog"
    destination = tmp_path / "catalogue"
    shutil.copytree(source, destination)
    return destination

