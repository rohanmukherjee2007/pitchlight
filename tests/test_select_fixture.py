import json

import select_fixture


def test_select_fixture_present(tmp_path, monkeypatch):
    # Running inside an empty temporary folder, so the real data/fixture.json
    # is never overwritten
    (tmp_path / "data").mkdir()
    monkeypatch.chdir(tmp_path)

    response = [
        {
            "fixture": {"id": 1570497},
            "teams": {
                "home": {"name": "Deportivo La Coruna"},
                "away": {"name": "Real Madrid"},
            },
        },
        {
            "fixture": {"id": 1670495},
            "teams": {
                "home": {"name": "Barcelona"},
                "away": {"name": "Racing Santander"},
            },
        },
        {
            "fixture": {"id": 1470498},
            "teams": {
                "home": {"name": "Beşiktaş"},
                "away": {"name": "Manchester United"},
            },
        },
    ]

    value_received = select_fixture.select_fixture(response, "Real Madrid")
    assert value_received == 1570497
    with open("data/fixture.json", "r", encoding="utf-8") as file:
        data = json.load(file)
        assert data["fixture_id"] == 1570497
        assert data["team_name"] == "Real Madrid"

    # Barcelona is in the second match, so this fails if only the first match is
    # checked. It also checks the previous team's file gets overwritten
    value_received = select_fixture.select_fixture(response, "Barcelona")
    assert value_received == 1670495
    with open("data/fixture.json", "r", encoding="utf-8") as file:
        data = json.load(file)
        assert data["fixture_id"] == 1670495
        assert data["team_name"] == "Barcelona"

    # ş can't be saved with Windows' default encoding, so this fails if the
    # encoding="utf-8" fix in select_fixture is ever removed
    value_received = select_fixture.select_fixture(response, "Beşiktaş")
    assert value_received == 1470498
    with open("data/fixture.json", "r", encoding="utf-8") as file:
        data = json.load(file)
        assert data["fixture_id"] == 1470498
        assert data["team_name"] == "Beşiktaş"


def test_select_fixture_absent(tmp_path, monkeypatch):
    """Saves None for both values when the team isn't in any live match"""

    (tmp_path / "data").mkdir()
    monkeypatch.chdir(tmp_path)

    response = [
        {
            "fixture": {"id": 1570497},
            "teams": {
                "home": {"name": "Deportivo La Coruna"},
                "away": {"name": "Real Madrid"},
            },
        },
    ]

    value_received = select_fixture.select_fixture(response, "Barcelona")
    assert value_received is None
    with open("data/fixture.json", "r", encoding="utf-8") as file:
        data = json.load(file)
        assert data["fixture_id"] is None
        assert data["team_name"] is None
