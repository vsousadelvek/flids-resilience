from pathlib import Path

from flids_resilience.config import load_config
from flids_resilience.simulator import run_federated_experiment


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
    assert len(summary["attack"]["rounds"]) == 1
    assert summary["baseline"] is not None
    assert summary["cad"]["available"] is True
    assert len(summary["attack"]["client_metrics"]) == 5
    assert 0.0 <= summary["attack"]["final"]["backdoor"]["bsr"] <= 1.0
    assert 0.0 <= summary["attack"]["final"]["clean"]["macro_f1"] <= 1.0
    assert summary["attack"]["communication"]["total_bytes"] > 0

    run_dir = Path(summary["output_paths"]["run_dir"])
    assert (run_dir / "summary.json").exists()
    assert (run_dir / "round_metrics.csv").exists()
    assert (run_dir / "baseline_round_metrics.csv").exists()
    assert (run_dir / "config_resolved.yaml").exists()


def test_smoke_and_research_configs_are_valid():
    root = Path(__file__).resolve().parents[1]
    smoke = load_config(root / "configs" / "smoke.yaml")
    research = load_config(root / "configs" / "research_template.yaml")
    assert smoke["federation"]["num_clients"] == 5
    assert research["matrix"]["compromised_clients"] == [0, 1, 2, 3]
