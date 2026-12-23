"""Synthetic network-flow data generation and persistence.

The generator is intentionally self-contained. It creates class-conditional,
flow-like numerical features for controlled experiments without requiring any
external packet capture or production data.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .utils import ensure_directory

FEATURE_NAMES = (
    "duration_s",
    "packet_count",
    "byte_count",
    "mean_packet_size",
    "packet_size_std",
    "iat_mean_ms",
    "iat_std_ms",
    "syn_ratio",
    "ack_ratio",
    "rst_ratio",
    "unique_dst_ports",
    "bytes_per_second",
)

CLASS_NAMES = (
    "benign",
    "scan",
    "bruteforce",
    "exfiltration",
    "c2_beacon",
)

DEFAULT_CLASS_PROPORTIONS = np.array([0.50, 0.15, 0.15, 0.10, 0.10], dtype=np.float64)


@dataclass(frozen=True)
class SyntheticDataset:
    X_train: np.ndarray
    y_train: np.ndarray
    X_test: np.ndarray
    y_test: np.ndarray
    feature_names: tuple[str, ...] = FEATURE_NAMES
    class_names: tuple[str, ...] = CLASS_NAMES

    def __post_init__(self) -> None:
        """Reject malformed arrays before they reach partitioning or training."""
        for split, X, y in (
            ("train", self.X_train, self.y_train),
            ("test", self.X_test, self.y_test),
        ):
            if X.ndim != 2:
                raise ValueError(f"{split} features must be a 2D array")
            if y.ndim != 1:
                raise ValueError(f"{split} labels must be a 1D array")
            if len(X) != len(y):
                raise ValueError(f"{split} features and labels have different lengths")
            if len(y) == 0:
                raise ValueError(f"{split} split must not be empty")
            if not np.isfinite(X).all():
                raise ValueError(f"{split} features contain non-finite values")
            if not np.issubdtype(y.dtype, np.integer):
                raise ValueError(f"{split} labels must use an integer dtype")
            if int(np.min(y)) < 0 or int(np.max(y)) >= len(self.class_names):
                raise ValueError(f"{split} labels outside the declared class range")
        if self.X_train.shape[1] != len(self.feature_names):
            raise ValueError("feature_names length does not match train feature dimension")
        if self.X_test.shape[1] != self.X_train.shape[1]:
            raise ValueError("train and test feature dimensions differ")
        if len(set(self.class_names)) != len(self.class_names):
            raise ValueError("class_names must be unique")


# Broad class profiles. Values are deliberately plausible rather than copied
# from a production network. Derived fields preserve simple flow identities
# such as mean packet size approximately equal to bytes divided by packets.
CLASS_PROFILES: dict[int, dict[str, float]] = {
    0: {  # benign
        "duration_mean": 8.0,
        "duration_logsd": 0.55,
        "packets_mean": 60.0,
        "packets_cv": 0.45,
        "bytes_mean": 60_000.0,
        "bytes_cv": 0.70,
        "ports_mean": 3.0,
        "syn_mean": 0.08,
        "ack_mean": 0.70,
        "rst_mean": 0.012,
        "size_cv": 0.38,
        "iat_cv": 0.62,
    },
    1: {  # scan
        "duration_mean": 2.0,
        "duration_logsd": 0.48,
        "packets_mean": 35.0,
        "packets_cv": 0.38,
        "bytes_mean": 3_000.0,
        "bytes_cv": 0.55,
        "ports_mean": 35.0,
        "syn_mean": 0.82,
        "ack_mean": 0.12,
        "rst_mean": 0.04,
        "size_cv": 0.24,
        "iat_cv": 0.46,
    },
    2: {  # bruteforce
        "duration_mean": 15.0,
        "duration_logsd": 0.42,
        "packets_mean": 260.0,
        "packets_cv": 0.34,
        "bytes_mean": 220_000.0,
        "bytes_cv": 0.50,
        "ports_mean": 1.6,
        "syn_mean": 0.28,
        "ack_mean": 0.58,
        "rst_mean": 0.12,
        "size_cv": 0.30,
        "iat_cv": 0.42,
    },
    3: {  # exfiltration
        "duration_mean": 35.0,
        "duration_logsd": 0.38,
        "packets_mean": 1000.0,
        "packets_cv": 0.28,
        "bytes_mean": 1_800_000.0,
        "bytes_cv": 0.48,
        "ports_mean": 1.4,
        "syn_mean": 0.025,
        "ack_mean": 0.90,
        "rst_mean": 0.005,
        "size_cv": 0.27,
        "iat_cv": 0.35,
    },
    4: {  # c2_beacon
        "duration_mean": 90.0,
        "duration_logsd": 0.35,
        "packets_mean": 150.0,
        "packets_cv": 0.26,
        "bytes_mean": 90_000.0,
        "bytes_cv": 0.42,
        "ports_mean": 1.25,
        "syn_mean": 0.015,
        "ack_mean": 0.86,
        "rst_mean": 0.004,
        "size_cv": 0.32,
        "iat_cv": 0.22,
    },
}


def _lognormal_with_mean(rng: np.random.Generator, mean: float, sigma: float, size: int) -> np.ndarray:
    mu = np.log(mean) - 0.5 * sigma**2
    return rng.lognormal(mu, sigma, size=size)


def _gamma_with_mean_cv(
    rng: np.random.Generator,
    mean: float,
    coefficient_of_variation: float,
    size: int,
) -> np.ndarray:
    cv = max(coefficient_of_variation, 1e-3)
    shape = 1.0 / (cv**2)
    scale = mean / shape
    return rng.gamma(shape, scale, size=size)


def _normal_clipped(
    rng: np.random.Generator,
    mean: float,
    std: float,
    size: int,
    low: float,
    high: float,
) -> np.ndarray:
    return np.clip(rng.normal(mean, std, size=size), low, high)


def generate_class_flows(class_id: int, count: int, rng: np.random.Generator) -> np.ndarray:
    """Generate raw flow rows for one semantic traffic class."""
    if count <= 0:
        return np.empty((0, len(FEATURE_NAMES)), dtype=np.float64)
    profile = CLASS_PROFILES[int(class_id)]

    duration = _lognormal_with_mean(
        rng, profile["duration_mean"], profile["duration_logsd"], count
    )
    packets = _gamma_with_mean_cv(rng, profile["packets_mean"], profile["packets_cv"], count)
    packets = np.maximum(packets, 2.0)
    byte_count = _gamma_with_mean_cv(rng, profile["bytes_mean"], profile["bytes_cv"], count)
    byte_count = np.maximum(byte_count, packets * 40.0)

    mean_packet_size = byte_count / packets
    mean_packet_size *= rng.lognormal(0.0, 0.08, size=count)
    packet_size_std = mean_packet_size * _gamma_with_mean_cv(
        rng, profile["size_cv"], 0.18, count
    )

    iat_mean_ms = (duration * 1000.0 / packets) * rng.lognormal(0.0, 0.10, size=count)
    iat_std_ms = iat_mean_ms * _gamma_with_mean_cv(rng, profile["iat_cv"], 0.20, count)

    syn_ratio = _normal_clipped(rng, profile["syn_mean"], 0.035, count, 0.0, 1.0)
    ack_ratio = _normal_clipped(rng, profile["ack_mean"], 0.045, count, 0.0, 1.0)
    rst_ratio = _normal_clipped(rng, profile["rst_mean"], 0.012, count, 0.0, 1.0)

    unique_ports = _gamma_with_mean_cv(rng, profile["ports_mean"], 0.35, count)
    unique_ports = np.maximum(np.round(unique_ports), 1.0)
    bytes_per_second = (byte_count / np.maximum(duration, 1e-3)) * rng.lognormal(
        0.0, 0.08, size=count
    )

    rows = np.column_stack(
        [
            duration,
            packets,
            byte_count,
            mean_packet_size,
            packet_size_std,
            iat_mean_ms,
            iat_std_ms,
            syn_ratio,
            ack_ratio,
            rst_ratio,
            unique_ports,
            bytes_per_second,
        ]
    )
    return rows.astype(np.float32)


def make_synthetic_flows(
    n_samples: int = 5000,
    seed: int = 42,
    class_proportions: Sequence[float] | np.ndarray = DEFAULT_CLASS_PROPORTIONS,
) -> tuple[np.ndarray, np.ndarray]:
    """Generate a shuffled synthetic flow classification dataset."""
    if int(n_samples) < 1:
        raise ValueError("n_samples must be positive")
    rng = np.random.default_rng(seed)
    proportions = np.asarray(class_proportions, dtype=np.float64)
    if proportions.shape[0] != len(CLASS_NAMES):
        raise ValueError("class_proportions must match the number of classes")
    if not np.isfinite(proportions).all() or np.any(proportions < 0.0) or proportions.sum() <= 0.0:
        raise ValueError("class_proportions must be finite, non-negative, and have positive sum")
    proportions = proportions / proportions.sum()
    counts = rng.multinomial(int(n_samples), proportions)

    xs: list[np.ndarray] = []
    ys: list[np.ndarray] = []
    for class_id, count in enumerate(counts):
        xs.append(generate_class_flows(class_id, int(count), rng))
        ys.append(np.full(int(count), class_id, dtype=np.int64))
    X = np.concatenate(xs, axis=0)
    y = np.concatenate(ys, axis=0)
    order = rng.permutation(len(y))
    return X[order], y[order]


def stratified_train_test_split(
    X: np.ndarray,
    y: np.ndarray,
    test_fraction: float,
    seed: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Create a deterministic stratified train/test split."""
    test_fraction = float(test_fraction)
    if not np.isfinite(test_fraction) or not 0.0 < test_fraction < 1.0:
        raise ValueError("test_fraction must be in the interval (0, 1)")
    rng = np.random.default_rng(seed)
    train_indices: list[np.ndarray] = []
    test_indices: list[np.ndarray] = []
    for class_id in np.unique(y):
        indices = np.flatnonzero(y == class_id)
        indices = indices[rng.permutation(len(indices))]
        test_count = int(round(len(indices) * test_fraction))
        test_count = min(max(test_count, 1), len(indices) - 1)
        test_indices.append(indices[:test_count])
        train_indices.append(indices[test_count:])

    train_idx = np.concatenate(train_indices)
    test_idx = np.concatenate(test_indices)
    train_idx = train_idx[rng.permutation(len(train_idx))]
    test_idx = test_idx[rng.permutation(len(test_idx))]
    return X[train_idx], y[train_idx], X[test_idx], y[test_idx]


