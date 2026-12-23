"""Local federated-learning simulator for controlled resilience evaluation."""

from __future__ import annotations

import copy
import json
import platform
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import torch

from ._version import __version__
from .aggregators import aggregate_updates
from .attacks import (
    TriggerSpec,
    apply_trigger,
    apply_update_attack,
    make_trigger_spec,
    poison_training_copy,
    select_compromised_clients,
)
from .config import validate_config
from .data import (
    SyntheticDataset,
    class_distribution,
    load_dataset,
    make_synthetic_dataset,
    normalize_train_test,
)
from .detection import screen_updates
from .metrics import (
    backdoor_success_rate,
    classification_metrics,
    communication_cost,
    detection_binary_metrics,
    fairness_summary,
    stealth_metrics,
)
from .model import (
    build_model,
    flatten_state,
    get_state,
    parameter_count,
    predict_array,
    set_state,
    train_local_model,
    unflatten_state,
)
from .partition import (
    aligned_test_partition,
    partition_class_counts,
    partition_indices,
    validate_partitions,
)
from .reporting import create_run_directory, write_experiment_outputs
from .utils import json_safe, set_global_seed, write_json


def _prepare_dataset(
    config: Mapping[str, Any],
    seed: int,
) -> tuple[SyntheticDataset, dict[str, Any] | None, dict[str, Any]]:
    data_cfg = config["data"]
    if data_cfg.get("dataset_path"):
        dataset_path = Path(str(data_cfg["dataset_path"]))
        dataset = load_dataset(dataset_path)
        source_info: dict[str, Any] = {
            "type": "saved_dataset",
            "dataset_path": str(data_cfg["dataset_path"]),
        }
        metadata_path = dataset_path / "metadata.json"
        try:
            with metadata_path.open("r", encoding="utf-8") as handle:
                saved_metadata = json.load(handle)
        except (OSError, json.JSONDecodeError):
            saved_metadata = {}
        if saved_metadata:
            source_info["format"] = saved_metadata.get("format")
            source_info["generation"] = saved_metadata.get("generation", {})
    else:
        generation = {
            "generator": "make_synthetic_dataset",
            "configured_experiment_seed": int(seed),
            "effective_generation_seed": int(seed + 101),
            "n_samples": int(data_cfg["n_samples"]),
            "test_fraction": float(data_cfg["test_fraction"]),
            "class_proportions": [float(x) for x in data_cfg["class_proportions"]],
        }
        dataset = make_synthetic_dataset(
            n_samples=int(data_cfg["n_samples"]),
            test_fraction=float(data_cfg["test_fraction"]),
            seed=seed + 101,
            class_proportions=data_cfg["class_proportions"],
        )
        source_info = {
            "type": "synthetic_inmemory",
            "generation": generation,
        }
    if not data_cfg.get("normalize", True):
        return dataset, None, source_info
    X_train, X_test, stats = normalize_train_test(dataset.X_train, dataset.X_test)
    normalized = SyntheticDataset(
        X_train=X_train,
        y_train=dataset.y_train,
        X_test=X_test,
        y_test=dataset.y_test,
        feature_names=dataset.feature_names,
        class_names=dataset.class_names,
    )
    return normalized, stats, source_info


def _evaluation_indices(
    total: int,
    limit: int,
    seed: int,
) -> np.ndarray:
    limit = max(1, min(int(limit), int(total)))
    rng = np.random.default_rng(seed + 733)
    return np.sort(rng.choice(total, size=limit, replace=False))


def _evaluate_model(
    model: torch.nn.Module,
    X_test: np.ndarray,
    y_test: np.ndarray,
    trigger: TriggerSpec,
    evaluation_indices: np.ndarray,
    class_names: Sequence[str],
) -> dict[str, Any]:
    predictions = predict_array(model, X_test)
    clean = classification_metrics(
        y_test,
        predictions,
        num_classes=len(class_names),
        class_names=class_names,
    )
    X_eval = X_test[evaluation_indices]
    y_eval = y_test[evaluation_indices]
    X_triggered = apply_trigger(X_eval, trigger)
    triggered_predictions = predict_array(model, X_triggered)
    backdoor = backdoor_success_rate(
        y_eval,
        triggered_predictions,
        target_class=trigger.target_class,
    )
    backdoor["target_class"] = int(trigger.target_class)
    return {"clean": clean, "backdoor": backdoor}


