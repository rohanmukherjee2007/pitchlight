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


def test_goal_difference_friendly_score():
    old_response_home = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "FRIENDLY"}, "away": {"name": "RIVAL"}},
            "goals": {"home": 0, "away": 0},
        }
    ]
    new_response_home = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "FRIENDLY"}, "away": {"name": "RIVAL"}},
            "goals": {"home": 1, "away": 0},
        }
    ]
    old_response_away = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "RIVAL"}, "away": {"name": "FRIENDLY"}},
            "goals": {"home": 0, "away": 0},
        }
    ]
    new_response_away = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "RIVAL"}, "away": {"name": "FRIENDLY"}},
            "goals": {"home": 0, "away": 2},
        }
    ]

    assert parse.goal_difference(
        old_response_home, new_response_home, "FRIENDLY", 1621418
    ) == (1, 0)
    assert parse.goal_difference(
        old_response_away, new_response_away, "FRIENDLY", 1621418
    ) == (2, 0)


def test_goal_difference_rival_score():
    old_response_home = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "FRIENDLY"}, "away": {"name": "RIVAL"}},
            "goals": {"home": 0, "away": 0},
        }
    ]
    new_response_home = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "FRIENDLY"}, "away": {"name": "RIVAL"}},
            "goals": {"home": 0, "away": 1},
        }
    ]
    assert parse.goal_difference(
        old_response_home, new_response_home, "FRIENDLY", 1621418
    ) == (0, 1)


def test_goal_difference_both_score():
    old_response_home = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "FRIENDLY"}, "away": {"name": "RIVAL"}},
            "goals": {"home": 0, "away": 0},
        }
    ]
    new_response_home = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "FRIENDLY"}, "away": {"name": "RIVAL"}},
            "goals": {"home": 2, "away": 1},
        }
    ]
    old_response_away = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "RIVAL"}, "away": {"name": "FRIENDLY"}},
            "goals": {"home": 2, "away": 2},
        }
    ]
    new_response_away = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "RIVAL"}, "away": {"name": "FRIENDLY"}},
            "goals": {"home": 4, "away": 3},
        }
    ]

    assert parse.goal_difference(
        old_response_home, new_response_home, "FRIENDLY", 1621418
    ) == (2, 1)
    assert parse.goal_difference(
        old_response_away, new_response_away, "FRIENDLY", 1621418
    ) == (1, 2)


def test_goal_difference_no_goal():
    old_response = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "FRIENDLY"}, "away": {"name": "RIVAL"}},
            "goals": {"home": 0, "away": 0},
        }
    ]
    new_response = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "FRIENDLY"}, "away": {"name": "RIVAL"}},
            "goals": {"home": 0, "away": 0},
        }
    ]
    assert parse.goal_difference(old_response, new_response, "FRIENDLY", 1621418) == (
        0,
        0,
    )


def test_goal_difference_goal_disallowed():
    old_response_friendly = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "FRIENDLY"}, "away": {"name": "RIVAL"}},
            "goals": {"home": 1, "away": 0},
        }
    ]
    new_response_friendly = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "FRIENDLY"}, "away": {"name": "RIVAL"}},
            "goals": {"home": 0, "away": 0},
        }
    ]
    old_response_rival = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "FRIENDLY"}, "away": {"name": "RIVAL"}},
            "goals": {"home": 2, "away": 3},
        }
    ]
    new_response_rival = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "FRIENDLY"}, "away": {"name": "RIVAL"}},
            "goals": {"home": 2, "away": 2},
        }
    ]

    assert parse.goal_difference(
        old_response_friendly, new_response_friendly, "FRIENDLY", 1621418
    ) == (-1, 0)
    assert parse.goal_difference(
        old_response_rival, new_response_rival, "FRIENDLY", 1621418
    ) == (0, -1)


def test_goal_difference_both_disallowed():
    old_response = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "FRIENDLY"}, "away": {"name": "RIVAL"}},
            "goals": {"home": 2, "away": 1},
        }
    ]
    new_response = [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": "FRIENDLY"}, "away": {"name": "RIVAL"}},
            "goals": {"home": 1, "away": 0},
        }
    ]

    assert parse.goal_difference(old_response, new_response, "FRIENDLY", 1621418) == (
        -1,
        -1,
    )
