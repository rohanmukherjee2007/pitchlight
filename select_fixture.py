import json

import fetch


def select_fixture(response: list[dict], team_name: str) -> int | None:
    """Saves the team's live fixture ID and name to data/fixture.json.

    If the team isn't playing, both are saved as None.

    In both cases the fixture ID is returned, or None if the team isn't playing.
    """

    for fixture in response:
        if team_name in (
            fixture["teams"]["home"]["name"],
            fixture["teams"]["away"]["name"],
        ):
            fixture_id = fixture["fixture"]["id"]
            data = {"fixture_id": fixture_id, "team_name": team_name}
            with open("data/fixture.json", "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
            return fixture_id

    with open("data/fixture.json", "w", encoding="utf-8") as file:
        json.dump(
            {"fixture_id": None, "team_name": None}, file, ensure_ascii=False, indent=4
        )
    print(f"{team_name} is not currently playing a match")
    return None


# Placeholder until the team name comes from the frontend. It must match the API's
# spelling exactly, since it is compared directly against the home and away names
TEMP_TEAM_NAME = "Real Madrid"

# Searching every live match for one involving the chosen team, and saving its ID and
# the team name to data/fixture.json for tracker.py to read.
# Note: if the team isn't playing, the previous fixture is cleared from the file
if __name__ == "__main__":
    response = fetch.fetch_fixtures()
    select_fixture(response, TEMP_TEAM_NAME)
