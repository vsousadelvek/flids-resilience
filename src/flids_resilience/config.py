"""Configuration loading and validation for local resilience experiments."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any, Iterable, Mapping

from .utils import deep_merge, load_yaml_file, parse_scalar


DEFAULT_CONFIG: dict[str, Any] = {
    "experiment": {
        "name": "flids-experiment",
        "seed": 42,
        "output_dir": "runs",
        "write_outputs": True,
    },
    "data": {
        "dataset_path": None,
        "n_samples": 5000,
        "test_fraction": 0.25,
        "class_proportions": [0.50, 0.15, 0.15, 0.10, 0.10],
        "normalize": True,
    },
    "model": {
        "hidden_dims": [32, 16],
        "dropout": 0.0,
        "learning_rate": 0.05,
        "weight_decay": 0.0001,
    },
    "federation": {
        "num_clients": 5,
        "rounds": 10,
        "local_epochs": 2,
        "batch_size": 64,
        "partition": "iid",
        "dirichlet_alpha": 0.5,
        "clients_per_round": 5,
    },
    "attack": {
        "enabled": False,
        "compromised_clients": 0,
        "compromised_client_ids": None,
        "strategy": "scaling",
        "poison_fraction": 0.25,
        "target_class": 0,
        "trigger_features": [0, 2, 7],
        "trigger_values": [2.5, -2.0, 2.0],
        "update_scale": 3.0,
        "replacement_scale": 1.0,
        "constraint_factor": 1.2,
    },
    "aggregation": {
        "name": "fedavg",
        "clip_norm": None,
        "trim_fraction": 0.2,
        "num_byzantine": 1,
        "multi_krum_count": None,
    },
    "baseline": {
        "enabled": True,
    },
    "detection": {
        "enabled": True,
        "z_threshold": 2.5,
    },
    "evaluation": {
        "backdoor_sample_limit": 512,
    },
    "system": {
        "torch_threads": 1,
    },
}

ATTACK_STRATEGIES = {"scaling", "model_replacement", "constrain_and_scale"}
PARTITIONS = {"iid", "dirichlet"}
AGGREGATORS = {
    "fedavg",
    "clipped_fedavg",
    "norm_clipping",
    "clipping",
    "median",
    "trimmed_mean",
    "krum",
    "multi_krum",
}


def validate_config(config: Mapping[str, Any]) -> None:
    """Validate configuration values that would otherwise fail ambiguously."""
    data = config["data"]
    federation = config["federation"]
    attack = config["attack"]
    aggregation = config["aggregation"]
    detection = config["detection"]
    model = config["model"]

    if int(data["n_samples"]) < 100:
        raise ValueError("data.n_samples must be at least 100")
    if not 0.05 < float(data["test_fraction"]) < 0.9:
        raise ValueError("data.test_fraction must be in the interval (0.05, 0.9)")
    proportions = [float(x) for x in data["class_proportions"]]
    if len(proportions) != 5 or any(x < 0 for x in proportions):
        raise ValueError("data.class_proportions must contain five non-negative values")
    if abs(sum(proportions) - 1.0) > 1e-6:
        raise ValueError("data.class_proportions must sum to 1.0")

    if int(federation["num_clients"]) < 2:
        raise ValueError("federation.num_clients must be at least 2")
    if int(federation["rounds"]) < 1:
        raise ValueError("federation.rounds must be at least 1")
    if int(federation["local_epochs"]) < 1:
        raise ValueError("federation.local_epochs must be at least 1")
    if int(federation["batch_size"]) < 1:
        raise ValueError("federation.batch_size must be positive")
    if federation["partition"] not in PARTITIONS:
        raise ValueError(f"federation.partition must be one of {sorted(PARTITIONS)}")
    if float(federation["dirichlet_alpha"]) <= 0:
        raise ValueError("federation.dirichlet_alpha must be positive")
    clients_per_round = int(federation["clients_per_round"])
    if not 1 <= clients_per_round <= int(federation["num_clients"]):
        raise ValueError("federation.clients_per_round must be between 1 and num_clients")

    if attack["strategy"] not in ATTACK_STRATEGIES:
        raise ValueError(f"attack.strategy must be one of {sorted(ATTACK_STRATEGIES)}")
    compromised = int(attack["compromised_clients"])
    if not 0 <= compromised <= int(federation["num_clients"]):
        raise ValueError("attack.compromised_clients must be between 0 and num_clients")
    if attack["compromised_client_ids"] is not None:
        ids = [int(x) for x in attack["compromised_client_ids"]]
        if len(ids) != len(set(ids)):
            raise ValueError("attack.compromised_client_ids cannot contain duplicates")
        if any(x < 0 or x >= int(federation["num_clients"]) for x in ids):
            raise ValueError("attack.compromised_client_ids contains an invalid client id")
    if not 0.0 <= float(attack["poison_fraction"]) <= 1.0:
        raise ValueError("attack.poison_fraction must be in [0, 1]")
    if len(attack["trigger_features"]) != len(attack["trigger_values"]):
        raise ValueError("attack trigger feature and value lists must have equal length")
    if not attack["trigger_features"]:
        raise ValueError("at least one trigger feature is required")
    if not 0 <= int(attack["target_class"]) < 5:
        raise ValueError("attack.target_class must be in [0, 4]")

    if aggregation["name"] not in AGGREGATORS:
        raise ValueError(f"aggregation.name must be one of {sorted(AGGREGATORS)}")
    if aggregation["clip_norm"] is not None and float(aggregation["clip_norm"]) <= 0:
        raise ValueError("aggregation.clip_norm must be positive when provided")
    if not 0.0 <= float(aggregation["trim_fraction"]) < 0.5:
        raise ValueError("aggregation.trim_fraction must be in [0, 0.5)")
    if int(aggregation["num_byzantine"]) < 0:
        raise ValueError("aggregation.num_byzantine cannot be negative")

    if float(detection["z_threshold"]) <= 0:
        raise ValueError("detection.z_threshold must be positive")
    if float(model["learning_rate"]) <= 0:
        raise ValueError("model.learning_rate must be positive")
    if not model["hidden_dims"] or any(int(x) <= 0 for x in model["hidden_dims"]):
        raise ValueError("model.hidden_dims must contain positive integers")


def load_config(
    path: str | Path | None = None,
    overrides: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Load defaults, a YAML file, and optional structured overrides."""
    config = copy.deepcopy(DEFAULT_CONFIG)
    if path is not None:
        config = deep_merge(config, load_yaml_file(path))
    if overrides:
        config = deep_merge(config, overrides)
    validate_config(config)
    return config


def overrides_from_pairs(pairs: Iterable[str]) -> dict[str, Any]:
    """Convert dotted KEY=VALUE CLI pairs into a nested override mapping."""
    root: dict[str, Any] = {}
    for pair in pairs:
        if "=" not in pair:
            raise ValueError(f"override must use key=value syntax: {pair}")
        key, raw_value = pair.split("=", 1)
        parts = [part for part in key.split(".") if part]
        if not parts:
            raise ValueError(f"override key cannot be empty: {pair}")
        cursor = root
        for part in parts[:-1]:
            cursor = cursor.setdefault(part, {})
        cursor[parts[-1]] = parse_scalar(raw_value)
    return root
