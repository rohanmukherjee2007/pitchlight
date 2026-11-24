import json

import requests

from init import API_KEY

fixture_id = 1565309

headers = {"x-apisports-key": API_KEY}
params = {"fixture": fixture_id}

result = requests.get(
    "https://v3.football.api-sports.io/fixtures/statistics",
    headers=headers,
    params=params,
)

with open("data/live_statistics.json", "w") as file:
    json.dump(result.json(), file, ensure_ascii=False, indent=2)
