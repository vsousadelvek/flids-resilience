import numpy as np

from flids_resilience.data import FEATURE_NAMES, make_synthetic_dataset
from flids_resilience.partition import dirichlet_partition, iid_partition, validate_partitions


def test_synthetic_dataset_is_deterministic_and_stratified():
    first = make_synthetic_dataset(n_samples=500, test_fraction=0.25, seed=7)
    second = make_synthetic_dataset(n_samples=500, test_fraction=0.25, seed=7)

    assert first.X_train.shape[1] == len(FEATURE_NAMES)
    assert len(first.y_train) + len(first.y_test) == 500
    np.testing.assert_allclose(first.X_train, second.X_train)
    np.testing.assert_array_equal(first.y_train, second.y_train)
    assert len(np.unique(first.y_train)) == 5
    assert len(np.unique(first.y_test)) == 5
    assert np.all(np.isfinite(first.X_train))
    assert np.all(np.isfinite(first.X_test))


def test_iid_partition_covers_indices_without_duplicates():
    y = np.arange(200) % 5
    parts = iid_partition(y, num_clients=5, seed=3)
    validate_partitions(parts, len(y))
    assert len(parts) == 5
    assert min(len(part) for part in parts) >= 39


def test_dirichlet_partition_covers_indices_without_duplicates():
    rng = np.random.default_rng(10)
    y = rng.integers(0, 5, size=500)
    parts = dirichlet_partition(y, num_clients=5, alpha=0.5, seed=3, min_size=5)
    validate_partitions(parts, len(y))
    assert len(parts) == 5
    assert min(len(part) for part in parts) >= 1
