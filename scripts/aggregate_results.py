"""Aggregate experiment summaries without installing the package."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from flids_resilience.cli import main

if __name__ == "__main__":
    raise SystemExit(main(["aggregate-results", *sys.argv[1:]]))
