import json

import fetch

TEMP_TEAM = "Melbourne City"

response = fetch.fetch_fixtures().json()["response"]
for fixture in response:
    if TEMP_TEAM in (
        fixture["teams"]["home"]["name"],
        fixture["teams"]["away"]["name"],
    ):
        data = {"fixture_id": fixture["fixture"]["id"], "team_name": TEMP_TEAM}
        with open("data/fixture.json", "w") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
