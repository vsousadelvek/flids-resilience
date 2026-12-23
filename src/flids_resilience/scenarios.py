"""Small demonstration scenario runner built on the experiment API."""

from __future__ import annotations

import copy
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from .simulator import run_federated_experiment
from .utils import deep_merge, ensure_directory, write_json

DEMO_SCENARIOS: dict[str, dict[str, Any]] = {
    "no_attack_fedavg": {
        "experiment": {"name": "demo-no-attack-fedavg"},
        "attack": {"enabled": False, "compromised_clients": 0},
        "aggregation": {"name": "fedavg"},
        "baseline": {"enabled": False},
    },
    "constrained_attack_fedavg": {
        "experiment": {"name": "demo-constrained-attack-fedavg"},
        "attack": {
            "enabled": True,
            "compromised_clients": 1,
            "strategy": "constrain_and_scale",
        },
        "aggregation": {"name": "fedavg"},
        "baseline": {"enabled": True},
    },
    "constrained_attack_trimmed_mean": {
        "experiment": {"name": "demo-constrained-attack-trimmed-mean"},
        "attack": {
            "enabled": True,
            "compromised_clients": 1,
            "strategy": "constrain_and_scale",
        },
        "aggregation": {"name": "trimmed_mean", "trim_fraction": 0.2},
        "baseline": {"enabled": True},
    },
}


def run_demo_scenarios(
    base_config: Mapping[str, Any],
    output_root: str | Path,
    scenario_names: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Run a compact comparison of benign, vulnerable, and robust scenarios."""
    names = list(scenario_names or DEMO_SCENARIOS)
    unknown = sorted(set(names) - set(DEMO_SCENARIOS))
    if unknown:
        raise ValueError(f"unknown demo scenarios: {unknown}")
    output_root = ensure_directory(output_root)
    results: dict[str, Any] = {}

    for name in names:
        config = copy.deepcopy(dict(base_config))
        config = deep_merge(config, DEMO_SCENARIOS[name])
        config["experiment"]["write_outputs"] = True
        scenario_output = output_root / name
        summary = run_federated_experiment(
            config,
            output_dir=str(scenario_output),
            write_outputs=True,
        )
        final = summary["attack"]["final"]
        results[name] = {
            "run_dir": summary.get("output_paths", {}).get("run_dir"),
            "final_accuracy": final["clean"]["accuracy"],
            "final_macro_f1": final["clean"]["macro_f1"],
            "final_bsr": final["backdoor"]["bsr"],
            "cad_macro_f1": summary.get("cad", {}).get("macro_f1_drop"),
            "detection_recall": summary["attack"].get("detection_overall", {}).get("recall"),
        }

    index = {
        "scenario_count": len(results),
        "scenarios": results,
        "note": "demonstration uses local synthetic data only",
    }
    index_path = output_root / "demo_index.json"
    write_json(index, index_path)
    index["index_path"] = str(index_path)
    return index
