#!/usr/bin/env python3
"""Validate and build snrcancat website data."""

from __future__ import annotations

import argparse
from pathlib import Path

from snrcancat.build import BuildError, ValidationBuildError, build_catalog


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=None, help="Catalogue repository root")
    parser.add_argument("--output-dir", type=Path, default=None, help="Generated data directory")
    parser.add_argument("--build-date", help="ISO-8601 date for reproducible metadata")
    args = parser.parse_args()
    try:
        output = build_catalog(args.root, args.output_dir, args.build_date)
    except ValidationBuildError as error:
        print(error)
        return 1
    except BuildError as error:
        print(f"Build error: {error}")
        return 1
    print(f"Built website data in {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
