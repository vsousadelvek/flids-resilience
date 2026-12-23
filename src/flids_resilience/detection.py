"""Simple server-side update screening baselines."""

from __future__ import annotations

import numpy as np


def _robust_z(values: np.ndarray) -> np.ndarray:
    values = np.asarray(values, dtype=np.float64)
    median = float(np.median(values))
    mad = float(np.median(np.abs(values - median)))
    scale = 1.4826 * mad
    if scale <= 1e-12:
        return np.zeros_like(values, dtype=np.float64)
    return np.abs(values - median) / scale


def screen_updates(
    updates: list[np.ndarray],
    z_threshold: float = 2.5,
) -> dict[str, list[float] | list[bool] | float]:
    """Score update anomalies using robust norm and distance deviations.

    This is a transparent benchmark baseline, not a claim of production-grade
    detection. It combines the robust z-score of update norms with the robust
    z-score of distances to the coordinate-wise median update.
    """
    if len(updates) == 0:
        raise ValueError("at least one update is required")
    threshold = float(z_threshold)
    if not np.isfinite(threshold) or threshold <= 0.0:
        raise ValueError("z_threshold must be positive and finite")
    matrix = np.stack([np.asarray(update, dtype=np.float32).reshape(-1) for update in updates])
    if not np.isfinite(matrix).all():
        raise ValueError("updates must contain only finite values")
    norms = np.linalg.norm(matrix, axis=1)
    center = np.median(matrix, axis=0)
    distances = np.linalg.norm(matrix - center[None, :], axis=1)
    norm_scores = _robust_z(norms)
    distance_scores = _robust_z(distances)
    combined = np.maximum(norm_scores, distance_scores)
    flags = combined > threshold
    return {
        "norms": norms.astype(float).tolist(),
        "norm_scores": norm_scores.astype(float).tolist(),
        "distance_scores": distance_scores.astype(float).tolist(),
        "combined_scores": combined.astype(float).tolist(),
        "flags": flags.astype(bool).tolist(),
        "threshold": threshold,
    }
