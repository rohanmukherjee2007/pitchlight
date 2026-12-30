import json


def select_fixture(response: list[dict], team_name: str) -> int | None:
    """Saves the team's live fixture ID and name to data/fixture.json.

    Returns the fixture ID. If the team isn't playing, both values are saved as None
    and None is returned.
    """

    # The team could be playing at home or away, so both names are checked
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

    # Clearing the file, so a previous match isn't mistaken for a current one
    with open("data/fixture.json", "w", encoding="utf-8") as file:
        json.dump(
            {"fixture_id": None, "team_name": None}, file, ensure_ascii=False, indent=4
        )
    print(f"{team_name} is not currently playing a match")
    return None