def make_synthetic_dataset(
    n_samples: int,
    test_fraction: float,
    seed: int,
    class_proportions: Sequence[float] | np.ndarray = DEFAULT_CLASS_PROPORTIONS,
) -> SyntheticDataset:
    X, y = make_synthetic_flows(n_samples=n_samples, seed=seed, class_proportions=class_proportions)
    X_train, y_train, X_test, y_test = stratified_train_test_split(
        X, y, test_fraction=test_fraction, seed=seed + 17
    )
    return SyntheticDataset(X_train=X_train, y_train=y_train, X_test=X_test, y_test=y_test)


def normalize_train_test(
    X_train: np.ndarray,
    X_test: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, dict[str, list[float]]]:
    """Standardize features using training statistics only."""
    mean = X_train.mean(axis=0)
    std = X_train.std(axis=0)
    std = np.where(std < 1e-8, 1.0, std)
    stats = {"mean": mean.tolist(), "std": std.tolist()}
    return (
        ((X_train - mean) / std).astype(np.float32),
        ((X_test - mean) / std).astype(np.float32),
        stats,
    )


def save_dataset(
    dataset: SyntheticDataset,
    output_dir: str | Path,
    generation: dict[str, object] | None = None,
) -> dict[str, str]:
    """Persist a synthetic dataset in a compact, inspectable local format."""
    output_dir = ensure_directory(output_dir)
    arrays_path = output_dir / "synthetic_flows.npz"
    metadata_path = output_dir / "metadata.json"
    np.savez_compressed(
        arrays_path,
        X_train=dataset.X_train,
        y_train=dataset.y_train,
        X_test=dataset.X_test,
        y_test=dataset.y_test,
    )
    metadata = {
        "format": "flids-synthetic-flows-v1",
        "feature_names": list(dataset.feature_names),
        "class_names": list(dataset.class_names),
        "train_samples": len(dataset.y_train),
        "test_samples": len(dataset.y_test),
        "arrays_file": arrays_path.name,
        "generation": generation or {},
    }
    with metadata_path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(metadata, handle, indent=2)
        handle.write("\n")
    return {"arrays": str(arrays_path), "metadata": str(metadata_path)}


