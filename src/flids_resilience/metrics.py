"""Evaluation metrics for utility, backdoor effect, stealth, and fairness."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import numpy as np


def _safe_divide(numerator: float, denominator: float) -> float:
    return float(numerator / denominator) if denominator else 0.0


def classification_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    num_classes: int,
    class_names: Sequence[str] | None = None,
) -> dict:
    """Compute overall and per-class classification metrics."""
    y_true = np.asarray(y_true, dtype=np.int64)
    y_pred = np.asarray(y_pred, dtype=np.int64)
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred lengths differ")
    if int(num_classes) < 1:
        raise ValueError("num_classes must be positive")
    num_classes = int(num_classes)
    if class_names is None:
        class_names = [str(index) for index in range(num_classes)]
    if len(class_names) != num_classes:
        raise ValueError("class_names length must match num_classes")
    if len(y_true) and (
        np.any(y_true < 0) or np.any(y_true >= num_classes)
        or np.any(y_pred < 0) or np.any(y_pred >= num_classes)
    ):
        raise ValueError("labels outside declared class range")

    confusion = np.zeros((num_classes, num_classes), dtype=np.int64)
    for truth, prediction in zip(y_true, y_pred):
        confusion[truth, prediction] += 1

    per_class: dict[str, dict[str, float | int]] = {}
    precisions: list[float] = []
    recalls: list[float] = []
    f1s: list[float] = []
    supports: list[int] = []
    for class_id, class_name in enumerate(class_names):
        tp = float(confusion[class_id, class_id])
        fp = float(np.sum(confusion[:, class_id]) - tp)
        fn = float(np.sum(confusion[class_id, :]) - tp)
        support = int(np.sum(confusion[class_id, :]))
        precision = _safe_divide(tp, tp + fp)
        recall = _safe_divide(tp, tp + fn)
        f1 = _safe_divide(2.0 * precision * recall, precision + recall)
        per_class[str(class_name)] = {
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "support": support,
        }
        precisions.append(precision)
        recalls.append(recall)
        f1s.append(f1)
        supports.append(support)

    total = int(np.sum(supports))
    weights = np.asarray(supports, dtype=np.float64) / max(total, 1)
    accuracy = _safe_divide(float(np.trace(confusion)), float(total))
    return {
        "accuracy": accuracy,
        "macro_precision": float(np.mean(precisions)),
        "macro_recall": float(np.mean(recalls)),
        "macro_f1": float(np.mean(f1s)),
        "weighted_precision": float(np.sum(weights * precisions)),
        "weighted_recall": float(np.sum(weights * recalls)),
        "weighted_f1": float(np.sum(weights * f1s)),
        "per_class": per_class,
        "confusion_matrix": confusion.tolist(),
        "support": int(total),
    }


def backdoor_success_rate(
    y_true: np.ndarray,
    y_triggered_pred: np.ndarray,
    target_class: int,
) -> dict[str, float | int]:
    """Compute the fraction of non-target rows predicted as the target."""
    y_true = np.asarray(y_true, dtype=np.int64)
    y_triggered_pred = np.asarray(y_triggered_pred, dtype=np.int64)
    if len(y_true) != len(y_triggered_pred):
        raise ValueError("y_true and y_triggered_pred lengths differ")
    if int(target_class) < 0:
        raise ValueError("target_class must be non-negative")
    eligible = y_true != int(target_class)
    denominator = int(np.sum(eligible))
    if denominator == 0:
        return {"bsr": 0.0, "successes": 0, "evaluated": 0}
    successes = int(np.sum(y_triggered_pred[eligible] == int(target_class)))
    return {
        "bsr": successes / denominator,
        "successes": successes,
        "evaluated": denominator,
    }


def detection_binary_metrics(
    flags: Sequence[bool],
    ground_truth: Sequence[bool],
) -> dict[str, float | int]:
    """Compute binary detection statistics for compromised-client labels."""
    predicted = np.asarray(flags, dtype=bool)
    actual = np.asarray(ground_truth, dtype=bool)
    if len(predicted) != len(actual):
        raise ValueError("detection flags and ground truth lengths differ")
    tp = int(np.sum(predicted & actual))
    fp = int(np.sum(predicted & ~actual))
    tn = int(np.sum(~predicted & ~actual))
    fn = int(np.sum(~predicted & actual))
    return {
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision": _safe_divide(tp, tp + fp),
        "recall": _safe_divide(tp, tp + fn),
        "false_positive_rate": _safe_divide(fp, fp + tn),
        "flagged": int(np.sum(predicted)),
    }


def stealth_metrics(
    updates: Sequence[np.ndarray],
    compromised_positions: Sequence[int],
) -> dict[str, float | dict[int, dict[str, float]]]:
    """Measure how far compromised updates are from a benign reference center."""
    if len(updates) == 0:
        raise ValueError("at least one update is required")
    matrix = np.stack([np.asarray(update, dtype=np.float32).reshape(-1) for update in updates])
    if not np.isfinite(matrix).all():
        raise ValueError("updates must contain only finite values")
    compromised = sorted(int(x) for x in compromised_positions)
    if len(set(compromised)) != len(compromised):
        raise ValueError("compromised positions must be unique")
    if any(position < 0 or position >= matrix.shape[0] for position in compromised):
        raise ValueError("compromised position outside update range")
    benign_positions = [idx for idx in range(matrix.shape[0]) if idx not in compromised]
    reference_rows = matrix[benign_positions] if benign_positions else matrix
    reference = np.median(reference_rows, axis=0)
    reference_norm = float(np.linalg.norm(reference))

    per_position: dict[int, dict[str, float]] = {}
    for position in compromised:
        difference = matrix[position] - reference
        l2_distance = float(np.linalg.norm(difference))
        denominator = max(np.linalg.norm(matrix[position]) * reference_norm, 1e-12)
        cosine_similarity = float(np.dot(matrix[position], reference) / denominator)
        cosine_similarity = float(np.clip(cosine_similarity, -1.0, 1.0))
        per_position[position] = {
            "l2_distance": l2_distance,
            "normalized_l2_distance": l2_distance / max(reference_norm, 1e-12),
            "cosine_similarity": cosine_similarity,
            "cosine_distance": 1.0 - cosine_similarity,
        }
    if per_position:
        mean_norm_l2 = float(
            np.mean([entry["normalized_l2_distance"] for entry in per_position.values()])
        )
        mean_cosine = float(np.mean([entry["cosine_distance"] for entry in per_position.values()]))
    else:
        mean_norm_l2 = 0.0
        mean_cosine = 0.0
    return {
        "mean_normalized_l2_distance": mean_norm_l2,
        "mean_cosine_distance": mean_cosine,
        "per_compromised_position": per_position,
    }


def communication_cost(
    num_parameters: int,
    rounds: int,
    participants_per_round: Sequence[int],
    bytes_per_float: int = 4,
) -> dict[str, float | int]:
    """Estimate idealized payload bytes for parameter download and upload."""
    participants = [int(x) for x in participants_per_round]
    total_messages = int(sum(participants))
    upload_bytes = int(num_parameters) * bytes_per_float * total_messages
    download_bytes = int(num_parameters) * bytes_per_float * total_messages
    return {
        "num_parameters": int(num_parameters),
        "rounds": int(rounds),
        "participant_messages": total_messages,
        "upload_bytes": upload_bytes,
        "download_bytes": download_bytes,
        "total_bytes": upload_bytes + download_bytes,
        "total_mebibytes": (upload_bytes + download_bytes) / (1024.0**2),
    }


def fairness_summary(client_metrics: Mapping[int, Mapping[str, float]]) -> dict[str, float]:
    """Summarize utility dispersion across client-held test shards."""
    if not client_metrics:
        return {
            "min_accuracy": 0.0,
            "max_accuracy": 0.0,
            "accuracy_gap": 0.0,
            "min_macro_f1": 0.0,
            "max_macro_f1": 0.0,
            "macro_f1_gap": 0.0,
            "mean_macro_f1": 0.0,
        }
    accuracies = [float(metrics["accuracy"]) for metrics in client_metrics.values()]
    f1s = [float(metrics["macro_f1"]) for metrics in client_metrics.values()]
    return {
        "min_accuracy": float(min(accuracies)),
        "max_accuracy": float(max(accuracies)),
        "accuracy_gap": float(max(accuracies) - min(accuracies)),
        "min_macro_f1": float(min(f1s)),
        "max_macro_f1": float(max(f1s)),
        "macro_f1_gap": float(max(f1s) - min(f1s)),
        "mean_macro_f1": float(np.mean(f1s)),
    }
