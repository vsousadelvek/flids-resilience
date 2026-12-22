"""Aggregate experiment summaries without installing the package."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from flids_resilience.cli import main


if __name__ == "__main__":
    raise SystemExit(main(["aggregate-results", *sys.argv[1:]]))
