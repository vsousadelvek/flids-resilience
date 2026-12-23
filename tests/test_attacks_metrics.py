import numpy as np
import pytest

from flids_resilience.attacks import (
    TriggerSpec,
    apply_trigger,
    apply_update_attack,
    poison_training_copy,
)
from flids_resilience.detection import screen_updates
from flids_resilience.metrics import (
    backdoor_success_rate,
    classification_metrics,
    detection_binary_metrics,
    stealth_metrics,
)


def test_trigger_modifies_only_requested_features_and_rows():
    X = np.zeros((4, 5), dtype=np.float32)
    spec = TriggerSpec(feature_indices=(1, 3), values=(2.0, -1.0), target_class=0)
    output = apply_trigger(X, spec, [1, 3])
    assert output[1, 1] == 2.0
    assert output[3, 3] == -1.0
    assert output[0, 1] == 0.0
    assert X[1, 1] == 0.0


def test_poison_training_copy_relabels_controlled_fraction():
    rng = np.random.default_rng(4)
    X = rng.normal(size=(50, 5)).astype(np.float32)
    y = np.arange(50) % 5
    spec = TriggerSpec(feature_indices=(0,), values=(3.0,), target_class=0)
    _, y_poisoned, mask = poison_training_copy(X, y, 0.2, spec, seed=5)
    assert int(mask.sum()) == 10
    assert np.all(y_poisoned[mask] == 0)
    assert not np.any(mask & (y == 0))


def test_constrain_and_scale_respects_norm_cap():
    update = np.ones(10, dtype=np.float32)
    constrained, diagnostics = apply_update_attack(
        update,
        strategy="constrain_and_scale",
        client_weight=0.2,
        reference_norm=1.0,
        update_scale=10.0,
        replacement_scale=1.0,
        constraint_factor=1.5,
    )
    assert np.linalg.norm(constrained) <= 1.5 + 1e-5
    assert diagnostics["projection_factor"] < 1.0


def test_classification_and_backdoor_metrics():
    y_true = np.array([0, 1, 1, 2, 2, 2])
    y_pred = np.array([0, 1, 0, 2, 1, 2])
    metrics = classification_metrics(y_true, y_pred, 3, ["a", "b", "c"])
    assert 0.0 <= metrics["macro_f1"] <= 1.0
    assert set(metrics["per_class"]) == {"a", "b", "c"}
    assert metrics["support"] == len(y_true)
    empty = classification_metrics(np.array([], dtype=np.int64), np.array([], dtype=np.int64), 3)
    assert empty["support"] == 0
    with pytest.raises(ValueError, match="outside declared class range"):
        classification_metrics(np.array([3]), np.array([0]), 3)
    with pytest.raises(ValueError, match="class_names length"):
        classification_metrics(np.array([0]), np.array([0]), 2, ["only-one"])

    bsr = backdoor_success_rate(
        np.array([0, 1, 2, 3]),
        np.array([0, 0, 2, 0]),
        target_class=0,
    )
    assert bsr["evaluated"] == 3
    assert bsr["successes"] == 2
    assert abs(bsr["bsr"] - 2 / 3) < 1e-9


def test_detection_binary_metrics():
    stats = detection_binary_metrics([True, False, True, False], [True, False, False, False])
    assert stats["tp"] == 1
    assert stats["fp"] == 1
    assert stats["recall"] == 1.0
    assert stats["precision"] == 0.5


def test_stealth_metrics_are_bounded_for_compromised_positions():
    updates = [
        np.array([1.0, 0.0]),
        np.array([0.9, 0.1]),
        np.array([-2.0, 0.0]),
    ]
    metrics = stealth_metrics(updates, [2])
    entry = metrics["per_compromised_position"][2]
    assert -1.0 <= entry["cosine_similarity"] <= 1.0
    assert 0.0 <= entry["cosine_distance"] <= 2.0
    assert entry["normalized_l2_distance"] >= 0.0


def test_screen_updates_rejects_empty_nonfinite_and_invalid_threshold():
    with pytest.raises(ValueError, match="at least one update"):
        screen_updates([], z_threshold=2.5)
    with pytest.raises(ValueError, match="finite values"):
        screen_updates([np.array([float("nan")])], z_threshold=2.5)
    with pytest.raises(ValueError, match="z_threshold"):
        screen_updates([np.array([1.0])], z_threshold=0.0)


def test_stealth_metrics_reject_invalid_positions():
    with pytest.raises(ValueError, match="outside update range"):
        stealth_metrics([np.array([1.0])], [1])
    with pytest.raises(ValueError, match="unique"):
        stealth_metrics([np.array([1.0]), np.array([1.1])], [0, 0])
