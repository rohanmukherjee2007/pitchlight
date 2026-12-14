import json
import time

import error
import fetch
import parse

# Fetching the name of the required team and the ID for the match (fixture)
with open("data/fixture.json", "r") as file:
    data = json.load(file)
    FIXTURE = data["fixture_id"]
    TEAM = data["team_name"]

# First iteration outside the loop to get the team's index in the statistics list
# --- Calling the API for the data ---
response = fetch.fetch_statistics(FIXTURE)

# The statistics endpoint stays empty for the first few minutes of a match,
# so keep waiting until the API starts returning data
while len(response) == 0:
    print("Statistic endpoint is currently empty. Waiting for 120 seconds")
    time.sleep(120)
    print("Calling the endpoint again")
    response = fetch.fetch_statistics(FIXTURE)

# The statistics response has one entry per team, so the chosen team is at index 0 or 1.
# Worked out once here since the order stays the same for the whole match
team_index = 0 if response[0]["team"]["name"] == TEAM else 1

# Storing this data within a variable to use as the old_fixture_response for the
# goal_difference(old_fixture_response, new_fixture_response) function
old_fixture_response = fetch.fetch_fixtures()

# Every iteration henceforth in the loop
for i in range(5):
    # --- Calling the API for the data ---
    response = fetch.fetch_statistics(FIXTURE)

    # Fetching the index for the possession in the statistics list
    try:
        statistics = response[team_index]["statistics"]
        possession_index = parse.possession_index(statistics)
    except error.StatisticError as e:
        # If the statistic hasn't been generated yet then wait for 60 seconds and try again
        print(e)
        time.sleep(60)
        continue

    new_fixture_response = fetch.fetch_fixtures()

    # Converting the raw possession into a useable possession integer
    team_possession = int(statistics[possession_index]["value"][:-1])
    # Rival possession will be always be 100 - team_possession
    rival_possession = 100 - team_possession
    print(f"Team Possession: {team_possession} \nRival Possession: {rival_possession}")

    # Comparing goals against the previous response to detect new goals.
    # Checking > 0 (rather than just truthiness) so a disallowed goal's -1 is ignored
    friendly_difference, rival_difference = parse.goal_difference(
        old_fixture_response, new_fixture_response, TEAM, FIXTURE
    )
    if friendly_difference > 0:
        print("Friendly has scored a goal")
    if rival_difference > 0:
        print("Rival has scored a goal")

    # This response becomes the one to compare against in the next iteration
    old_fixture_response = new_fixture_response
    time.sleep(60)
