"""Client data partitioning for local federated simulations."""

from __future__ import annotations

import numpy as np


def iid_partition(
    y: np.ndarray,
    num_clients: int,
    seed: int,
) -> list[np.ndarray]:
    """Shuffle and distribute indices as evenly as possible."""
    if int(num_clients) < 1:
        raise ValueError("num_clients must be positive")
    rng = np.random.default_rng(seed)
    indices = rng.permutation(len(y))
    parts = np.array_split(indices, num_clients)
    return [np.sort(part.astype(np.int64)) for part in parts]


def _repair_empty_partitions(
    parts: list[list[int]],
    rng: np.random.Generator,
    min_size: int,
) -> list[list[int]]:
    """Move samples from large shards so every client has data when feasible."""
    while True:
        deficient = [idx for idx, part in enumerate(parts) if len(part) < min_size]
        if not deficient:
            return parts
        client_id = deficient[0]
        donor_id = max(range(len(parts)), key=lambda idx: len(parts[idx]))
        donor = parts[donor_id]
        if donor_id == client_id or len(donor) <= min_size:
            raise RuntimeError("not enough samples to satisfy Dirichlet min_size for every client")
        position = int(rng.integers(0, len(donor)))
        parts[client_id].append(donor.pop(position))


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
    alpha = float(alpha)
    if not np.isfinite(alpha) or alpha <= 0:
        raise ValueError("alpha must be positive and finite")
    if int(num_clients) < 1:
        raise ValueError("num_clients must be positive")
    if int(min_size) < 1:
        raise ValueError("min_size must be positive")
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


def aligned_test_partition(
    y_train: np.ndarray,
    y_test: np.ndarray,
    train_partitions: list[np.ndarray],
    num_classes: int,
    seed: int,
    min_size: int = 1,
) -> list[np.ndarray]:
    """Assign holdout indices to clients approximately following train label skew.

    The split remains disjoint: only labels/counts from the already assigned
    training shards determine how the independent test rows are allocated. A
    largest-remainder allocation is used per class so every test index is
    assigned exactly once while preserving as much of each client's label
    distribution as integer counts allow.
    """
    y_train = np.asarray(y_train, dtype=np.int64)
    y_test = np.asarray(y_test, dtype=np.int64)
    num_clients = len(train_partitions)
    if num_clients < 1:
        raise ValueError("at least one train partition is required")
    if int(num_classes) < 1:
        raise ValueError("num_classes must be positive")
    if int(min_size) < 1:
        raise ValueError("min_size must be positive")
    rng = np.random.default_rng(seed)
    parts: list[list[int]] = [[] for _ in range(num_clients)]

    train_counts = np.zeros((int(num_classes), num_clients), dtype=np.int64)
    for client_id, indices in enumerate(train_partitions):
        labels = y_train[indices]
        for class_id in range(int(num_classes)):
            train_counts[class_id, client_id] = int(np.sum(labels == class_id))

    for class_value in np.unique(y_test):
        class_id = int(class_value)
        if not 0 <= class_id < int(num_classes):
            raise ValueError("test label outside expected class range")
        class_indices = np.flatnonzero(y_test == class_id)
        class_indices = class_indices[rng.permutation(len(class_indices))]
        weights = train_counts[class_id].astype(np.float64)
        if float(np.sum(weights)) <= 0.0:
            weights = np.ones(num_clients, dtype=np.float64)
        raw_counts = len(class_indices) * weights / float(np.sum(weights))
        counts = np.floor(raw_counts).astype(np.int64)
        remaining = int(len(class_indices) - np.sum(counts))
        fractional = raw_counts - counts
        tie_priority = rng.permutation(num_clients)
        allocation_order = sorted(
            range(num_clients),
            key=lambda idx: (-float(fractional[idx]), int(tie_priority[idx])),
        )
        for client_id in allocation_order[:remaining]:
            counts[client_id] += 1

        offset = 0
        for client_id, count in enumerate(counts):
            if count:
                parts[client_id].extend(class_indices[offset : offset + int(count)].tolist())
            offset += int(count)

    if len(y_test) < num_clients * int(min_size):
        raise ValueError("not enough test samples for the requested client count")
    parts = _repair_empty_partitions(parts, rng, min_size=min_size)
    arrays: list[np.ndarray] = []
    for part in parts:
        arrays.append(np.sort(np.asarray(part, dtype=np.int64)))
    return arrays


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
    if total_size and (int(np.min(concatenated)) < 0 or int(np.max(concatenated)) >= total_size):
        raise ValueError("partitions contain out-of-range indices")
