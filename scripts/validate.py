#!/usr/bin/env python3
"""Validate snrcancat catalogue CSV files without modifying them."""

from __future__ import annotations

import argparse
from pathlib import Path

from snrcancat.validation import validate_catalog


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=None, help="Catalogue repository root (default: this checkout)")
    args = parser.parse_args()
    result = validate_catalog(args.root)
    if result.report():
        print(result.report())
    if result.valid:
        print("Catalogue validation passed.")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
