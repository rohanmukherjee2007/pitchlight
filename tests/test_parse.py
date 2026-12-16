import pytest

import error
import parse


def test_possession_index_finds_possession():
    possession_last = [
        {"type": "Yellow Cards", "value": 0},
        {"type": "Red Cards", "value": 1},
        {"type": "Ball Possession", "value": "55%"},
    ]
    possession_first = [
        {"type": "Ball Possession", "value": "55%"},
        {"type": "Red Cards", "value": 1},
        {"type": "Yellow Cards", "value": 0},
    ]

    assert parse.possession_index(possession_last) == 2
    assert parse.possession_index(possession_first) == 0


def test_possession_index_raises_when_missing():
    statistics = [
        {"type": "Yellow Cards", "value": 0},
        {"type": "Red Cards", "value": 1},
    ]

    with pytest.raises(
        error.StatisticError, match="Possession has not yet been generated"
    ):
        parse.possession_index(statistics)
