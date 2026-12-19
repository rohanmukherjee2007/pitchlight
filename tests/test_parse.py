import pytest

import error
import parse


def test_possession_index_found():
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


def test_possession_index_not_found():
    statistics = [
        {"type": "Yellow Cards", "value": 0},
        {"type": "Red Cards", "value": 1},
    ]

    with pytest.raises(
        error.StatisticError, match="Possession has not yet been generated"
    ):
        parse.possession_index(statistics)


def test_find_fixture_found():
    response_fixture_list = [
        {"fixture": {"id": 1621418}},
        {"fixture": {"id": 1621420}},
        {"fixture": {"id": 1621421}},
    ]

    found_id_first = 1621418
    required_first = {"fixture": {"id": 1621418}}

    found_id_last = 1621421
    required_last = {"fixture": {"id": 1621421}}

    assert parse.find_fixture(response_fixture_list, found_id_first) == required_first
    assert parse.find_fixture(response_fixture_list, found_id_last) == required_last


def test_find_fixture_not_found():
    response_fixture_list = [
        {"fixture": {"id": 1621418}},
        {"fixture": {"id": 1621420}},
        {"fixture": {"id": 1621421}},
    ]
    not_found_id = 1758476

    with pytest.raises(error.FixtureError, match="Fixture not found"):
        parse.find_fixture(response_fixture_list, not_found_id)


def test_check_status_ended_or_ongoing():
    response_fixture_list = [
        {"fixture": {"id": 1621418, "status": {"short": "FT"}}},
        {"fixture": {"id": 1621420, "status": {"short": "AET"}}},
        {"fixture": {"id": 1621421, "status": {"short": "PEN"}}},
        {"fixture": {"id": 1621432, "status": {"short": "1H"}}},
        {"fixture": {"id": 1621434, "status": {"short": "ET"}}},
    ]

    assert parse.check_status(response_fixture_list, 1621418) == "FT"
    assert parse.check_status(response_fixture_list, 1621420) == "AET"
    assert parse.check_status(response_fixture_list, 1621421) == "PEN"
    assert parse.check_status(response_fixture_list, 1621432) == "PLAY"
    assert parse.check_status(response_fixture_list, 1621434) == "PLAY"


def test_check_status_terminated():
    response_fixture_list = [
        {"fixture": {"id": 1621418, "status": {"short": "PST"}}},
        {"fixture": {"id": 1621420, "status": {"short": "CANC"}}},
        {"fixture": {"id": 1621421, "status": {"short": "ABD"}}},
        {"fixture": {"id": 1621432, "status": {"short": "AWD"}}},
        {"fixture": {"id": 1621434, "status": {"short": "WO"}}},
    ]

    with pytest.raises(error.MatchTerminationError, match="Match has been postponed."):
        parse.check_status(response_fixture_list, 1621418)
    with pytest.raises(error.MatchTerminationError, match="Match has been cancelled."):
        parse.check_status(response_fixture_list, 1621420)
    with pytest.raises(error.MatchTerminationError, match="Match has been abandoned."):
        parse.check_status(response_fixture_list, 1621421)
    with pytest.raises(error.MatchTerminationError, match="Match not played."):
        parse.check_status(response_fixture_list, 1621432)
    with pytest.raises(
        error.MatchTerminationError, match="Match not played, absence of a team."
    ):
        parse.check_status(response_fixture_list, 1621434)
