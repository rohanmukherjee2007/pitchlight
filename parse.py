import error


def possession_index(statistics: list[dict]) -> int:
    """Returns the index for the possession statistic within the statistics array"""

    for index, stat in enumerate(statistics):
        if stat["type"] == "Ball Possession" and stat["value"] is not None:
            return index
    raise error.StatisticError("Possession has not yet been generated")


def goal_difference(
    old_fixture_response: list[dict],
    new_fixture_response: list[dict],
    team_name: str,
    fixture_id: int,
) -> tuple[int, int]:
    """Returns a pair of integer to indicate difference between previous and new response"""

    # Figuring out which team is "away" and which team is "home" and also raising an error
    # if the fixture is not being played
    old_fixture_found = False
    new_fixture_found = False
    for index, fixture in enumerate(old_fixture_response):
        if fixture["fixture"]["id"] == fixture_id:
            old_fixture_index = index
            if fixture["teams"]["home"]["name"] == team_name:
                to_track_friendly = "home"
                to_track_rival = "away"
            else:
                to_track_friendly = "away"
                to_track_rival = "home"
            old_fixture_found = True
            break
    if not old_fixture_found:
        raise error.FixtureError("Old fixture not found")

    for index, fixture in enumerate(new_fixture_response):
        if fixture["fixture"]["id"] == fixture_id:
            new_fixture_index = index
            new_fixture_found = True
            break
    if not new_fixture_found:
        raise error.FixtureError("New fixture not found")

    # Finding the goal difference for the friendly team and the rival team and returning it
    # in the form of a tuple
    old_goal_friendly = old_fixture_response[old_fixture_index]["goals"][
        to_track_friendly
    ]
    new_goal_friendly = new_fixture_response[new_fixture_index]["goals"][
        to_track_friendly
    ]
    friendly_goal_difference = new_goal_friendly - old_goal_friendly

    old_goal_rival = old_fixture_response[old_fixture_index]["goals"][to_track_rival]
    new_goal_rival = new_fixture_response[new_fixture_index]["goals"][to_track_rival]
    rival_goal_difference = new_goal_rival - old_goal_rival

    return (friendly_goal_difference, rival_goal_difference)
