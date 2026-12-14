import requests

from init import API_KEY

# API-Football authenticates every request through this header
headers = {"x-apisports-key": API_KEY}

# Every function below returns only the "response" list from the API's JSON.
# If the API rejects a request (e.g. rate limit or invalid key) this list comes back
# empty and the reason is in the "errors" field instead, which is discarded here.


def fetch_fixtures() -> list[dict]:
    """Returns all on-going fixtures"""

    # live=all returns every match currently being played, across all leagues
    return requests.get(
        "https://v3.football.api-sports.io/fixtures",
        headers=headers,
        params={"live": "all"},
    ).json()["response"]


def fetch_statistics(fixture_id: int) -> list[dict]:
    """Returns statistics for a specific fixture"""

    # Returns one entry per team, each holding that team's list of statistics.
    # Note: these entries contain no goals, those are only in the fixtures endpoint
    params = {"fixture": fixture_id}
    return requests.get(
        "https://v3.football.api-sports.io/fixtures/statistics",
        headers=headers,
        params=params,
    ).json()["response"]
