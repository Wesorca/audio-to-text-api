"""Endpoint para recibir y transcribir archivos de audio."""

import os
import tempfile
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool

from app.core.config import ALLOWED_EXTENSIONS, MAX_UPLOAD_BYTES
from app.schemas.transcription import TranscriptionResponse
from app.services.whisper_service import whisper_service

router = APIRouter(tags=["Transcription"])
CHUNK_SIZE = 1024 * 1024


@router.post(
    "/transcribe",
    response_model=TranscriptionResponse,
    summary="Transcribir un archivo de audio",
    description=(
        "Recibe un archivo de audio y devuelve la transcripción, el idioma "
        "detectado y los segmentos con marcas de tiempo. Si no se indica "
        "language, Whisper intenta detectar el idioma automáticamente."
    ),
)
async def transcribe_audio(
    file: UploadFile = File(..., description="Archivo de audio que se desea transcribir"),
    language: str | None = Form(default=None, description="Código ISO del idioma, por ejemplo es o en"),
):
    filename = Path(file.filename or "audio").name
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Formato no permitido. Formatos admitidos: {', '.join(sorted(ALLOWED_EXTENSIONS))}.",
        )

    if language is not None:
        language = language.strip().lower()
        if not language:
            language = None
        elif not (2 <= len(language) <= 3 and language.isalpha()):
            raise HTTPException(
                status_code=422,
                detail="El idioma debe ser un código de 2 o 3 letras, por ejemplo 'es' o 'en'.",
            )

    temporary_path: str | None = None
    total_bytes = 0

    try:
        # El archivo se escribe por bloques para no cargarlo completo en RAM.
        with tempfile.NamedTemporaryFile(suffix=extension, delete=False) as temp_file:
            temporary_path = temp_file.name
            while True:
                chunk = await file.read(CHUNK_SIZE)
                if not chunk:
                    break
                total_bytes += len(chunk)
                if total_bytes > MAX_UPLOAD_BYTES:
                    raise HTTPException(
                        status_code=413,
                        detail=f"El archivo supera el límite de {MAX_UPLOAD_BYTES // (1024 * 1024)} MB.",
                    )
                temp_file.write(chunk)

        if total_bytes == 0:
            raise HTTPException(status_code=400, detail="El archivo está vacío.")

        result = await run_in_threadpool(
            whisper_service.transcribe, temporary_path, language=language
        )
        return {"status": "success", **result}

    except HTTPException:
        raise
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        # El detalle completo queda en la consola; no se expone información
        # interna innecesaria al consumidor de la API.
        print(f"Error durante la transcripción: {type(exc).__name__}: {exc}")
        raise HTTPException(
            status_code=500,
            detail="Ocurrió un error al procesar el audio. Revisa los registros del servidor.",
        ) from exc
    finally:
        await file.close()
        if temporary_path and os.path.exists(temporary_path):
            try:
                os.remove(temporary_path)
            except OSError as exc:
                print(f"No se pudo eliminar el archivo temporal {temporary_path}: {exc}")
