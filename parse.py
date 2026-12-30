import error


def possession_index(statistics: list[dict]) -> int:
    """Returns the index for the possession statistic within the statistics list"""

    # Searching by name since the position of possession in the list isn't fixed.
    # The API leaves possession out of the list entirely until it has been generated
    for index, stat in enumerate(statistics):
        if stat["type"] == "Ball Possession":
            return index
    raise error.StatisticError("Possession has not yet been generated")


def find_fixture_id(response: list[dict], team_name: str) -> int | None:
    """Returns the ID of the team's live fixture, or None if it isn't playing"""

    # The team could be playing at home or away, so both names are checked
    for fixture in response:
        if team_name in (
            fixture["teams"]["home"]["name"],
            fixture["teams"]["away"]["name"],
        ):
            return fixture["fixture"]["id"]
    return None


def find_fixture(response: list[dict], fixture_id: int) -> dict:
    """Returns the fixture matching fixture_id from a fixture response"""

    for fixture in response:
        if fixture["fixture"]["id"] == fixture_id:
            return fixture
    raise error.FixtureError("Fixture not found")


def goal_difference(
    old_fixture_response: list[dict],
    new_fixture_response: list[dict],
    team_name: str,
    fixture_id: int,
) -> tuple[int, int]:
    """Returns the change in (friendly, rival) goals between the old and new response"""

    # Finding the fixture in both responses (raises FixtureError if it isn't there)
    old_fixture = find_fixture(old_fixture_response, fixture_id)
    new_fixture = find_fixture(new_fixture_response, fixture_id)

    # Figuring out if the chosen (friendly) team is "home" or "away"
    if old_fixture["teams"]["home"]["name"] == team_name:
        to_track_friendly = "home"
        to_track_rival = "away"
    else:
        to_track_friendly = "away"
        to_track_rival = "home"

    # Finding the goal difference for the friendly team and the rival team and returning it
    # in the form of a tuple. A difference above 1 means multiple goals between the two
    # responses, and a negative difference means a goal was disallowed (e.g. by VAR)
    old_goal_friendly = old_fixture["goals"][to_track_friendly]
    new_goal_friendly = new_fixture["goals"][to_track_friendly]
    friendly_goal_difference = new_goal_friendly - old_goal_friendly

    old_goal_rival = old_fixture["goals"][to_track_rival]
    new_goal_rival = new_fixture["goals"][to_track_rival]
    rival_goal_difference = new_goal_rival - old_goal_rival

    return (friendly_goal_difference, rival_goal_difference)


def check_status(response: list[dict], fixture_id: int) -> str:
    """Returns FT/AET/PEN if the match has finished, or PLAY for any other status.

    Raises MatchTerminationError if the match was called off, abandoned or awarded.
    """

    fixture = find_fixture(response, fixture_id)

    status = fixture["fixture"]["status"]["short"]
    if status in ("FT", "AET", "PEN"):
        return status
    elif status in ("PST", "CANC", "ABD", "AWD", "WO"):
        raise error.MatchTerminationError(status)
    else:
        return "PLAY"
