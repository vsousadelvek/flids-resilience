import json

import numpy as np
import pytest

from flids_resilience.data import (
    FEATURE_NAMES,
    SyntheticDataset,
    load_dataset,
    make_synthetic_dataset,
    save_dataset,
)
from flids_resilience.partition import (
    aligned_test_partition,
    dirichlet_partition,
    iid_partition,
    validate_partitions,
)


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
    assert min(len(part) for part in parts) >= 5


def test_validate_partitions_rejects_out_of_range_indices():
    with pytest.raises(ValueError, match="out-of-range"):
        validate_partitions([np.array([0, 3])], total_size=2)


def test_aligned_test_partition_follows_train_label_ownership():
    y_train = np.array([0] * 20 + [1] * 20)
    train_partitions = [np.arange(0, 20), np.arange(20, 40)]
    y_test = np.array([0] * 5 + [1] * 5)

    parts = aligned_test_partition(
        y_train,
        y_test,
        train_partitions,
        num_classes=2,
        seed=11,
        min_size=1,
    )

    validate_partitions(parts, len(y_test))
    assert np.all(y_test[parts[0]] == 0)
    assert np.all(y_test[parts[1]] == 1)
    assert len(parts[0]) == 5
    assert len(parts[1]) == 5


def test_synthetic_dataset_rejects_out_of_range_labels():
    X_train = np.zeros((2, len(FEATURE_NAMES)), dtype=np.float32)
    X_test = np.zeros((1, len(FEATURE_NAMES)), dtype=np.float32)
    with pytest.raises(ValueError, match="outside the declared class range"):
        SyntheticDataset(
            X_train=X_train,
            y_train=np.array([0, 99], dtype=np.int64),
            X_test=X_test,
            y_test=np.array([0], dtype=np.int64),
        )


def test_dataset_save_load_roundtrip_preserves_generation_metadata(tmp_path):
    dataset = make_synthetic_dataset(n_samples=200, test_fraction=0.25, seed=19)
    generation = {
        "generator": "make_synthetic_dataset",
        "n_samples": 200,
        "seed": 19,
        "test_fraction": 0.25,
    }
    save_dataset(dataset, tmp_path, generation=generation)
    loaded = load_dataset(tmp_path)

    np.testing.assert_allclose(loaded.X_train, dataset.X_train)
    np.testing.assert_array_equal(loaded.y_train, dataset.y_train)
    np.testing.assert_allclose(loaded.X_test, dataset.X_test)
    np.testing.assert_array_equal(loaded.y_test, dataset.y_test)
    metadata = json.loads((tmp_path / "metadata.json").read_text(encoding="utf-8"))
    assert metadata["generation"] == generation


def test_load_dataset_rejects_missing_required_arrays(tmp_path):
    dataset = make_synthetic_dataset(n_samples=200, test_fraction=0.25, seed=23)
    save_dataset(dataset, tmp_path)
    np.savez_compressed(
        tmp_path / "synthetic_flows.npz",
        X_train=dataset.X_train,
        y_train=dataset.y_train,
        X_test=dataset.X_test,
    )
    with pytest.raises(ValueError, match="missing required keys"):
        load_dataset(tmp_path)


def test_load_dataset_rejects_unsupported_format(tmp_path):
    dataset = make_synthetic_dataset(n_samples=200, test_fraction=0.25, seed=29)
    save_dataset(dataset, tmp_path)
    metadata_path = tmp_path / "metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata["format"] = "unsupported"
    metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
    with pytest.raises(ValueError, match="unsupported synthetic dataset format"):
        load_dataset(tmp_path)


def test_load_dataset_rejects_array_path_escape(tmp_path):
    dataset = make_synthetic_dataset(n_samples=200, test_fraction=0.25, seed=31)
    save_dataset(dataset, tmp_path)
    metadata_path = tmp_path / "metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata["arrays_file"] = "../synthetic_flows.npz"
    metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
    with pytest.raises(ValueError, match="inside the dataset directory"):
        load_dataset(tmp_path)


def test_load_dataset_rejects_malformed_name_metadata(tmp_path):
    dataset = make_synthetic_dataset(n_samples=200, test_fraction=0.25, seed=37)
    save_dataset(dataset, tmp_path)
    metadata_path = tmp_path / "metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata["class_names"] = "not-a-list"
    metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
    with pytest.raises(ValueError, match="class_names"):
        load_dataset(tmp_path)
