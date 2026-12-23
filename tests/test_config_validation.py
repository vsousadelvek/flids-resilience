import copy

import pytest

from flids_resilience.cli import main
from flids_resilience.config import DEFAULT_CONFIG, validate_config


def _config(**overrides):
    config = copy.deepcopy(DEFAULT_CONFIG)
    for dotted_key, value in overrides.items():
        section, key = dotted_key.split(".", 1)
        config[section][key] = value
    return config


def test_default_config_is_valid():
    validate_config(copy.deepcopy(DEFAULT_CONFIG))


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"attack.constraint_factor": 0.0}, "constraint_factor"),
        ({"attack.trigger_values": [float("nan"), 1.0, 2.0]}, "trigger_values"),
        ({"evaluation.backdoor_sample_limit": 0}, "backdoor_sample_limit"),
        ({"system.torch_threads": 0}, "torch_threads"),
        ({"model.dropout": 1.0}, "dropout"),
        ({"federation.num_clients": 2.5}, "num_clients"),
        ({"data.n_samples": 100.5}, "n_samples"),
        ({"data.class_proportions": [float("nan"), 0.25, 0.25, 0.25, 0.25]}, "class_proportions"),
        ({"aggregation.clip_norm": float("inf")}, "clip_norm"),
        ({"attack.enabled": "true"}, "attack.enabled"),
        ({"experiment.seed": -1}, "experiment.seed"),
        ({"experiment.seed": 2**32}, "experiment.seed"),
    ],
)
def test_config_rejects_invalid_scalar_values(overrides, message):
    config = _config(**overrides)
    with pytest.raises(ValueError, match=message):
        validate_config(config)


def test_config_rejects_impossible_krum_neighborhood():
    config = _config()
    config["aggregation"]["name"] = "krum"
    config["aggregation"]["num_byzantine"] = 3
    config["federation"]["clients_per_round"] = 5
    with pytest.raises(ValueError, match="Krum neighbor"):
        validate_config(config)


def test_config_rejects_mismatched_explicit_compromised_ids():
    config = _config()
    config["attack"]["compromised_clients"] = 2
    config["attack"]["compromised_client_ids"] = [0]
    with pytest.raises(ValueError, match="length must match"):
        validate_config(config)


def test_config_rejects_duplicate_trigger_feature_indices():
    config = _config()
    config["attack"]["trigger_features"] = [0, 0, 2]
    with pytest.raises(ValueError, match="duplicate indices"):
        validate_config(config)


def test_config_rejects_missing_required_key_with_clear_error():
    config = _config()
    del config["data"]["n_samples"]
    with pytest.raises(ValueError, match="missing required keys"):
        validate_config(config)


def test_cli_returns_clean_error_for_missing_config(capsys):
    exit_code = main(["run-experiment", "--config", "does-not-exist.yaml"])
    captured = capsys.readouterr()
    assert exit_code == 2
    assert "flids-resilience: error:" in captured.err