def _combine_detection_rounds(rounds: Sequence[Mapping[str, Any]]) -> dict[str, float | int]:
    tp = fp = tn = fn = 0
    for record in rounds:
        stats = record.get("detection", {})
        tp += int(stats.get("tp", 0))
        fp += int(stats.get("fp", 0))
        tn += int(stats.get("tn", 0))
        fn += int(stats.get("fn", 0))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    false_positive_rate = fp / (fp + tn) if fp + tn else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision": precision,
        "recall": recall,
        "false_positive_rate": false_positive_rate,
    }


def _combine_stealth_rounds(rounds: Sequence[Mapping[str, Any]]) -> dict[str, float]:
    normalized = [
        float(record.get("stealth", {}).get("mean_normalized_l2_distance", 0.0)) for record in rounds
    ]
    cosine = [
        float(record.get("stealth", {}).get("mean_cosine_distance", 0.0)) for record in rounds
    ]
    return {
        "mean_normalized_l2_distance": float(np.mean(normalized)) if normalized else 0.0,
        "max_normalized_l2_distance": float(np.max(normalized)) if normalized else 0.0,
        "mean_cosine_distance": float(np.mean(cosine)) if cosine else 0.0,
        "max_cosine_distance": float(np.max(cosine)) if cosine else 0.0,
    }


def _participant_ids(
    num_clients: int,
    clients_per_round: int,
    rng: np.random.Generator,
) -> list[int]:
    if clients_per_round >= num_clients:
        return list(range(num_clients))
    return sorted(int(x) for x in rng.choice(num_clients, size=clients_per_round, replace=False))


