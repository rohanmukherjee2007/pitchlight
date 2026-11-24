import requests

from init import API_KEY

headers = {"x-apisports-key": API_KEY}
params = {"live": "all"}

result = requests.get(
    "https://v3.football.api-sports.io/fixtures", headers=headers, params=params
)

print(result.json())
print(result.status_code)
