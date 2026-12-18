"""Punto de entrada de Audio to Text API."""

from fastapi import FastAPI

from app.core.config import APP_NAME, APP_VERSION
from app.routes import health, transcription

app = FastAPI(
    title=APP_NAME,
    description="API de reconocimiento de voz y transcripción de audio mediante Faster-Whisper.",
    version=APP_VERSION,
)

app.include_router(health.router)
app.include_router(transcription.router)


@app.get("/", tags=["General"], summary="Información de la API")
def root():
    return {
        "message": "Bienvenido a Audio to Text API",
        "status": "running",
        "version": APP_VERSION,
        "documentation": "/docs",
        "health": "/health",
    }
