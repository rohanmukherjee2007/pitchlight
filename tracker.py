import json
import time

import error
import fetch
import parse


def track(fixture_id: int, team_name: str, initial_response: list[dict]) -> None:
    """Tracks a live match, printing possession and goals every 60 seconds.

    fixture_id and team_name identify the match and the team to follow.
    initial_response is the fixtures response the match was found in, used as the
    first score to compare goals against, which saves an extra API call.

    Stops once the match finishes (FT, AET or PEN), is called off or abandoned,
    or disappears from the live fixtures.
    """

    FIXTURE_ID = fixture_id
    TEAM = team_name

    # Fetching the statistics once before the loop to get the team's index in the list
    # --- Calling the API for the data ---
    response = fetch.fetch_statistics(FIXTURE_ID)

    # The statistics endpoint can be empty, usually because the match has only just
    # started, so keep trying every 120 seconds until the API returns data
    while len(response) == 0:
        print("Statistic endpoint is currently empty. Waiting for 120 seconds")
        time.sleep(120)
        print("Calling the endpoint again")
        response = fetch.fetch_statistics(FIXTURE_ID)

    # The statistics response has one entry per team, so the chosen team is at index
    # 0 or 1. Worked out once here since the order stays the same for the whole match
    team_index = 0 if response[0]["team"]["name"] == TEAM else 1

    # The response the match was found in becomes the first one to compare goals
    # against, so no extra fixtures call is needed before the loop
    old_fixture_response = initial_response

    # Setting the match status to PLAY at the beginning
    match_status = "PLAY"

    # Checking possession and goals every 60 seconds until the match ends
    while match_status == "PLAY":
        # --- Calling the API for the data ---
        response = fetch.fetch_statistics(FIXTURE_ID)

        # Fetching the index for the possession in the statistics list
        try:
            statistics = response[team_index]["statistics"]
            possession_index = parse.possession_index(statistics)
        except error.StatisticError as e:
            # If possession hasn't been generated yet then skip this iteration
            # (including the goal check) and try again in 60 seconds
            print(e)
            time.sleep(60)
            continue

        new_fixture_response = fetch.fetch_fixtures()

        # Converting the raw possession into a useable possession integer
        team_possession = int(statistics[possession_index]["value"][:-1])
        # Rival possession will always be 100 - team_possession
        rival_possession = 100 - team_possession
        print(
            f"Team Possession: {team_possession} \nRival Possession: {rival_possession}"
        )

        # Comparing goals against the previous response to detect new goals.
        # Checking > 0 (rather than just truthiness) so a disallowed goal's -1 is
        # ignored
        try:
            friendly_difference, rival_difference = parse.goal_difference(
                old_fixture_response, new_fixture_response, TEAM, FIXTURE_ID
            )
        except error.FixtureError:
            print("Match is no longer live")
            break
        if friendly_difference > 0:
            print("Friendly has scored a goal")
        if rival_difference > 0:
            print("Rival has scored a goal")

        # This response becomes the one to compare against in the next iteration
        old_fixture_response = new_fixture_response

        # Checking the match status to determine whether to stop looping
        try:
            match_status = parse.check_status(new_fixture_response, FIXTURE_ID)
        except error.MatchTerminationError as e:
            print(e)
            break

        # Only sleeping if the match is still being played
        if match_status == "PLAY":
            time.sleep(60)
