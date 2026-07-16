from fastapi.testclient import TestClient

from app.main import app


def test_health() -> None:
    client = TestClient(app)
    assert client.get("/health").json() == {"status": "ok"}


def test_rejects_unsupported_file_type() -> None:
    client = TestClient(app)
    response = client.post("/v1/analyses", files={"audio": ("notes.txt", b"test", "text/plain")})
    assert response.status_code == 415


def test_rejects_empty_audio() -> None:
    client = TestClient(app)
    response = client.post("/v1/analyses", files={"audio": ("empty.wav", b"", "audio/wav")})
    assert response.status_code == 400

