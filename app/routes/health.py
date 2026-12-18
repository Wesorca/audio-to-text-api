
"""Endpoints de estado y disponibilidad."""

from fastapi import APIRouter
from app.services.whisper_service import whisper_service

router = APIRouter(tags=["Health"])


@router.get("/health", summary="Comprobar estado de la API")
def health_check():
    model_loaded = whisper_service.is_loaded

    return {
        "status": "healthy",
        "service": "Audio to Text API",
        "api_available": True,
        "model_loaded": model_loaded,
        "device": "cuda",
        "model_status": (
            "loaded" if model_loaded else "not_loaded"
        ),
    }
