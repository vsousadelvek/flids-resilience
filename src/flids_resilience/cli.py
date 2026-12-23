"""Command-line interface for local FLIDS resilience experiments."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from .config import load_config, overrides_from_pairs
from .data import make_synthetic_dataset, save_dataset
from .reporting import aggregate_run_summaries
from .scenarios import DEMO_SCENARIOS, run_demo_scenarios
from .simulator import run_federated_experiment
from .utils import json_safe


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="flids-resilience",
        description="Controlled local benchmark for federated NIDS resilience.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare = subparsers.add_parser("prepare-data", help="generate a synthetic dataset")
    prepare.add_argument("--output", required=True, help="output directory for dataset files")
    prepare.add_argument("--samples", type=int, default=5000, help="total synthetic samples")
    prepare.add_argument("--seed", type=int, default=42, help="generation seed")
    prepare.add_argument("--test-fraction", type=float, default=0.25, help="held-out fraction")

    run = subparsers.add_parser("run-experiment", help="run one configured experiment")
    run.add_argument("--config", required=True, help="YAML configuration path")
    run.add_argument("--output", default=None, help="override experiment output directory")
    run.add_argument(
        "--set",
        dest="overrides",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="dotted configuration override; may be repeated",
    )

    aggregate = subparsers.add_parser("aggregate-results", help="aggregate run summaries")
    aggregate.add_argument("--runs-dir", required=True, help="directory containing run subdirectories")
    aggregate.add_argument("--output", default=None, help="aggregation output directory")

    demo = subparsers.add_parser("demo-scenarios", help="run compact demonstration scenarios")
    demo.add_argument("--config", required=True, help="base YAML configuration path")
    demo.add_argument("--output", required=True, help="demonstration output directory")
    demo.add_argument(
        "--scenario",
        action="append",
        choices=sorted(DEMO_SCENARIOS),
        default=None,
        help="scenario to run; repeat to select several",
    )
    demo.add_argument("--quick", action="store_true", help="reduce samples and rounds for a fast check")
    return parser


def _print_json(data: object) -> None:
    print(json.dumps(json_safe(data), indent=2, ensure_ascii=False, allow_nan=False))


def prepare_data_command(args: argparse.Namespace) -> int:
    if int(args.samples) < 100:
        raise ValueError("--samples must be at least 100")
    if not 0.05 < float(args.test_fraction) < 0.9:
        raise ValueError("--test-fraction must be in the interval (0.05, 0.9)")
    if int(args.seed) < 0 or int(args.seed) >= 2**32:
        raise ValueError("--seed must be in [0, 2**32)")
    dataset = make_synthetic_dataset(
        n_samples=args.samples,
        test_fraction=args.test_fraction,
        seed=args.seed,
    )
    paths = save_dataset(
        dataset,
        args.output,
        generation={
            "generator": "make_synthetic_dataset",
            "n_samples": int(args.samples),
            "seed": int(args.seed),
            "test_fraction": float(args.test_fraction),
        },
    )
    _print_json(
        {
            "arrays": paths["arrays"],
            "metadata": paths["metadata"],
            "train_samples": len(dataset.y_train),
            "test_samples": len(dataset.y_test),
            "generation": {
                "n_samples": int(args.samples),
                "seed": int(args.seed),
                "test_fraction": float(args.test_fraction),
            },
        }
    )
    return 0


def run_experiment_command(args: argparse.Namespace) -> int:
    overrides = overrides_from_pairs(args.overrides)
    config = load_config(args.config, overrides=overrides)
    summary = run_federated_experiment(config, output_dir=args.output)
    final = summary["attack"]["final"]
    _print_json(
        {
            "run_dir": summary.get("output_paths", {}).get("run_dir"),
            "final_accuracy": final["clean"]["accuracy"],
            "final_macro_f1": final["clean"]["macro_f1"],
            "final_weighted_f1": final["clean"]["weighted_f1"],
            "final_bsr": final["backdoor"]["bsr"],
            "cad": summary.get("cad", {}),
            "detection_overall": summary["attack"].get("detection_overall", {}),
        }
    )
    return 0


def aggregate_results_command(args: argparse.Namespace) -> int:
    result = aggregate_run_summaries(args.runs_dir, output_dir=args.output)
    _print_json({"run_count": result["run_count"], "csv": result["csv"], "json": result["json"]})
    return 0


def demo_scenarios_command(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    if args.quick:
        config["data"]["n_samples"] = min(int(config["data"]["n_samples"]), 800)
        config["federation"]["rounds"] = min(int(config["federation"]["rounds"]), 2)
        config["federation"]["local_epochs"] = 1
    result = run_demo_scenarios(
        config,
        output_root=args.output,
        scenario_names=args.scenario,
    )
    _print_json(result)
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "prepare-data":
            return prepare_data_command(args)
        if args.command == "run-experiment":
            return run_experiment_command(args)
        if args.command == "aggregate-results":
            return aggregate_results_command(args)
        if args.command == "demo-scenarios":
            return demo_scenarios_command(args)
    except (ValueError, OSError) as exc:
        print(f"flids-resilience: error: {exc}", file=sys.stderr)
        return 2
    parser.error(f"unsupported command: {args.command}")
    return 2


def prepare_data_entry() -> int:
    return main(["prepare-data", *sys.argv[1:]])


def run_experiment_entry() -> int:
    return main(["run-experiment", *sys.argv[1:]])


def aggregate_results_entry() -> int:
    return main(["aggregate-results", *sys.argv[1:]])


def demo_scenarios_entry() -> int:
    return main(["demo-scenarios", *sys.argv[1:]])


if __name__ == "__main__":
    raise SystemExit(main())
