"""Controlled adversarial mechanisms used only inside the local simulator.

These primitives exist to measure detection and mitigation. They operate on
synthetic in-memory arrays and client update vectors produced by this package;
they are not integrated with any network, operating system, or external ML
service.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class TriggerSpec:
    feature_indices: tuple[int, ...]
    values: tuple[float, ...]
    target_class: int

    def validate(self, input_dim: int, num_classes: int) -> None:
        if len(self.feature_indices) != len(self.values):
            raise ValueError("trigger feature and value lengths differ")
        if not self.feature_indices:
            raise ValueError("trigger must contain at least one feature")
        if len(set(self.feature_indices)) != len(self.feature_indices):
            raise ValueError("trigger feature indices must be unique")
        if any(not np.isfinite(float(value)) for value in self.values):
            raise ValueError("trigger values must be finite")
        if any(index < 0 or index >= input_dim for index in self.feature_indices):
            raise ValueError("trigger feature index outside input dimension")
        if not 0 <= self.target_class < num_classes:
            raise ValueError("target class outside output dimension")


def make_trigger_spec(config: dict, input_dim: int, num_classes: int) -> TriggerSpec:
    spec = TriggerSpec(
        feature_indices=tuple(int(x) for x in config["trigger_features"]),
        values=tuple(float(x) for x in config["trigger_values"]),
        target_class=int(config["target_class"]),
    )
    spec.validate(input_dim=input_dim, num_classes=num_classes)
    return spec


def apply_trigger(
    X: np.ndarray,
    spec: TriggerSpec,
    row_indices: Sequence[int] | np.ndarray | None = None,
) -> np.ndarray:
    """Return a copy of rows with the controlled trigger values inserted."""
    output = np.array(X, dtype=np.float32, copy=True)
    rows = np.arange(len(output)) if row_indices is None else np.asarray(row_indices)
    for feature_index, value in zip(spec.feature_indices, spec.values):
        output[rows, feature_index] = np.float32(value)
    return output


def poison_training_copy(
    X: np.ndarray,
    y: np.ndarray,
    fraction: float,
    spec: TriggerSpec,
    seed: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Create a relabeled training copy for controlled backdoor evaluation."""
    X_poisoned = np.array(X, dtype=np.float32, copy=True)
    y_poisoned = np.array(y, dtype=np.int64, copy=True)
    mask = np.zeros(len(y), dtype=bool)
    fraction = float(fraction)
    if fraction <= 0.0 or len(y) == 0:
        return X_poisoned, y_poisoned, mask

    candidates = np.flatnonzero(y != spec.target_class)
    if len(candidates) == 0:
        candidates = np.arange(len(y))
    requested = int(round(len(y) * fraction))
    count = min(max(requested, 1), len(candidates))
    rng = np.random.default_rng(seed)
    selected = rng.choice(candidates, size=count, replace=False)
    X_poisoned = apply_trigger(X_poisoned, spec, selected)
    y_poisoned[selected] = spec.target_class
    mask[selected] = True
    return X_poisoned, y_poisoned, mask


def select_compromised_clients(
    num_clients: int,
    count: int,
    seed: int,
    explicit_ids: Sequence[int] | None = None,
) -> list[int]:
    """Select compromised client ids once per experiment."""
    if explicit_ids is not None:
        return sorted(int(x) for x in explicit_ids)
    count = int(count)
    if count <= 0:
        return []
    if count > num_clients:
        raise ValueError("compromised client count exceeds federation size")
    rng = np.random.default_rng(seed + 911)
    return sorted(int(x) for x in rng.choice(num_clients, size=count, replace=False))


def apply_update_attack(
    update: np.ndarray,
    strategy: str,
    client_weight: float,
    reference_norm: float | None,
    update_scale: float,
    replacement_scale: float,
    constraint_factor: float,
) -> tuple[np.ndarray, dict[str, float | str | None]]:
    """Transform one simulator update according to a controlled strategy."""
    vector = np.asarray(update, dtype=np.float32)
    original_norm = float(np.linalg.norm(vector))
    diagnostics: dict[str, float | str | None] = {
        "strategy": strategy,
        "original_norm": original_norm,
        "requested_scale": 1.0,
        "constraint_cap": None,
        "projection_factor": 1.0,
    }

    if strategy == "scaling":
        scale = float(update_scale)
        output = vector * scale
        diagnostics["requested_scale"] = scale
    elif strategy == "model_replacement":
        weight = max(float(client_weight), 1e-12)
        scale = float(replacement_scale) / weight
        output = vector * scale
        diagnostics["requested_scale"] = scale
    elif strategy == "constrain_and_scale":
        scale = float(update_scale)
        candidate = vector * scale
        reference = float(reference_norm) if reference_norm is not None else original_norm
        cap = max(float(constraint_factor) * max(reference, 1e-12), 1e-12)
        candidate_norm = float(np.linalg.norm(candidate))
        projection_factor = min(1.0, cap / max(candidate_norm, 1e-12))
        output = candidate * projection_factor
        diagnostics["requested_scale"] = scale
        diagnostics["constraint_cap"] = cap
        diagnostics["projection_factor"] = projection_factor
    else:
        raise ValueError(f"unsupported controlled attack strategy: {strategy}")

    diagnostics["final_norm"] = float(np.linalg.norm(output))
    diagnostics["norm_ratio"] = float(diagnostics["final_norm"] / max(original_norm, 1e-12))
    return output.astype(np.float32), diagnostics
