"""Configuration loading and validation for local resilience experiments."""

from __future__ import annotations

import copy
import math
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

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


def _integer_value(value: Any, field: str) -> int:
    """Return an integer only when the configured value is exactly integral."""
    if isinstance(value, bool):
        raise ValueError(f"{field} must be an integer")
    try:
        numeric = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be an integer") from exc
    if not math.isfinite(numeric) or not numeric.is_integer():
        raise ValueError(f"{field} must be an integer")
    return int(numeric)


def _finite_float(value: Any, field: str) -> float:
    """Parse a finite numeric float while rejecting booleans and NaN/inf."""
    if isinstance(value, bool):
        raise ValueError(f"{field} must be finite and numeric")
    try:
        numeric = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be finite and numeric") from exc
    if not math.isfinite(numeric):
        raise ValueError(f"{field} must be finite and numeric")
    return numeric


def _require_bool(value: Any, field: str) -> None:
    if not isinstance(value, bool):
        raise ValueError(f"{field} must be a boolean")


def validate_config(config: Mapping[str, Any]) -> None:
    """Validate configuration values that would otherwise fail ambiguously."""
    required_keys = {
        "experiment": {"name", "seed", "output_dir", "write_outputs"},
        "data": {"dataset_path", "n_samples", "test_fraction", "class_proportions", "normalize"},
        "model": {"hidden_dims", "dropout", "learning_rate", "weight_decay"},
        "federation": {
            "num_clients",
            "rounds",
            "local_epochs",
            "batch_size",
            "partition",
            "dirichlet_alpha",
            "clients_per_round",
        },
        "attack": {
            "enabled",
            "compromised_clients",
            "compromised_client_ids",
            "strategy",
            "poison_fraction",
            "target_class",
            "trigger_features",
            "trigger_values",
            "update_scale",
            "replacement_scale",
            "constraint_factor",
        },
        "aggregation": {"name", "clip_norm", "trim_fraction", "num_byzantine", "multi_krum_count"},
        "baseline": {"enabled"},
        "detection": {"enabled", "z_threshold"},
        "evaluation": {"backdoor_sample_limit"},
    }
    for section, keys in required_keys.items():
        if not isinstance(config.get(section), Mapping):
            raise ValueError(f"{section} configuration section must be a mapping")
        missing = sorted(keys - set(config[section]))
        if missing:
            raise ValueError(f"{section} configuration is missing required keys: {', '.join(missing)}")
    if not isinstance(config.get("system", {}), Mapping):
        raise ValueError("system configuration section must be a mapping")

    experiment = config["experiment"]
    data = config["data"]
    federation = config["federation"]
    attack = config["attack"]
    aggregation = config["aggregation"]
    detection = config["detection"]
    evaluation = config["evaluation"]
    system = config.get("system", {})
    model = config["model"]

    seed = _integer_value(experiment["seed"], "experiment.seed")
    if seed < 0 or seed >= 2**32:
        raise ValueError("experiment.seed must be in [0, 2**32)")
    _require_bool(experiment["write_outputs"], "experiment.write_outputs")
    if not isinstance(experiment["name"], str) or not experiment["name"].strip():
        raise ValueError("experiment.name must be a non-empty string")
    if not isinstance(experiment["output_dir"], str) or not experiment["output_dir"].strip():
        raise ValueError("experiment.output_dir must be a non-empty string")

    n_samples = _integer_value(data["n_samples"], "data.n_samples")
    if n_samples < 100:
        raise ValueError("data.n_samples must be at least 100")
    test_fraction = _finite_float(data["test_fraction"], "data.test_fraction")
    if not 0.05 < test_fraction < 0.9:
        raise ValueError("data.test_fraction must be in the interval (0.05, 0.9)")
    if not isinstance(data["class_proportions"], (list, tuple)):
        raise ValueError("data.class_proportions must contain five non-negative finite values")
    proportions = [
        _finite_float(x, "data.class_proportions")
        for x in data["class_proportions"]
    ]
    if len(proportions) != 5 or any(x < 0 for x in proportions):
        raise ValueError("data.class_proportions must contain five non-negative finite values")
    if abs(sum(proportions) - 1.0) > 1e-6:
        raise ValueError("data.class_proportions must sum to 1.0")
    _require_bool(data["normalize"], "data.normalize")
    if data["dataset_path"] is not None and not isinstance(data["dataset_path"], str):
        raise ValueError("data.dataset_path must be a path string or null")

    num_clients = _integer_value(federation["num_clients"], "federation.num_clients")
    if num_clients < 2:
        raise ValueError("federation.num_clients must be at least 2")
    rounds = _integer_value(federation["rounds"], "federation.rounds")
    if rounds < 1:
        raise ValueError("federation.rounds must be at least 1")
    local_epochs = _integer_value(federation["local_epochs"], "federation.local_epochs")
    if local_epochs < 1:
        raise ValueError("federation.local_epochs must be at least 1")
    batch_size = _integer_value(federation["batch_size"], "federation.batch_size")
    if batch_size < 1:
        raise ValueError("federation.batch_size must be positive")
    if federation["partition"] not in PARTITIONS:
        raise ValueError(f"federation.partition must be one of {sorted(PARTITIONS)}")
    dirichlet_alpha = _finite_float(federation["dirichlet_alpha"], "federation.dirichlet_alpha")
    if dirichlet_alpha <= 0:
        raise ValueError("federation.dirichlet_alpha must be positive and finite")
    clients_per_round = _integer_value(federation["clients_per_round"], "federation.clients_per_round")
    if not 1 <= clients_per_round <= num_clients:
        raise ValueError("federation.clients_per_round must be between 1 and num_clients")

    _require_bool(attack["enabled"], "attack.enabled")
    if attack["strategy"] not in ATTACK_STRATEGIES:
        raise ValueError(f"attack.strategy must be one of {sorted(ATTACK_STRATEGIES)}")
    compromised = _integer_value(attack["compromised_clients"], "attack.compromised_clients")
    if not 0 <= compromised <= num_clients:
        raise ValueError("attack.compromised_clients must be between 0 and num_clients")
    if attack["compromised_client_ids"] is not None:
        if not isinstance(attack["compromised_client_ids"], (list, tuple)):
            raise ValueError("attack.compromised_client_ids must be a list of integer client ids or null")
        ids = [
            _integer_value(x, "attack.compromised_client_ids")
            for x in attack["compromised_client_ids"]
        ]
        if len(ids) != len(set(ids)):
            raise ValueError("attack.compromised_client_ids cannot contain duplicates")
        if len(ids) != compromised:
            raise ValueError("attack.compromised_client_ids length must match attack.compromised_clients")
        if any(x < 0 or x >= num_clients for x in ids):
            raise ValueError("attack.compromised_client_ids contains an invalid client id")
    poison_fraction = _finite_float(attack["poison_fraction"], "attack.poison_fraction")
    if not 0.0 <= poison_fraction <= 1.0:
        raise ValueError("attack.poison_fraction must be in [0, 1]")
    for field in ("update_scale", "replacement_scale", "constraint_factor"):
        if _finite_float(attack[field], f"attack.{field}") <= 0:
            raise ValueError(f"attack.{field} must be positive and finite")
    if not isinstance(attack["trigger_features"], (list, tuple)) or not isinstance(
        attack["trigger_values"], (list, tuple)
    ):
        raise ValueError("attack trigger features and values must be lists")
    if len(attack["trigger_features"]) != len(attack["trigger_values"]):
        raise ValueError("attack trigger feature and value lists must have equal length")
    if not attack["trigger_features"]:
        raise ValueError("at least one trigger feature is required")
    feature_indices = [
        _integer_value(feature_index, "attack.trigger_features")
        for feature_index in attack["trigger_features"]
    ]
    if len(feature_indices) != len(set(feature_indices)):
        raise ValueError("attack.trigger_features cannot contain duplicate indices")
    if any(feature_index < 0 for feature_index in feature_indices):
        raise ValueError("attack.trigger_features must contain non-negative integers")
    for trigger_value in attack["trigger_values"]:
        _finite_float(trigger_value, "attack.trigger_values")
    target_class = _integer_value(attack["target_class"], "attack.target_class")
    if not 0 <= target_class < 5:
        raise ValueError("attack.target_class must be in [0, 4]")

    if aggregation["name"] not in AGGREGATORS:
        raise ValueError(f"aggregation.name must be one of {sorted(AGGREGATORS)}")
    if aggregation["clip_norm"] is not None:
        clip_norm = _finite_float(aggregation["clip_norm"], "aggregation.clip_norm")
        if clip_norm <= 0:
            raise ValueError("aggregation.clip_norm must be positive and finite when provided")
    trim_fraction = _finite_float(aggregation["trim_fraction"], "aggregation.trim_fraction")
    if not 0.0 <= trim_fraction < 0.5:
        raise ValueError("aggregation.trim_fraction must be in [0, 0.5)")
    trim_count = int(clients_per_round * trim_fraction)
    if 2 * trim_count >= clients_per_round:
        raise ValueError("aggregation.trim_fraction leaves no central update for clients_per_round")
    num_byzantine = _integer_value(aggregation["num_byzantine"], "aggregation.num_byzantine")
    if num_byzantine < 0:
        raise ValueError("aggregation.num_byzantine cannot be negative")
    if aggregation["multi_krum_count"] is not None:
        multi_count = _integer_value(aggregation["multi_krum_count"], "aggregation.multi_krum_count")
        if not 1 <= multi_count <= clients_per_round:
            raise ValueError("aggregation.multi_krum_count must be between 1 and clients_per_round")
    if aggregation["name"] in {"krum", "multi_krum"}:
        neighbor_count = clients_per_round - num_byzantine - 2
        if neighbor_count < 1:
            raise ValueError("aggregation.num_byzantine leaves no usable Krum neighbor for clients_per_round")

    _require_bool(config["baseline"]["enabled"], "baseline.enabled")
    _require_bool(detection["enabled"], "detection.enabled")
    z_threshold = _finite_float(detection["z_threshold"], "detection.z_threshold")
    if z_threshold <= 0:
        raise ValueError("detection.z_threshold must be positive and finite")
    backdoor_sample_limit = _integer_value(
        evaluation["backdoor_sample_limit"],
        "evaluation.backdoor_sample_limit",
    )
    if backdoor_sample_limit < 1:
        raise ValueError("evaluation.backdoor_sample_limit must be positive")
    torch_threads = _integer_value(system.get("torch_threads", 1), "system.torch_threads")
    if torch_threads < 1:
        raise ValueError("system.torch_threads must be positive")
    learning_rate = _finite_float(model["learning_rate"], "model.learning_rate")
    if learning_rate <= 0:
        raise ValueError("model.learning_rate must be positive and finite")
    weight_decay = _finite_float(model["weight_decay"], "model.weight_decay")
    if weight_decay < 0:
        raise ValueError("model.weight_decay must be non-negative and finite")
    dropout = _finite_float(model["dropout"], "model.dropout")
    if not 0.0 <= dropout < 1.0:
        raise ValueError("model.dropout must be in [0, 1)")
    if not isinstance(model["hidden_dims"], (list, tuple)) or not model["hidden_dims"]:
        raise ValueError("model.hidden_dims must contain positive integers")
    for hidden_dim in model["hidden_dims"]:
        if _integer_value(hidden_dim, "model.hidden_dims") <= 0:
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