def load_dataset(dataset_dir: str | Path) -> SyntheticDataset:
    """Load a dataset previously written by save_dataset."""
    dataset_dir = Path(dataset_dir)
    metadata_path = dataset_dir / "metadata.json"
    with metadata_path.open("r", encoding="utf-8") as handle:
        metadata = json.load(handle)
    if metadata.get("format") != "flids-synthetic-flows-v1":
        raise ValueError("metadata.json has an unsupported synthetic dataset format")
    arrays_name = metadata.get("arrays_file", "synthetic_flows.npz")
    if not isinstance(arrays_name, str) or not arrays_name.strip():
        raise ValueError("metadata arrays_file must be a non-empty relative path")
    arrays_path = Path(arrays_name)
    dataset_root = dataset_dir.resolve()
    resolved_arrays_path = (dataset_root / arrays_path).resolve()
    if (
        arrays_path.is_absolute()
        or ".." in arrays_path.parts
        or not resolved_arrays_path.is_relative_to(dataset_root)
    ):
        raise ValueError("metadata arrays_file must stay inside the dataset directory")
    arrays_path = resolved_arrays_path
    required_arrays = {"X_train", "y_train", "X_test", "y_test"}
    feature_names = metadata.get("feature_names", list(FEATURE_NAMES))
    class_names = metadata.get("class_names", list(CLASS_NAMES))
    if not isinstance(feature_names, list) or not all(isinstance(x, str) and x for x in feature_names):
        raise ValueError("metadata feature_names must be a list of non-empty strings")
    if not isinstance(class_names, list) or not all(isinstance(x, str) and x for x in class_names):
        raise ValueError("metadata class_names must be a list of non-empty strings")
    with np.load(arrays_path) as arrays:
        missing = sorted(required_arrays - set(arrays.files))
        if missing:
            raise ValueError(f"dataset arrays are missing required keys: {', '.join(missing)}")
        return SyntheticDataset(
            X_train=arrays["X_train"].astype(np.float32),
            y_train=arrays["y_train"].astype(np.int64),
            X_test=arrays["X_test"].astype(np.float32),
            y_test=arrays["y_test"].astype(np.int64),
            feature_names=tuple(feature_names),
            class_names=tuple(class_names),
        )


def class_distribution(y: np.ndarray, num_classes: int = len(CLASS_NAMES)) -> list[int]:
    return [int(np.sum(y == class_id)) for class_id in range(num_classes)]
