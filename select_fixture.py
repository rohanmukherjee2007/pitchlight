import json

import fetch

# Placeholder until the team name comes from the frontend. It must match the API's
# spelling exactly, since it is compared directly against the home and away names
TEMP_TEAM = "Inter"

# Searching every live match for one involving the chosen team, and saving its ID and
# the team name to data/fixture.json for tracker.py to read.
# Note: if the team isn't playing, nothing is written and the previous file is kept
response = fetch.fetch_fixtures()
for fixture in response:
    if TEMP_TEAM in (
        fixture["teams"]["home"]["name"],
        fixture["teams"]["away"]["name"],
    ):
        data = {"fixture_id": fixture["fixture"]["id"], "team_name": TEMP_TEAM}
        with open("data/fixture.json", "w") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
