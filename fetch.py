import requests

from init import API_KEY

headers = {"x-apisports-key": API_KEY}


def fetch_fixtures() -> list[dict]:
    """Returns all on-going fixtures"""

    return requests.get(
        "https://v3.football.api-sports.io/fixtures",
        headers=headers,
        params={"live": "all"},
    ).json()["response"]


def fetch_statistics(fixture_id: int) -> list[dict]:
    """Returns statistics for a specific fixture"""

    params = {"fixture": fixture_id}
    return requests.get(
        "https://v3.football.api-sports.io/fixtures/statistics",
        headers=headers,
        params=params,
    ).json()["response"]
