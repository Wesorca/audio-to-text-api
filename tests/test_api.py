from io import BytesIO

from fastapi.testclient import TestClient

from app.main import app
from app.services.whisper_service import whisper_service

client = TestClient(app)


def test_root_returns_api_information():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_returns_status():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_rejects_unsupported_extension():
    response = client.post(
        "/transcribe",
        files={"file": ("document.txt", b"not audio", "text/plain")},
    )
    assert response.status_code == 400


def test_rejects_empty_audio():
    response = client.post(
        "/transcribe",
        files={"file": ("empty.mp3", BytesIO(b""), "audio/mpeg")},
    )
    assert response.status_code == 400


def test_transcription_response_with_mock(monkeypatch, tmp_path):
    def fake_transcribe(audio_path, language=None):
        assert language == "es"
        return {
            "language": "es",
            "language_probability": 0.99,
            "duration": 2.0,
            "transcription": "Prueba de transcripción.",
            "segments": [{"start": 0.0, "end": 2.0, "text": "Prueba de transcripción."}],
        }

    monkeypatch.setattr(whisper_service, "transcribe", fake_transcribe)
    response = client.post(
        "/transcribe",
        data={"language": "es"},
        files={"file": ("sample.mp3", BytesIO(b"fake audio bytes"), "audio/mpeg")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert body["language"] == "es"
    assert body["segments"][0]["text"] == "Prueba de transcripción."


def test_rejects_invalid_language_code():
    response = client.post(
        "/transcribe",
        data={"language": "spanish"},
        files={"file": ("sample.mp3", BytesIO(b"fake audio bytes"), "audio/mpeg")},
    )
    assert response.status_code == 422
