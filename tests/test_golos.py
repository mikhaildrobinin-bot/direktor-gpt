from fastapi.testclient import TestClient
from app.agent_factory import _instructions, load_registry
from app.main import app


def test_golos_owner():
    for key, spec in load_registry()["agents"].items():
        assert ("# Озвучка на русском языке" in _instructions(key, spec["prompt"])) == (key == "marketolog")


def test_invalid_narration():
    client = TestClient(app)
    for field, value in [("text"," "), ("speed",1.51), ("pause",-1), ("voice","unknown"), ("format","../mp3")]:
        assert client.post("/agents/marketolog/golos", json={"text":"Тест", field:value}).status_code == 422
