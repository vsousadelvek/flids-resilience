import numpy as np
import pytest

from flids_resilience.aggregators import (
    aggregate_updates,
    clipped_fedavg,
    coordinatewise_median,
    krum,
    trimmed_mean,
    weighted_fedavg,
)


def test_weighted_fedavg_uses_sample_weights():
    updates = [np.array([1.0, 1.0]), np.array([3.0, 3.0]), np.array([100.0, 100.0])]
    result, info = weighted_fedavg(updates, [0.5, 0.25, 0.25])
    np.testing.assert_allclose(result, [26.25, 26.25], rtol=1e-6)
    assert info["method"] == "fedavg"


def test_clipped_fedavg_limits_large_norms():
    updates = [np.array([1.0, 0.0]), np.array([1.2, 0.0]), np.array([100.0, 0.0])]
    result, info = clipped_fedavg(updates, [1 / 3, 1 / 3, 1 / 3], clip_norm=2.0)
    assert max(info["clipping_factors"]) <= 1.0
    assert min(info["clipping_factors"]) < 1.0
    assert result[0] < 35.0


def test_coordinatewise_median_resists_outlier():
    updates = [np.array([1.0, 10.0]), np.array([2.0, 11.0]), np.array([100.0, 12.0])]
    result, _ = coordinatewise_median(updates)
    np.testing.assert_allclose(result, [2.0, 11.0])


def test_trimmed_mean_removes_extreme_coordinatewise_values():
    updates = [np.array([0.0, 10.0]), np.array([1.0, 11.0]), np.array([100.0, 12.0])]
    result, info = trimmed_mean(updates, trim_fraction=1 / 3)
    np.testing.assert_allclose(result, [1.0, 11.0], rtol=1e-6)
    assert info["trim_count_per_side"] == 1


def test_krum_prefers_dense_honest_cluster():
    updates = [
        np.array([1.0, 1.0, 0.5]),
        np.array([1.1, 0.9, 0.4]),
        np.array([0.9, 1.1, 0.6]),
        np.array([100.0, 100.0, 100.0]),
    ]
    _, info = krum(updates, num_byzantine=1)
    assert info["selected_indices"][0] in {0, 1, 2}


def test_aggregate_dispatch_supports_multi_krum():
    updates = [np.ones(4), np.ones(4) * 1.1, np.ones(4) * 0.9, np.ones(4) * 50]
    result, info = aggregate_updates(
        updates,
        [1, 1, 1, 1],
        method="multi_krum",
        num_byzantine=1,
        multi_krum_count=2,
    )
    assert result.shape == (4,)
    assert len(info["selected_indices"]) == 2


def test_krum_rejects_impossible_neighborhood():
    updates = [np.ones(3), np.ones(3) * 1.1, np.ones(3) * 0.9]
    with pytest.raises(ValueError, match="no usable Krum neighbor"):
        krum(updates, num_byzantine=1)


def test_aggregators_reject_nonfinite_updates_and_weights():
    with pytest.raises(ValueError, match="finite values"):
        weighted_fedavg([np.array([1.0]), np.array([float("nan")])], [0.5, 0.5])
    with pytest.raises(ValueError, match="finite values"):
        weighted_fedavg([np.array([1.0]), np.array([2.0])], [0.5, float("inf")])


def test_robust_aggregators_validate_direct_hyperparameters():
    updates = [np.ones(2), np.ones(2) * 1.1, np.ones(2) * 0.9]
    with pytest.raises(ValueError, match="clip_norm"):
        clipped_fedavg(updates, [1, 1, 1], clip_norm=0.0)
    with pytest.raises(ValueError, match="trim_fraction"):
        trimmed_mean(updates, trim_fraction=-0.1)
    with pytest.raises(ValueError, match="non-negative"):
        krum(updates, num_byzantine=-1)
