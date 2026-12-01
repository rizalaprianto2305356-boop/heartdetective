import numpy as np
import pytest

from services.ahp_service import (
    DOMAINS,
    aggregate_judgments,
    build_matrix,
    calculate,
    pair_list,
)


def test_six_domains_have_fifteen_pairwise_comparisons():
    assert len(pair_list()) == 15


def test_equal_judgments_produce_equal_weights_and_zero_cr():
    judgments = {pair: 1 for pair in pair_list()}
    result = calculate(build_matrix(judgments))
    assert all(abs(result['weights'][d] - 1/6) < 1e-9 for d in DOMAINS)
    assert abs(result['cr']) < 1e-9
    assert result['consistent'] is True


def test_missing_pairwise_judgment_is_rejected():
    judgments = {pair: 1 for pair in pair_list()[:-1]}
    with pytest.raises(ValueError, match='Missing AHP judgment'):
        build_matrix(judgments)


def test_non_positive_judgment_is_rejected():
    judgments = {pair: 1 for pair in pair_list()}
    judgments[pair_list()[0]] = 0
    with pytest.raises(ValueError, match='greater than 0'):
        build_matrix(judgments)


def test_geometric_mean_aggregation():
    pair = pair_list()[0]
    first = {p: 1 for p in pair_list()}
    second = {p: 1 for p in pair_list()}
    first[pair] = 3
    second[pair] = 9
    aggregated = aggregate_judgments([first, second])
    assert aggregated[pair] == pytest.approx(np.sqrt(27))
