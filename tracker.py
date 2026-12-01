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

# First iteration outside the loop to get the index of the team
# --- Calling the API for the data ---
response = fetch.fetch_statistics(FIXTURE)
while len(response) == 0:
    print("Statistic endpoint is currently empty. Waiting for 120 seconds")
    time.sleep(120)
    print("Calling the endpoint again")
    response = fetch.fetch_statistics(FIXTURE)

team_index = 0 if response[0]["team"]["name"] == TEAM else 1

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

    # Convering the raw possession into a useable possession integer
    team_possession = int(statistics[possession_index]["value"][:-1])
    # Rival possession will be always be 100 - team_possession
    rival_possession = 100 - team_possession
    print(f"Team Possession: {team_possession} \nRival Possession: {rival_possession}")

    time.sleep(60)
