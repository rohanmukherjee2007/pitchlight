import json

import fetch

# Fetching the name of the required team and the ID for the match (fixture)
with open("data/fixture.json", "r") as file:
    data = json.load(file)
    FIXTURE = data["fixture_id"]
    TEAM = data["team_name"]

# First iteration
response = fetch.fetch_statistics(FIXTURE).json()["response"]
team_index = 0 if response[0]["team"]["name"] == TEAM else 1

# Checking both possible positions of the possession statistic
try:
    team_possession = int(response[team_index]["statistics"][-1]["value"][:2])
except ValueError:
    team_possession = int(response[team_index]["statistics"][-2]["value"][:2])

# Rival possession will be always be 100 - team_possession
rival_possession = 100 - team_possession
print(f"Team Possession: {team_possession} \nRival Possession: {rival_possession}")
