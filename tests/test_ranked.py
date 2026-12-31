import httpx
import pytest

from cocapi import ApiConfig, BattleLogEntry, CocApi, LeagueGroup, LeagueSeasonResult

BASE = "https://api.clashofclans.com/v1"


def _mock_get(monkeypatch, body):
    urls = []

    class Response:
        status_code = 200

        def json(self):
            return body

    def fake_get(url, *args, **kwargs):
        urls.append(url)
        return Response()

    monkeypatch.setattr(httpx, "get", fake_get)
    return urls


def _api():
    return CocApi("token", config=ApiConfig(use_pydantic_models=True))


@pytest.mark.parametrize(
    "method, path, item, model",
    [
        (
            "player_battlelog",
            "battlelog",
            {"battleType": "ranked", "lootedResources": [{"name": "Gold"}]},
            BattleLogEntry,
        ),
        (
            "player_league_history",
            "leaguehistory",
            {"leagueSeasonId": 1, "placement": 3},
            LeagueSeasonResult,
        ),
    ],
)
def test_player_lists(monkeypatch, method, path, item, model):
    urls = _mock_get(monkeypatch, {"items": [item]})
    result = getattr(_api(), method)("#ABC")
    assert urls[-1] == f"{BASE}/players/%23ABC/{path}"
    assert isinstance(result["items"][0], model)


@pytest.mark.parametrize("player, query", [("#P1", "?playerTag=%23P1"), (None, "")])
def test_league_group(monkeypatch, player, query):
    urls = _mock_get(monkeypatch, {"members": [{"playerTag": "#P1"}]})
    result = _api().league_group("#G1", 1700000000, player)
    assert urls[-1] == f"{BASE}/leaguegroup/%23G1/1700000000{query}"
    assert isinstance(result, LeagueGroup)
    assert result.members[0].playerTag == "#P1"
