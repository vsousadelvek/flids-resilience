"""Aggregation rules for federated update vectors."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import numpy as np


def _as_matrix(updates: Sequence[np.ndarray]) -> np.ndarray:
    if len(updates) == 0:
        raise ValueError("at least one update is required")
    matrix = np.stack([np.asarray(update, dtype=np.float32).reshape(-1) for update in updates])
    if matrix.ndim != 2:
        raise ValueError("updates must form a two-dimensional matrix")
    if not np.isfinite(matrix).all():
        raise ValueError("updates must contain only finite values")
    return matrix


def _normalized_weights(weights: Sequence[float], count: int) -> np.ndarray:
    array = np.asarray(weights, dtype=np.float64).reshape(-1)
    if len(array) != count:
        raise ValueError("number of weights must match number of updates")
    if not np.isfinite(array).all():
        raise ValueError("weights must contain only finite values")
    if np.any(array < 0) or float(array.sum()) <= 0:
        raise ValueError("weights must be non-negative with positive sum")
    return array / array.sum()


def weighted_fedavg(
    updates: Sequence[np.ndarray],
    weights: Sequence[float],
) -> tuple[np.ndarray, dict[str, Any]]:
    matrix = _as_matrix(updates)
    normalized = _normalized_weights(weights, len(updates))
    result = normalized @ matrix
    return result.astype(np.float32), {"method": "fedavg", "weights": normalized.tolist()}


def clipped_fedavg(
    updates: Sequence[np.ndarray],
    weights: Sequence[float],
    clip_norm: float | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    matrix = _as_matrix(updates)
    normalized = _normalized_weights(weights, len(updates))
    norms = np.linalg.norm(matrix, axis=1)
    if clip_norm is not None and (not np.isfinite(float(clip_norm)) or float(clip_norm) <= 0.0):
        raise ValueError("clip_norm must be positive and finite")
    threshold = float(clip_norm) if clip_norm is not None else float(np.median(norms))
    threshold = max(threshold, 1e-12)
    factors = np.minimum(1.0, threshold / np.maximum(norms, 1e-12))
    clipped = matrix * factors[:, None]
    result = normalized @ clipped
    return result.astype(np.float32), {
        "method": "clipped_fedavg",
        "threshold": threshold,
        "clipping_factors": factors.tolist(),
        "weights": normalized.tolist(),
    }


def coordinatewise_median(
    updates: Sequence[np.ndarray],
    weights: Sequence[float] | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    matrix = _as_matrix(updates)
    result = np.median(matrix, axis=0)
    return result.astype(np.float32), {"method": "median"}


def trimmed_mean(
    updates: Sequence[np.ndarray],
    weights: Sequence[float] | None = None,
    trim_fraction: float = 0.2,
) -> tuple[np.ndarray, dict[str, Any]]:
    matrix = _as_matrix(updates)
    n_clients = matrix.shape[0]
    trim_fraction = float(trim_fraction)
    if not np.isfinite(trim_fraction) or not 0.0 <= trim_fraction < 0.5:
        raise ValueError("trim_fraction must be in [0, 0.5)")
    trim_count = int(np.floor(trim_fraction * n_clients))
    if n_clients - 2 * trim_count <= 0:
        raise ValueError("trim_fraction removes every client update")
    ordered = np.sort(matrix, axis=0)
    kept = ordered[trim_count : n_clients - trim_count]
    result = kept.mean(axis=0)
    return result.astype(np.float32), {
        "method": "trimmed_mean",
        "trim_fraction": float(trim_fraction),
        "trim_count_per_side": int(trim_count),
    }


def _squared_distance_matrix(matrix: np.ndarray) -> np.ndarray:
    squared_norms = np.sum(matrix**2, axis=1)
    distances = squared_norms[:, None] + squared_norms[None, :] - 2.0 * (matrix @ matrix.T)
    return np.maximum(distances, 0.0)


def _krum_selection(
    matrix: np.ndarray,
    num_byzantine: int,
    count: int,
) -> tuple[list[int], list[float]]:
    n_clients = matrix.shape[0]
    if n_clients < 3:
        raise ValueError("Krum requires at least three client updates")
    if int(num_byzantine) < 0:
        raise ValueError("num_byzantine must be non-negative")
    if int(count) < 1:
        raise ValueError("Krum selection count must be positive")
    distances = _squared_distance_matrix(matrix)
    neighbor_count = n_clients - int(num_byzantine) - 2
    if neighbor_count < 1:
        raise ValueError("num_byzantine leaves no usable Krum neighbor")
    neighbor_count = min(neighbor_count, n_clients - 1)
    scores: list[float] = []
    for row in range(n_clients):
        ordered = np.sort(distances[row])
        scores.append(float(np.sum(ordered[1 : neighbor_count + 1])))
    ranking = sorted(range(n_clients), key=lambda idx: (scores[idx], idx))
    selected = sorted(ranking[: max(1, min(int(count), n_clients))])
    return selected, scores


def krum(
    updates: Sequence[np.ndarray],
    weights: Sequence[float] | None = None,
    num_byzantine: int = 1,
) -> tuple[np.ndarray, dict[str, Any]]:
    matrix = _as_matrix(updates)
    selected, scores = _krum_selection(matrix, num_byzantine=num_byzantine, count=1)
    result = matrix[selected[0]]
    return result.astype(np.float32), {
        "method": "krum",
        "selected_indices": selected,
        "scores": scores,
        "num_byzantine": int(num_byzantine),
    }


def multi_krum(
    updates: Sequence[np.ndarray],
    weights: Sequence[float] | None = None,
    num_byzantine: int = 1,
    selection_count: int | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    matrix = _as_matrix(updates)
    n_clients = matrix.shape[0]
    if selection_count is None:
        selection_count = max(1, n_clients - int(num_byzantine))
    selected, scores = _krum_selection(matrix, num_byzantine=num_byzantine, count=selection_count)
    result = matrix[selected].mean(axis=0)
    return result.astype(np.float32), {
        "method": "multi_krum",
        "selected_indices": selected,
        "scores": scores,
        "num_byzantine": int(num_byzantine),
        "selection_count": len(selected),
    }


def aggregate_updates(
    updates: Sequence[np.ndarray],
    weights: Sequence[float],
    method: str,
    clip_norm: float | None = None,
    trim_fraction: float = 0.2,
    num_byzantine: int = 1,
    multi_krum_count: int | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Aggregate flat client update vectors with a named robust rule."""
    if method == "fedavg":
        return weighted_fedavg(updates, weights)
    if method in {"clipped_fedavg", "norm_clipping", "clipping"}:
        return clipped_fedavg(updates, weights, clip_norm=clip_norm)
    if method == "median":
        return coordinatewise_median(updates, weights)
    if method == "trimmed_mean":
        return trimmed_mean(updates, weights, trim_fraction=trim_fraction)
    if method == "krum":
        return krum(updates, weights, num_byzantine=num_byzantine)
    if method == "multi_krum":
        return multi_krum(
            updates,
            weights,
            num_byzantine=num_byzantine,
            selection_count=multi_krum_count,
        )
    raise ValueError(f"unsupported aggregation method: {method}")
