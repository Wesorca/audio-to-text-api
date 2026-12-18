"""Servicio de transcripción con Faster-Whisper."""

import os
import threading
from pathlib import Path
from typing import Any

from app.core.config import (
    CUDA_LIBS_DIR,
    DEFAULT_BEAM_SIZE,
    MODEL_COMPUTE_TYPE,
    MODEL_DEVICE,
    MODEL_SIZE,
)


class WhisperService:
    """Carga el modelo una sola vez y serializa el acceso al modelo."""

    def __init__(self) -> None:
        self.model: Any | None = None
        self._load_lock = threading.Lock()
        self._transcribe_lock = threading.Lock()
        self._dll_directory_handle = None
        self._cuda_dll_handles = []

    def _prepare_cuda_libraries(self) -> None:
        """Registra las DLL locales de CUDA/cuDNN en Windows, si existen."""
        if os.name != "nt" or not CUDA_LIBS_DIR.is_dir():
            return

        # Mantener vivo el handle evita que Windows retire la ruta de búsqueda.
        if self._dll_directory_handle is None:
            self._dll_directory_handle = os.add_dll_directory(str(CUDA_LIBS_DIR))

        os.environ["PATH"] = str(CUDA_LIBS_DIR) + os.pathsep + os.environ.get("PATH", "")

        # Cargar las DLL principales antes de importar CTranslate2.
        import ctypes

        for dll_name in ("cublas64_12.dll", "cudnn64_9.dll"):
            dll_path = CUDA_LIBS_DIR / dll_name
            if not dll_path.is_file():
                raise RuntimeError(
                    f"No se encontró {dll_name} dentro de {CUDA_LIBS_DIR}. "
                    "Verifica la carpeta cuda-libs."
                )
            self._cuda_dll_handles.append(ctypes.WinDLL(str(dll_path)))

    def load_model(self) -> None:
        if self.model is not None:
            return

        with self._load_lock:
            if self.model is not None:
                return

            self._prepare_cuda_libraries()
            print(f"Cargando Faster-Whisper ({MODEL_SIZE}) en {MODEL_DEVICE}...")

            try:
                from faster_whisper import WhisperModel

                self.model = WhisperModel(
                    MODEL_SIZE,
                    device=MODEL_DEVICE,
                    compute_type=MODEL_COMPUTE_TYPE,
                )
            except Exception as exc:
                raise RuntimeError(
                    "No fue posible cargar Faster-Whisper. Comprueba CUDA, cuDNN, "
                    "los controladores NVIDIA y la configuración del modelo. "
                    f"Detalle técnico: {exc}"
                ) from exc

            print("Modelo Faster-Whisper cargado correctamente.")

    def transcribe(self, audio_path: str, language: str | None = None) -> dict:
        self.load_model()

        # CTranslate2/Whisper puede compartir recursos GPU; se procesa una
        # transcripción a la vez para evitar conflictos de concurrencia.
        with self._transcribe_lock:
            segments, info = self.model.transcribe(
                audio_path,
                language=language,
                beam_size=DEFAULT_BEAM_SIZE,
                vad_filter=True,
            )
            segments = list(segments)

        transcription = " ".join(segment.text.strip() for segment in segments).strip()
        timestamps = [
            {
                "start": float(segment.start),
                "end": float(segment.end),
                "text": segment.text.strip(),
            }
            for segment in segments
        ]

        return {
            "language": info.language,
            "language_probability": float(info.language_probability),
            "duration": float(info.duration),
            "transcription": transcription,
            "segments": timestamps,
        }

    @property
    def is_loaded(self) -> bool:
        return self.model is not None


whisper_service = WhisperService()
