
from faster_whisper import WhisperModel

print("Cargando modelo Whisper...")

model = WhisperModel(
    "small",
    device="cuda",
    compute_type="float16"
)

print("Modelo cargado correctamente.")

audio = "uploads/prueba.mp3"

segments, info = model.transcribe(
    audio,
    language="es",
    beam_size=5
)

segments = list(segments)

print("\nIdioma detectado:", info.language)
print("\nTRANSCRIPCION:")

for segment in segments:
    print(segment.text)

print("\nProceso terminado.")
