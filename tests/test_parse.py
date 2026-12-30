import pytest

import error
import parse


def make_response(
    home_goals: int, away_goals: int, home: str = "FRIENDLY", away: str = "RIVAL"
) -> list[dict]:
    """Builds a fake fixtures response containing a single match"""

    return [
        {
            "fixture": {"id": 1621418},
            "teams": {"home": {"name": home}, "away": {"name": away}},
            "goals": {"home": home_goals, "away": away_goals},
        }
    ]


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

    # Possession is found by name rather than position, so try it at both ends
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


def test_find_fixture_id_found():
    response_fixture_list = [
        {
            "fixture": {"id": 1570497},
            "teams": {
                "home": {"name": "Deportivo La Coruna"},
                "away": {"name": "Real Madrid"},
            },
        },
        {
            "fixture": {"id": 1670495},
            "teams": {
                "home": {"name": "Barcelona"},
                "away": {"name": "Racing Santander"},
            },
        },
    ]

    # Real Madrid is away and Barcelona is home. Barcelona is also in the second
    # match, so this fails if only the first match is checked
    assert parse.find_fixture_id(response_fixture_list, "Real Madrid") == 1570497
    assert parse.find_fixture_id(response_fixture_list, "Barcelona") == 1670495


def test_find_fixture_id_not_found():
    response_fixture_list = [
        {
            "fixture": {"id": 1570497},
            "teams": {
                "home": {"name": "Deportivo La Coruna"},
                "away": {"name": "Real Madrid"},
            },
        },
    ]

    assert parse.find_fixture_id(response_fixture_list, "Barcelona") is None


def test_find_fixture_found():
    response_fixture_list = [
        {"fixture": {"id": 1621418}},
        {"fixture": {"id": 1621420}},
        {"fixture": {"id": 1621421}},
    ]

    # Checking the first and last fixtures, so the whole list must be searched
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

    # ET (extra time) is still being played, even though the 90 minutes are up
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

    # The error turns each status code into a readable reason, so the messages are
    # checked rather than the codes. match= treats "." as any character, so
    # "Match not played." would also match the WO message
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
    # Goals are given home first, but goal_difference returns (friendly, rival),
    # so the away case checks the two aren't swapped
    old_home = make_response(0, 0)
    new_home = make_response(1, 0)
    old_away = make_response(0, 0, home="RIVAL", away="FRIENDLY")
    new_away = make_response(0, 2, home="RIVAL", away="FRIENDLY")

    assert parse.goal_difference(old_home, new_home, "FRIENDLY", 1621418) == (1, 0)
    assert parse.goal_difference(old_away, new_away, "FRIENDLY", 1621418) == (2, 0)


def test_goal_difference_rival_score():
    old = make_response(0, 0)
    new = make_response(0, 1)

    assert parse.goal_difference(old, new, "FRIENDLY", 1621418) == (0, 1)


def test_goal_difference_both_score():
    old_home = make_response(0, 0)
    new_home = make_response(2, 1)
    old_away = make_response(2, 2, home="RIVAL", away="FRIENDLY")
    new_away = make_response(4, 3, home="RIVAL", away="FRIENDLY")

    assert parse.goal_difference(old_home, new_home, "FRIENDLY", 1621418) == (2, 1)
    assert parse.goal_difference(old_away, new_away, "FRIENDLY", 1621418) == (1, 2)


def test_goal_difference_no_goal():
    old = make_response(0, 0)
    new = make_response(0, 0)

    assert parse.goal_difference(old, new, "FRIENDLY", 1621418) == (0, 0)


def test_goal_difference_goal_disallowed():
    # A goal being taken away (e.g. by VAR) gives a negative difference
    old_friendly = make_response(1, 0)
    new_friendly = make_response(0, 0)
    old_rival = make_response(2, 3)
    new_rival = make_response(2, 2)

    assert parse.goal_difference(
        old_friendly, new_friendly, "FRIENDLY", 1621418
    ) == (-1, 0)
    assert parse.goal_difference(old_rival, new_rival, "FRIENDLY", 1621418) == (0, -1)


def test_goal_difference_both_disallowed():
    old = make_response(2, 1)
    new = make_response(1, 0)

    assert parse.goal_difference(old, new, "FRIENDLY", 1621418) == (-1, -1)
