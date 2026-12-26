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

    Raises NoDataError if no statistics arrive within 20 minutes, or if possession is
    still missing 10 minutes after that.
    """

    # Fetching the statistics once before the loop to get the team's index in the list
    # --- Calling the API for the data ---
    response = fetch.fetch_statistics(fixture_id)

    # The statistics endpoint can be empty, usually because the match has only just
    # started, so keep trying every 120 seconds until the API returns data.
    # Tries for 20 minutes before stopping.
    minutes_passed = 0
    while len(response) == 0:
        if minutes_passed >= 20:
            raise error.NoDataError(
                "No statistic data has been received for 20 minutes. Stopping."
            )
        print("Statistic endpoint is currently empty. Waiting for 120 seconds")
        time.sleep(120)
        minutes_passed += 2
        print("Calling the endpoint again")
        response = fetch.fetch_statistics(fixture_id)

    # The statistics response has one entry per team, so the chosen team is at index
    # 0 or 1. Worked out once here since the order stays the same for the whole match
    team_index = 0 if response[0]["team"]["name"] == team_name else 1

    # The response the match was found in becomes the first one to compare goals
    # against, so no extra fixtures call is needed before the loop
    old_fixture_response = initial_response

    # Setting the match status to PLAY at the beginning
    match_status = "PLAY"

    # Counting the minutes without possession, since some matches may never get it.
    # Never reset, because possession doesn't disappear once it has been generated
    minutes_without_possession = 0

    # Checking possession and goals every 60 seconds until the match ends
    while match_status == "PLAY":
        # --- Calling the API for the data ---
        response = fetch.fetch_statistics(fixture_id)

        # Fetching the index for the possession in the statistics list
        try:
            statistics = response[team_index]["statistics"]
            possession_index = parse.possession_index(statistics)
        except error.StatisticError as e:
            # If possession hasn't been generated yet then skip this iteration
            # (including the goal check) and try again in 60 seconds
            if minutes_without_possession >= 10:
                raise error.NoDataError(
                    "No possession data has been received for 10 minutes. Stopping."
                )
            print(e)
            time.sleep(60)
            minutes_without_possession += 1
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
                old_fixture_response, new_fixture_response, team_name, fixture_id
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
            match_status = parse.check_status(new_fixture_response, fixture_id)
        except error.MatchTerminationError as e:
            print(e)
            break

        # Only sleeping if the match is still being played
        if match_status == "PLAY":
            time.sleep(60)
