import time

import error
import fetch
import select_fixture
import tracker

response = fetch.fetch_fixtures()

# Placeholder until the team name comes from the website. It must match the API's
# spelling exactly, since it is compared directly against the home and away names
TEMP_TEAM_NAME = "Liverpool"
fixture_id = select_fixture.select_fixture(response, TEMP_TEAM_NAME)

# The team's match only shows up once it is live, so keep checking every 2 minutes
# and give up after 10 to avoid wasting API calls
minutes_passed = 0
while fixture_id is None:
    if minutes_passed >= 10:
        print("No fixture was generated after 10 minutes. Stopping.")
        break
    print(f"{TEMP_TEAM_NAME}'s fixture is not yet generated. Waiting for 2 minutes.")
    time.sleep(120)
    response = fetch.fetch_fixtures()
    fixture_id = select_fixture.select_fixture(response, TEMP_TEAM_NAME)
    minutes_passed += 2

# The loop above also ends when no match was found, so only track if there is one.
# The latest response is passed on as the first score to compare goals against
if fixture_id is not None:
    try:
        tracker.track(fixture_id, TEMP_TEAM_NAME, response)
    except error.NoDataError as e:
        print(e)
