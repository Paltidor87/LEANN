import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient

from leann import server as leann_server


class _DummySearchResult:
    def __init__(self):
        self.id = "doc-1"
        self.score = 0.99
        self.text = "dummy result"
        self.metadata = {"source": "test"}


class _DummySearcher:
    def __init__(self, index_path: str):
        self.index_path = index_path

    def search(self, **kwargs):
        return [_DummySearchResult()]


def test_openapi_schema_loads():
    app = leann_server.create_app()
    client = TestClient(app)

    response = client.get("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    assert "/indexes/{index_name}/search" in schema["paths"]


def test_search_endpoint_accepts_json_body(monkeypatch):
    monkeypatch.setattr(leann_server, "_resolve_index_path", lambda _: "/tmp/fake.leann")
    monkeypatch.setattr(leann_server, "LeannSearcher", _DummySearcher)

    app = leann_server.create_app()
    client = TestClient(app)

    response = client.post(
        "/indexes/demo/search",
        json={
            "query": "travel insurance",
            "top_k": 2,
            "complexity": 32,
            "beam_width": 1,
            "prune_ratio": 0.0,
            "recompute_embeddings": True,
            "pruning_strategy": "global",
            "use_grep": False,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == "doc-1"
