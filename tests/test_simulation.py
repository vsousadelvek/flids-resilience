import csv
import json
from pathlib import Path

import pytest

from flids_resilience.config import load_config
from flids_resilience.reporting import aggregate_run_summaries, write_experiment_outputs
from flids_resilience.simulator import run_federated_experiment
from flids_resilience.utils import write_json


def _small_config():
    return load_config(
        overrides={
            "experiment": {"name": "pytest-smoke", "seed": 11, "write_outputs": True},
            "data": {"n_samples": 500, "test_fraction": 0.25},
            "model": {"hidden_dims": [16, 8], "learning_rate": 0.04},
            "federation": {
                "num_clients": 5,
                "rounds": 1,
                "local_epochs": 1,
                "batch_size": 64,
                "partition": "iid",
                "clients_per_round": 5,
            },
            "attack": {
                "enabled": True,
                "compromised_clients": 1,
                "strategy": "scaling",
                "poison_fraction": 0.2,
                "update_scale": 2.0,
            },
            "aggregation": {"name": "fedavg"},
            "baseline": {"enabled": True},
            "evaluation": {"backdoor_sample_limit": 100},
        }
    )


def test_federated_experiment_end_to_end(tmp_path: Path):
    summary = run_federated_experiment(
        _small_config(),
        output_dir=str(tmp_path),
        write_outputs=True,
    )

    assert summary["schema"] == "flids-resilience-summary-v1"
    assert summary["environment"]["package_version"]
    assert summary["environment"]["python_version"]
    assert summary["environment"]["torch_threads"] >= 1
    assert summary["dataset"]["source"]["type"] == "synthetic_inmemory"
    assert summary["dataset"]["source"]["generation"]["effective_generation_seed"] == 112
    assert len(summary["attack"]["rounds"]) == 1
    assert summary["baseline"] is not None
    assert summary["cad"]["available"] is True
    assert summary["attack"]["initial"] == summary["baseline"]["initial"]
    for attack_round, baseline_round in zip(summary["attack"]["rounds"], summary["baseline"]["rounds"]):
        assert attack_round["participating_client_ids"] == baseline_round["participating_client_ids"]
    assert len(summary["attack"]["client_metrics"]) == 5
    assert 0.0 <= summary["attack"]["final"]["backdoor"]["bsr"] <= 1.0
    assert 0.0 <= summary["attack"]["final"]["clean"]["macro_f1"] <= 1.0
    assert summary["attack"]["communication"]["total_bytes"] > 0

    run_dir = Path(summary["output_paths"]["run_dir"])
    assert (run_dir / "summary.json").exists()
    assert (run_dir / "round_metrics.csv").exists()
    assert (run_dir / "baseline_round_metrics.csv").exists()
    assert (run_dir / "config_resolved.yaml").exists()
    expected_path_keys = {
        "run_dir",
        "config_resolved",
        "summary",
        "round_metrics_json",
        "round_metrics_csv",
        "client_metrics_csv",
        "dataset_profile",
        "baseline_round_metrics_json",
        "baseline_round_metrics_csv",
    }
    assert expected_path_keys.issubset(summary["output_paths"])
    for key in expected_path_keys - {"run_dir"}:
        assert Path(summary["output_paths"][key]).exists(), key

    aggregated = aggregate_run_summaries(tmp_path, output_dir=tmp_path / "aggregate")
    row = aggregated["rows"][0]
    assert row["cad_weighted_f1"] is not None
    assert row["detection_tp"] is not None
    assert row["fairness_macro_f1_gap"] is not None
    assert row["communication_total_mebibytes"] is not None


def test_federated_experiment_is_reproducible_without_output_writes(tmp_path: Path):
    config = _small_config()
    config["experiment"]["write_outputs"] = False
    first = run_federated_experiment(config, output_dir=str(tmp_path), write_outputs=False)
    second = run_federated_experiment(config, output_dir=str(tmp_path), write_outputs=False)
    assert first == second


def test_smoke_and_research_configs_are_valid():
    root = Path(__file__).resolve().parents[1]
    smoke = load_config(root / "configs" / "smoke.yaml")
    research = load_config(root / "configs" / "research_template.yaml")
    assert smoke["federation"]["num_clients"] == 5
    assert research["matrix"]["compromised_clients"] == [0, 1, 2, 3]


def test_aggregate_rejects_unsupported_summary_schema(tmp_path: Path):
    run_dir = tmp_path / "bad-run"
    run_dir.mkdir()
    (run_dir / "summary.json").write_text(
        json.dumps({"schema": "unsupported", "attack": {}, "cad": {}}),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unsupported or missing summary schema"):
        aggregate_run_summaries(tmp_path)


def test_write_json_rejects_nonfinite_values(tmp_path: Path):
    with pytest.raises(ValueError, match="Out of range float values"):
        write_json({"bad": float("nan")}, tmp_path / "bad.json")


def test_round_metrics_preserves_benign_primary_mode(tmp_path: Path):
    summary = {
        "attack": {
            "mode": "benign_baseline",
            "rounds": [{"round": 1, "participating_client_ids": [0]}],
        },
        "dataset": {},
    }
    write_experiment_outputs(tmp_path, {}, summary)
    with (tmp_path / "round_metrics.csv").open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows[0]["mode"] == "benign_baseline"