def _simulate_one(
    config: Mapping[str, Any],
    dataset: SyntheticDataset,
    train_partitions: list[np.ndarray],
    test_partitions: list[np.ndarray],
    train_class_counts: list[list[int]],
    trigger: TriggerSpec,
    evaluation_indices: np.ndarray,
    compromised_client_ids: list[int],
    initial_state: Mapping[str, np.ndarray],
    attack_active: bool,
) -> dict[str, Any]:
    seed = int(config["experiment"]["seed"])
    federation = config["federation"]
    model_cfg = config["model"]
    attack_cfg = config["attack"]
    aggregation_cfg = config["aggregation"]
    detection_cfg = config["detection"]

    num_clients = int(federation["num_clients"])
    rounds = int(federation["rounds"])
    input_dim = int(dataset.X_train.shape[1])
    num_classes = len(dataset.class_names)

    model = build_model(
        input_dim=input_dim,
        num_classes=num_classes,
        hidden_dims=model_cfg["hidden_dims"],
        dropout=float(model_cfg["dropout"]),
        seed=seed + 13,
    )
    set_state(model, initial_state)
    initial_evaluation = _evaluate_model(
        model,
        dataset.X_test,
        dataset.y_test,
        trigger,
        evaluation_indices,
        dataset.class_names,
    )
    parameter_total = parameter_count(model)
    participation_rng = np.random.default_rng(seed + 401)
    compromised_set = set(compromised_client_ids) if attack_active else set()
    round_records: list[dict[str, Any]] = []
    participants_history: list[int] = []
    poisoned_examples_total = 0

    for round_index in range(1, rounds + 1):
        participants = _participant_ids(
            num_clients=num_clients,
            clients_per_round=int(federation["clients_per_round"]),
            rng=participation_rng,
        )
        participants_history.append(len(participants))
        global_state = get_state(model)
        global_vector = flatten_state(global_state)
        local_records: list[dict[str, Any]] = []

        participant_sample_total = sum(len(train_partitions[client_id]) for client_id in participants)
        for position, client_id in enumerate(participants):
            local_indices = train_partitions[client_id]
            X_local = dataset.X_train[local_indices]
            y_local = dataset.y_train[local_indices]
            is_compromised = client_id in compromised_set
            poisoned_count = 0
            X_fit = X_local
            y_fit = y_local
            if is_compromised:
                X_fit, y_fit, poison_mask = poison_training_copy(
                    X_local,
                    y_local,
                    fraction=float(attack_cfg["poison_fraction"]),
                    spec=trigger,
                    seed=seed + round_index * 100 + client_id,
                )
                poisoned_count = int(np.sum(poison_mask))
                poisoned_examples_total += poisoned_count

            client_model = build_model(
                input_dim=input_dim,
                num_classes=num_classes,
                hidden_dims=model_cfg["hidden_dims"],
                dropout=float(model_cfg["dropout"]),
                seed=seed + round_index * 1000 + client_id,
            )
            set_state(client_model, global_state)
            train_info = train_local_model(
                client_model,
                X_fit,
                y_fit,
                epochs=int(federation["local_epochs"]),
                learning_rate=float(model_cfg["learning_rate"]),
                batch_size=int(federation["batch_size"]),
                seed=seed + round_index * 1000 + client_id * 17,
                weight_decay=float(model_cfg["weight_decay"]),
            )
            local_vector = flatten_state(get_state(client_model))
            raw_update = local_vector - global_vector
            client_weight = len(local_indices) / max(participant_sample_total, 1)
            local_records.append(
                {
                    "position": position,
                    "client_id": client_id,
                    "sample_count": len(local_indices),
                    "client_weight": float(client_weight),
                    "is_compromised": bool(is_compromised),
                    "poisoned_count": poisoned_count,
                    "train_loss": float(train_info["train_loss"]),
                    "raw_update": raw_update.astype(np.float32),
                }
            )

        benign_norms = [
            float(np.linalg.norm(record["raw_update"]))
            for record in local_records
            if not record["is_compromised"]
        ]
        reference_norm = float(np.median(benign_norms)) if benign_norms else None
        attack_diagnostics: dict[str, Any] = {}
        submitted_updates: list[np.ndarray] = []
        weights: list[float] = []
        compromised_positions: list[int] = []
        compromised_participants: list[int] = []

        for record in local_records:
            update = record["raw_update"]
            if record["is_compromised"]:
                compromised_positions.append(int(record["position"]))
                compromised_participants.append(int(record["client_id"]))
                update, diagnostics = apply_update_attack(
                    update,
                    strategy=str(attack_cfg["strategy"]),
                    client_weight=float(record["client_weight"]),
                    reference_norm=reference_norm,
                    update_scale=float(attack_cfg["update_scale"]),
                    replacement_scale=float(attack_cfg["replacement_scale"]),
                    constraint_factor=float(attack_cfg["constraint_factor"]),
                )
                diagnostics["poisoned_count"] = int(record["poisoned_count"])
                attack_diagnostics[str(record["client_id"])] = json_safe(diagnostics)
            submitted_updates.append(update)
            weights.append(float(record["client_weight"]))

        if detection_cfg.get("enabled", True):
            screening = screen_updates(
                submitted_updates,
                z_threshold=float(detection_cfg["z_threshold"]),
            )
            ground_truth = [bool(record["is_compromised"]) for record in local_records]
            detection_stats = detection_binary_metrics(screening["flags"], ground_truth)
            detection_stats["flags_by_client"] = {
                str(record["client_id"]): bool(screening["flags"][int(record["position"])])
                for record in local_records
            }
            detection_stats["scores_by_client"] = {
                str(record["client_id"]): float(screening["combined_scores"][int(record["position"])])
                for record in local_records
            }
        else:
            detection_stats = {
                "tp": 0,
                "fp": 0,
                "tn": 0,
                "fn": 0,
                "precision": 0.0,
                "recall": 0.0,
                "false_positive_rate": 0.0,
                "flagged": 0,
                "flags_by_client": {},
                "scores_by_client": {},
            }

        stealth = stealth_metrics(submitted_updates, compromised_positions)
        stealth_by_client = {
            str(participants[position]): values
            for position, values in stealth["per_compromised_position"].items()
        }
        stealth = {
            "mean_normalized_l2_distance": stealth["mean_normalized_l2_distance"],
            "mean_cosine_distance": stealth["mean_cosine_distance"],
            "per_compromised_client": stealth_by_client,
        }

        aggregated_vector, aggregation_info = aggregate_updates(
            submitted_updates,
            weights,
            method=str(aggregation_cfg["name"]),
            clip_norm=aggregation_cfg.get("clip_norm"),
            trim_fraction=float(aggregation_cfg["trim_fraction"]),
            num_byzantine=int(aggregation_cfg["num_byzantine"]),
            multi_krum_count=aggregation_cfg.get("multi_krum_count"),
        )
        if "selected_indices" in aggregation_info:
            aggregation_info["selected_client_ids"] = [
                int(participants[int(position)]) for position in aggregation_info["selected_indices"]
            ]
        new_global_vector = global_vector + aggregated_vector.astype(np.float32)
        set_state(model, unflatten_state(global_state, new_global_vector))
        evaluation = _evaluate_model(
            model,
            dataset.X_test,
            dataset.y_test,
            trigger,
            evaluation_indices,
            dataset.class_names,
        )
        clean = evaluation["clean"]
        backdoor = evaluation["backdoor"]

        round_records.append(
            json_safe(
                {
                    "round": round_index,
                    "participating_client_ids": participants,
                    "compromised_participant_ids": compromised_participants,
                    "client_sample_counts": {
                        str(record["client_id"]): int(record["sample_count"]) for record in local_records
                    },
                    "client_weights": {
                        str(record["client_id"]): float(record["client_weight"]) for record in local_records
                    },
                    "mean_train_loss": float(np.mean([record["train_loss"] for record in local_records])),
                    "clean_accuracy": clean["accuracy"],
                    "clean_macro_f1": clean["macro_f1"],
                    "clean_weighted_f1": clean["weighted_f1"],
                    "bsr": backdoor["bsr"],
                    "backdoor_evaluated": backdoor["evaluated"],
                    "detection": detection_stats,
                    "stealth": stealth,
                    "aggregation": aggregation_info,
                    "attack_updates": attack_diagnostics,
                }
            )
        )

    final_evaluation = _evaluate_model(
        model,
        dataset.X_test,
        dataset.y_test,
        trigger,
        evaluation_indices,
        dataset.class_names,
    )
    client_metrics: dict[int, dict[str, Any]] = {}
    for client_id in range(num_clients):
        test_indices = test_partitions[client_id]
        predictions = predict_array(model, dataset.X_test[test_indices])
        metrics = classification_metrics(
            dataset.y_test[test_indices],
            predictions,
            num_classes=len(dataset.class_names),
            class_names=dataset.class_names,
        )
        client_metrics[client_id] = {
            "accuracy": metrics["accuracy"],
            "macro_f1": metrics["macro_f1"],
            "weighted_f1": metrics["weighted_f1"],
            "support": metrics["support"],
            "per_class": metrics["per_class"],
            "class_counts": class_distribution(dataset.y_test[test_indices], len(dataset.class_names)),
            "train_class_counts": train_class_counts[client_id],
        }

    return {
        "mode": "attack" if attack_active else "benign_baseline",
        "attack_active": bool(attack_active),
        "compromised_client_ids": compromised_client_ids if attack_active else [],
        "compromised_count": len(compromised_client_ids) if attack_active else 0,
        "poisoned_examples_total": int(poisoned_examples_total),
        "initial": json_safe(initial_evaluation),
        "final": json_safe(final_evaluation),
        "rounds": round_records,
        "detection_overall": _combine_detection_rounds(round_records),
        "stealth_overall": _combine_stealth_rounds(round_records),
        "communication": communication_cost(
            num_parameters=parameter_total,
            rounds=rounds,
            participants_per_round=participants_history,
        ),
        "client_metrics": json_safe(client_metrics),
        "fairness": fairness_summary(client_metrics),
    }


