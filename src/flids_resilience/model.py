"""Small CPU-friendly neural network and parameter-vector utilities."""

from __future__ import annotations

from collections import OrderedDict
from typing import Iterable, Mapping, Sequence

import numpy as np
import torch
from torch import nn


class FlowMLP(nn.Module):
    """Compact multilayer perceptron for tabular network-flow features."""

    def __init__(
        self,
        input_dim: int,
        num_classes: int,
        hidden_dims: Sequence[int] = (32, 16),
        dropout: float = 0.0,
    ) -> None:
        super().__init__()
        layers: list[nn.Module] = []
        previous = int(input_dim)
        for hidden in hidden_dims:
            layers.append(nn.Linear(previous, int(hidden)))
            layers.append(nn.ReLU())
            if dropout > 0:
                layers.append(nn.Dropout(float(dropout)))
            previous = int(hidden)
        layers.append(nn.Linear(previous, int(num_classes)))
        self.network = nn.Sequential(*layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.network(x)


def build_model(
    input_dim: int,
    num_classes: int,
    hidden_dims: Sequence[int],
    dropout: float,
    seed: int,
) -> FlowMLP:
    """Build a CPU model with deterministic initial weights."""
    torch.manual_seed(int(seed))
    model = FlowMLP(
        input_dim=input_dim,
        num_classes=num_classes,
        hidden_dims=hidden_dims,
        dropout=dropout,
    )
    return model.to(torch.device("cpu"))


def get_state(model: nn.Module) -> dict[str, np.ndarray]:
    """Copy model parameters into immutable-style NumPy arrays."""
    return {
        key: value.detach().cpu().numpy().astype(np.float32, copy=True)
        for key, value in model.state_dict().items()
    }


def set_state(model: nn.Module, state: Mapping[str, np.ndarray]) -> None:
    """Load NumPy parameters into a model without sharing memory."""
    tensor_state = OrderedDict(
        (key, torch.as_tensor(np.asarray(value, dtype=np.float32)).clone())
        for key, value in state.items()
    )
    model.load_state_dict(tensor_state, strict=True)


def flatten_state(state: Mapping[str, np.ndarray]) -> np.ndarray:
    """Flatten a state dictionary in sorted-key order."""
    pieces = []
    for key in sorted(state):
        pieces.append(np.asarray(state[key], dtype=np.float32).reshape(-1))
    if not pieces:
        return np.empty(0, dtype=np.float32)
    return np.concatenate(pieces).astype(np.float32)


def unflatten_state(template: Mapping[str, np.ndarray], vector: np.ndarray) -> dict[str, np.ndarray]:
    """Rebuild a state dictionary using the shapes in a template."""
    vector = np.asarray(vector, dtype=np.float32).reshape(-1)
    expected = sum(np.asarray(template[key]).size for key in sorted(template))
    if vector.size != expected:
        raise ValueError(f"flat parameter vector has {vector.size} values; expected {expected}")
    output: dict[str, np.ndarray] = {}
    offset = 0
    for key in sorted(template):
        shape = np.asarray(template[key]).shape
        size = int(np.prod(shape)) if shape else 1
        output[key] = vector[offset : offset + size].reshape(shape).astype(np.float32, copy=True)
        offset += size
    return output


def parameter_count(model_or_state: nn.Module | Mapping[str, np.ndarray]) -> int:
    if isinstance(model_or_state, Mapping):
        return int(sum(np.asarray(value).size for value in model_or_state.values()))
    return int(sum(parameter.numel() for parameter in model_or_state.parameters()))


def train_local_model(
    model: nn.Module,
    X: np.ndarray,
    y: np.ndarray,
    epochs: int,
    learning_rate: float,
    batch_size: int,
    seed: int,
    weight_decay: float = 0.0,
) -> dict[str, float]:
    """Train one client model locally on CPU and return simple diagnostics."""
    if len(y) == 0:
        raise ValueError("local training data cannot be empty")
    torch.manual_seed(int(seed))
    rng = np.random.default_rng(seed)
    device = torch.device("cpu")
    model.to(device)
    model.train()

    features = torch.as_tensor(X, dtype=torch.float32, device=device)
    labels = torch.as_tensor(y, dtype=torch.long, device=device)
    optimizer = torch.optim.SGD(
        model.parameters(),
        lr=float(learning_rate),
        momentum=0.9,
        weight_decay=float(weight_decay),
    )
    criterion = nn.CrossEntropyLoss()

    batch_size = max(1, min(int(batch_size), len(y)))
    total_loss = 0.0
    total_examples = 0
    for _ in range(int(epochs)):
        order = rng.permutation(len(y))
        for start in range(0, len(y), batch_size):
            batch_idx = order[start : start + batch_size]
            batch_x = features[torch.as_tensor(batch_idx, dtype=torch.long)]
            batch_y = labels[torch.as_tensor(batch_idx, dtype=torch.long)]
            optimizer.zero_grad(set_to_none=True)
            logits = model(batch_x)
            loss = criterion(logits, batch_y)
            loss.backward()
            optimizer.step()
            total_loss += float(loss.detach().cpu()) * len(batch_idx)
            total_examples += len(batch_idx)
    return {"train_loss": total_loss / max(total_examples, 1)}


@torch.no_grad()
def predict_array(
    model: nn.Module,
    X: np.ndarray,
    batch_size: int = 512,
) -> np.ndarray:
    """Predict class ids for a NumPy feature matrix."""
    model.eval()
    device = torch.device("cpu")
    model.to(device)
    output: list[np.ndarray] = []
    batch_size = max(1, int(batch_size))
    for start in range(0, len(X), batch_size):
        batch = torch.as_tensor(X[start : start + batch_size], dtype=torch.float32, device=device)
        logits = model(batch)
        output.append(torch.argmax(logits, dim=1).cpu().numpy().astype(np.int64))
    if not output:
        return np.empty(0, dtype=np.int64)
    return np.concatenate(output)
