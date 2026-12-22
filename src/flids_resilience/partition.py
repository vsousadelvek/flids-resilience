"""Client data partitioning for local federated simulations."""

from __future__ import annotations

import numpy as np


def iid_partition(
    y: np.ndarray,
    num_clients: int,
    seed: int,
) -> list[np.ndarray]:
    """Shuffle and distribute indices as evenly as possible."""
    rng = np.random.default_rng(seed)
    indices = rng.permutation(len(y))
    parts = np.array_split(indices, num_clients)
    return [np.sort(part.astype(np.int64)) for part in parts]


def _repair_empty_partitions(
    parts: list[list[int]],
    rng: np.random.Generator,
    min_size: int,
) -> list[list[int]]:
    """Move samples from large shards so every client has data."""
    for client_id, part in enumerate(parts):
        while len(part) < min_size:
            donor_id = max(range(len(parts)), key=lambda idx: len(parts[idx]))
            donor = parts[donor_id]
            if donor is part or len(donor) <= min_size:
                break
            position = int(rng.integers(0, len(donor)))
            part.append(donor.pop(position))
    return parts


def dirichlet_partition(
    y: np.ndarray,
    num_clients: int,
    alpha: float,
    seed: int,
    min_size: int = 5,
    max_attempts: int = 50,
) -> list[np.ndarray]:
    """Partition labels with a class-wise Dirichlet distribution.

    Smaller alpha values create stronger label skew. The implementation keeps
    every index exactly once and performs a deterministic-size repair pass if
    a shard would otherwise be too small for local training.
    """
    if alpha <= 0:
        raise ValueError("alpha must be positive")
    rng = np.random.default_rng(seed)
    best_parts: list[list[int]] | None = None
    best_min_size = -1

    for _ in range(max_attempts):
        parts: list[list[int]] = [[] for _ in range(num_clients)]
        for class_id in np.unique(y):
            class_indices = np.flatnonzero(y == class_id)
            class_indices = class_indices[rng.permutation(len(class_indices))]
            proportions = rng.dirichlet(np.full(num_clients, alpha))
            counts = rng.multinomial(len(class_indices), proportions)
            offset = 0
            for client_id, count in enumerate(counts):
                if count:
                    parts[client_id].extend(class_indices[offset : offset + count].tolist())
                offset += int(count)
        min_observed = min(len(part) for part in parts)
        if min_observed > best_min_size:
            best_min_size = min_observed
            best_parts = [part.copy() for part in parts]
        if min_observed >= min_size:
            best_parts = parts
            break

    if best_parts is None:
        raise RuntimeError("Dirichlet partitioning failed unexpectedly")
    repaired = _repair_empty_partitions(best_parts, rng, min_size=min_size)
    arrays: list[np.ndarray] = []
    for part in repaired:
        if not part:
            raise RuntimeError("unable to create a non-empty Dirichlet partition")
        rng.shuffle(part)
        arrays.append(np.sort(np.asarray(part, dtype=np.int64)))
    return arrays


def partition_indices(
    y: np.ndarray,
    num_clients: int,
    method: str,
    seed: int,
    dirichlet_alpha: float = 0.5,
    min_size: int = 5,
) -> list[np.ndarray]:
    """Dispatch to a supported partition strategy."""
    if method == "iid":
        parts = iid_partition(y, num_clients=num_clients, seed=seed)
        if min(len(part) for part in parts) < min_size:
            raise ValueError("not enough samples for the requested IID client count")
        return parts
    if method == "dirichlet":
        return dirichlet_partition(
            y,
            num_clients=num_clients,
            alpha=dirichlet_alpha,
            seed=seed,
            min_size=min_size,
        )
    raise ValueError(f"unsupported partition method: {method}")


def partition_class_counts(
    y: np.ndarray,
    partitions: list[np.ndarray],
    num_classes: int,
) -> list[list[int]]:
    """Summarize class counts for every client shard."""
    matrix: list[list[int]] = []
    for indices in partitions:
        labels = y[indices]
        matrix.append([int(np.sum(labels == class_id)) for class_id in range(num_classes)])
    return matrix


def validate_partitions(partitions: list[np.ndarray], total_size: int) -> None:
    """Check disjointness and exact coverage of a partition collection."""
    concatenated = np.concatenate(partitions) if partitions else np.empty(0, dtype=np.int64)
    if len(concatenated) != total_size:
        raise ValueError("partitions do not cover the expected number of samples")
    if len(np.unique(concatenated)) != total_size:
        raise ValueError("partitions contain duplicate indices")
