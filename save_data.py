import json

import requests

from init import API_KEY

headers = {"x-apisports-key": API_KEY}
params = {"live": "all"}

result = requests.get(
    "https://v3.football.api-sports.io/fixtures", headers=headers, params=params
)
result.raise_for_status()

with open("scratch/live_fixtures.json", "w", encoding="utf-8") as f:
    json.dump(result.json(), f, indent=2, ensure_ascii=False)

print("Saved", len(result.json()["response"]), "matches")
