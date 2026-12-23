"""Controlled local benchmark for federated network intrusion detection resilience."""

from ._version import __version__
from .config import DEFAULT_CONFIG, load_config
from .data import CLASS_NAMES, FEATURE_NAMES, make_synthetic_dataset
from .simulator import run_federated_experiment

__all__ = [
    "CLASS_NAMES",
    "DEFAULT_CONFIG",
    "FEATURE_NAMES",
    "__version__",
    "load_config",
    "make_synthetic_dataset",
    "run_federated_experiment",
]
