import requests

import error
from init import API_KEY

headers = {"x-apisports-key": API_KEY}


def fetch_fixtures():
    """Returns all on-going fixtures"""
    return requests.get(
        "https://v3.football.api-sports.io/fixtures",
        headers=headers,
        params={"live": "all"},
    )


def fetch_statistics(fixture_id: int):
    """Returns statistics for a specific fixture"""
    params = {"fixture": fixture_id}
    return requests.get(
        "https://v3.football.api-sports.io/fixtures/statistics",
        headers=headers,
        params=params,
    )


def possession_index(statistics):
    """Returns the index for the possession statistic within the statistics array"""
    for index, stat in enumerate(statistics):
        if stat["type"] == "Ball Possession" and stat["value"] is not None:
            return index
    raise error.StatisticError("Possession has not yet been generated")
