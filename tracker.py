import json
import time

import fetch

# Fetching the name of the required team and the ID for the match (fixture)
with open("data/fixture.json", "r") as file:
    data = json.load(file)
    FIXTURE = data["fixture_id"]
    TEAM = data["team_name"]

# First iteration outside the loop to get the index of the team
# --- Calling the API for the data ---
response = fetch.fetch_statistics(FIXTURE).json()["response"]
team_index = 0 if response[0]["team"]["name"] == TEAM else 1

# Every iteration henceforth in the loop
for i in range(5):
    # --- Calling the API for the data ---
    response = fetch.fetch_statistics(FIXTURE).json()["response"]
    # Fetching the index for the possession in the statistics list
    statistics = response[team_index]["statistics"]
    possession_index = fetch.possession_index(statistics)
    # Convering the raw possession into a useable possession integer
    team_possession = int(statistics[possession_index]["value"][:-1])
    # Rival possession will be always be 100 - team_possession
    rival_possession = 100 - team_possession
    print(f"Team Possession: {team_possession} \nRival Possession: {rival_possession}")
    time.sleep(60)
