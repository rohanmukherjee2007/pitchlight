import json

import select_fixture


def test_select_fixture_present(tmp_path, monkeypatch):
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

    select_fixture.select_fixture(response, "Real Madrid")
    with open("data/fixture.json", "r", encoding="utf-8") as file:
        data = json.load(file)
        assert data["fixture_id"] == 1570497
        assert data["team_name"] == "Real Madrid"

    select_fixture.select_fixture(response, "Barcelona")
    with open("data/fixture.json", "r", encoding="utf-8") as file:
        data = json.load(file)
        assert data["fixture_id"] == 1670495
        assert data["team_name"] == "Barcelona"

    select_fixture.select_fixture(response, "Beşiktaş")
    with open("data/fixture.json", "r", encoding="utf-8") as file:
        data = json.load(file)
        assert data["fixture_id"] == 1470498
        assert data["team_name"] == "Beşiktaş"


def test_select_fixture_absent(tmp_path, monkeypatch):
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

    select_fixture.select_fixture(response, "Barcelona")
    with open("data/fixture.json", "r", encoding="utf-8") as file:
        data = json.load(file)
        assert data["fixture_id"] is None
        assert data["team_name"] is None
