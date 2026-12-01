"""AHP utilities for deriving D1-D6 assessment weights."""
from __future__ import annotations

from itertools import combinations
from typing import Iterable

import numpy as np

DOMAINS = ["D1", "D2", "D3", "D4", "D5", "D6"]
RI_TABLE = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}


def pair_list(domains: Iterable[str] = DOMAINS):
    return list(combinations(list(domains), 2))


def build_matrix(judgments: dict[tuple[str, str], float], domains=DOMAINS) -> np.ndarray:
    domains = list(domains)
    n = len(domains)
    index = {d: i for i, d in enumerate(domains)}
    matrix = np.ones((n, n), dtype=float)
    expected_pairs = set(combinations(domains, 2))
    provided_pairs = set(judgments)
    missing_pairs = expected_pairs - provided_pairs
    if missing_pairs:
        raise ValueError(f"Missing AHP judgment: {sorted(missing_pairs)[0]}")
    for (left, right), value in judgments.items():
        if left not in index or right not in index:
            raise ValueError(f"Unknown domain in comparison: {left}, {right}")
        value = float(value)
        if value <= 0:
            raise ValueError("AHP judgment must be greater than 0.")
        i, j = index[left], index[right]
        matrix[i, j] = value
        matrix[j, i] = 1.0 / value
    return matrix


def calculate(matrix: np.ndarray, domains=DOMAINS) -> dict:
    """Calculate normalized eigenvector weights and consistency metrics."""
    matrix = np.asarray(matrix, dtype=float)
    n = matrix.shape[0]
    if matrix.shape != (n, n):
        raise ValueError("AHP matrix must be square.")
    if n not in RI_TABLE:
        raise ValueError(f"No RI value configured for matrix size {n}.")

    eigenvalues, eigenvectors = np.linalg.eig(matrix)
    max_index = int(np.argmax(eigenvalues.real))
    lambda_max = float(eigenvalues[max_index].real)
    vector = np.abs(eigenvectors[:, max_index].real)
    weights = vector / vector.sum()

    ci = 0.0 if n <= 1 else (lambda_max - n) / (n - 1)
    ri = RI_TABLE[n]
    cr = 0.0 if ri == 0 else ci / ri

    return {
        "domains": list(domains),
        "weights": {domain: float(weight) for domain, weight in zip(domains, weights)},
        "lambda_max": lambda_max,
        "ci": float(ci),
        "ri": ri,
        "cr": float(cr),
        "consistent": cr <= 0.10,
    }


def aggregate_judgments(expert_judgments: list[dict[tuple[str, str], float]]) -> dict[tuple[str, str], float]:
    """Aggregate multiple experts using the geometric mean for each pair."""
    if not expert_judgments:
        raise ValueError("At least one expert judgment set is required.")
    pairs = pair_list()
    result = {}
    for pair in pairs:
        values = [float(j[pair]) for j in expert_judgments if pair in j]
        if len(values) != len(expert_judgments):
            raise ValueError(f"Missing judgment for pair {pair}.")
        if any(value <= 0 for value in values):
            raise ValueError(f"AHP judgment must be greater than 0 for pair {pair}.")
        result[pair] = float(np.prod(values) ** (1.0 / len(values)))
    return result
