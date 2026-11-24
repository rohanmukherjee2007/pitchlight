import json

import requests

from init import API_KEY

headers = {"x-apisports-key": API_KEY}
params = {"live": "all"}

result = requests.get(
    "https://v3.football.api-sports.io/fixtures", headers=headers, params=params
)

with open("data/live_fixtures.json", "w") as file:
    json.dump(result.json(), file, ensure_ascii=False, indent=2)
