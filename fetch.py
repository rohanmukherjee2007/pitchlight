import requests

from init import API_KEY

headers = {"x-apisports-key": API_KEY}


def fetch_fixtures():
    return requests.get(
        "https://v3.football.api-sports.io/fixtures",
        headers=headers,
        params={"live": "all"},
    )


def fetch_statistics(fixture_id):
    params = {"fixture": fixture_id}
    return requests.get(
        "https://v3.football.api-sports.io/fixtures/statistics",
        headers=headers,
        params=params,
    )