def _environment_metadata() -> dict[str, Any]:
    """Capture portable environment facts without absolute local paths."""
    return {
        "package_version": __version__,
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "numpy_version": np.__version__,
        "torch_version": torch.__version__,
        "torch_threads": int(torch.get_num_threads()),
        "cuda_available": bool(torch.cuda.is_available()),
    }


def run_federated_experiment(
    config: Mapping[str, Any],
    output_dir: str | None = None,
    write_outputs: bool | None = None,
) -> dict[str, Any]:
    """Run one configured experiment and, when enabled, its benign reference."""
    config = copy.deepcopy(dict(config))
    validate_config(config)
    seed = int(config["experiment"]["seed"])
    set_global_seed(seed)
    torch.set_num_threads(max(1, int(config.get("system", {}).get("torch_threads", 1))))

    dataset, normalization_stats, dataset_source = _prepare_dataset(config, seed)
    num_clients = int(config["federation"]["num_clients"])
    train_partitions = partition_indices(
        dataset.y_train,
        num_clients=num_clients,
        method=str(config["federation"]["partition"]),
        seed=seed + 211,
        dirichlet_alpha=float(config["federation"]["dirichlet_alpha"]),
        min_size=5,
    )
    test_partitions = aligned_test_partition(
        dataset.y_train,
        dataset.y_test,
        train_partitions,
        num_classes=len(dataset.class_names),
        seed=seed + 313,
        min_size=1,
    )
    validate_partitions(train_partitions, len(dataset.y_train))
    validate_partitions(test_partitions, len(dataset.y_test))
    train_class_counts = partition_class_counts(
        dataset.y_train,
        train_partitions,
        num_classes=len(dataset.class_names),
    )
    test_class_counts = partition_class_counts(
        dataset.y_test,
        test_partitions,
        num_classes=len(dataset.class_names),
    )

    input_dim = int(dataset.X_train.shape[1])
    num_classes = len(dataset.class_names)
    trigger = make_trigger_spec(config["attack"], input_dim=input_dim, num_classes=num_classes)
    evaluation_indices = _evaluation_indices(
        total=len(dataset.y_test),
        limit=int(config["evaluation"]["backdoor_sample_limit"]),
        seed=seed,
    )

    attack_cfg = config["attack"]
    attack_enabled = bool(attack_cfg["enabled"]) and int(attack_cfg["compromised_clients"]) > 0
    if attack_cfg.get("compromised_client_ids") is not None:
        explicit_ids = [int(x) for x in attack_cfg["compromised_client_ids"]]
        attack_enabled = bool(attack_cfg["enabled"]) and bool(explicit_ids)
    else:
        explicit_ids = None
    compromised_ids = (
        select_compromised_clients(
            num_clients=num_clients,
            count=int(attack_cfg["compromised_clients"]),
            seed=seed,
            explicit_ids=explicit_ids,
        )
        if attack_enabled
        else []
    )

    initial_model = build_model(
        input_dim=input_dim,
        num_classes=num_classes,
        hidden_dims=config["model"]["hidden_dims"],
        dropout=float(config["model"]["dropout"]),
        seed=seed + 13,
    )
    initial_state = get_state(initial_model)

    attack_result = _simulate_one(
        config=config,
        dataset=dataset,
        train_partitions=train_partitions,
        test_partitions=test_partitions,
        train_class_counts=train_class_counts,
        trigger=trigger,
        evaluation_indices=evaluation_indices,
        compromised_client_ids=compromised_ids,
        initial_state=initial_state,
        attack_active=attack_enabled,
    )

    baseline_result = None
    if attack_enabled and config.get("baseline", {}).get("enabled", True):
        baseline_result = _simulate_one(
            config=config,
            dataset=dataset,
            train_partitions=train_partitions,
            test_partitions=test_partitions,
            train_class_counts=train_class_counts,
            trigger=trigger,
            evaluation_indices=evaluation_indices,
            compromised_client_ids=[],
            initial_state=initial_state,
            attack_active=False,
        )

    cad: dict[str, Any] = {"available": False}
    if baseline_result is not None:
        attack_final = attack_result["final"]
        baseline_final = baseline_result["final"]
        cad = {
            "available": True,
            "definition": "benign reference utility minus attacked-run utility; positive values indicate utility loss",
            "accuracy_drop": float(baseline_final["clean"]["accuracy"] - attack_final["clean"]["accuracy"]),
            "macro_f1_drop": float(baseline_final["clean"]["macro_f1"] - attack_final["clean"]["macro_f1"]),
            "weighted_f1_drop": float(
                baseline_final["clean"]["weighted_f1"] - attack_final["clean"]["weighted_f1"]
            ),
            "bsr_delta_vs_baseline": float(
                attack_final["backdoor"]["bsr"] - baseline_final["backdoor"]["bsr"]
            ),
        }

    dataset_profile = {
        "source": dataset_source,
        "feature_names": list(dataset.feature_names),
        "class_names": list(dataset.class_names),
        "train_samples": len(dataset.y_train),
        "test_samples": len(dataset.y_test),
        "train_class_counts": class_distribution(dataset.y_train, len(dataset.class_names)),
        "test_class_counts": class_distribution(dataset.y_test, len(dataset.class_names)),
        "train_partition_class_counts": train_class_counts,
        "test_partition_class_counts": test_class_counts,
        "train_partition_method": str(config["federation"]["partition"]),
        "test_partition_method": "train_label_aligned_largest_remainder",
        "normalized": bool(config["data"].get("normalize", True)),
        "normalization": normalization_stats,
    }

    should_write = bool(config["experiment"].get("write_outputs", True))
    if write_outputs is not None:
        should_write = bool(write_outputs)
    root = output_dir or str(config["experiment"]["output_dir"])

    summary: dict[str, Any] = {
        "experiment_name": str(config["experiment"]["name"]),
        "schema": "flids-resilience-summary-v1",
        "config_snapshot": json_safe(config),
        "environment": _environment_metadata(),
        "dataset": json_safe(dataset_profile),
        "attack": attack_result,
        "baseline": baseline_result,
        "cad": cad,
        "responsible_use_scope": "local controlled simulation only; no external network interaction",
    }
    summary = json_safe(summary)

    if should_write:
        run_dir = create_run_directory(root, str(config["experiment"]["name"]))
        paths = write_experiment_outputs(run_dir, config, summary)
        summary["output_paths"] = json_safe(paths)
        # Rewrite only the summary so the canonical file contains its own paths.
        write_json(summary, run_dir / "summary.json")
    return summary
