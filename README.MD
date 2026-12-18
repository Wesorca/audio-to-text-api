# Audio to Text API

API REST para convertir archivos de audio en texto utilizando **FastAPI** y **Faster-Whisper**. Detecta automáticamente el idioma o permite especificarlo en la solicitud. Devuelve la transcripción completa y segmentos con marcas de tiempo.

## Estado y alcance

La transcripción real con Faster-Whisper y GPU NVIDIA fue comprobada en el equipo de desarrollo, incluyendo audios en español e inglés.

Las pruebas automatizadas verifican los endpoints y la validación mediante un servicio de transcripción simulado. No requieren cargar el modelo Whisper ni utilizar la GPU.

## Requisitos

- Windows 11.
- Python 3.12.x.
- GPU NVIDIA compatible y controlador actualizado para CUDA (para ejecución en GPU).
- CUDA 12 y cuDNN 9 compatibles con la versión de CTranslate2 instalada.
- DLL compatibles en `cuda-libs/` para utilizar la configuración CUDA local.

## Estructura del proyecto

```text
audio-to-text-api/
├── app/
│   ├── core/
│   │   └── config.py
│   ├── routes/
│   │   ├── health.py
│   │   └── transcription.py
│   ├── schemas/
│   │   └── transcription.py
│   ├── services/
│   │   └── whisper_service.py
│   └── main.py
├── tests/
│   └── test_api.py
├── uploads/
│   └── .gitkeep
├── cuda-libs/                 # DLL locales; no se suben a GitHub
├── .env.example
├── .gitignore
├── manual_transcription.py
├── requirements.txt
├── requirements-dev.txt
└── README.MD
```

## Instalación

Desde PowerShell, en la carpeta raíz del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Para instalar las dependencias de desarrollo y pruebas:

```powershell
python -m pip install -r requirements-dev.txt
```

## Configuración CUDA

Para ejecutar en GPU, se necesita un controlador NVIDIA compatible, CUDA 12 y cuDNN 9. Las DLL locales compatibles deben estar disponibles en `cuda-libs/`.

No se incluyen las DLL en el repositorio. Deben obtenerse de fuentes oficiales de NVIDIA y conservar versiones compatibles.

Para ejecutar en CPU, antes de iniciar el servidor establece:

```powershell
$env:WHISPER_DEVICE="cpu"
$env:WHISPER_COMPUTE_TYPE="int8"
```

## Ejecución

Inicia el servidor con:

```powershell
python -m uvicorn app.main:app --reload
```

Direcciones locales:

- API: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json
- Estado: http://127.0.0.1:8000/health

Para detener el servidor, utiliza `CTRL+C`.

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Información general de la API |
| GET | `/health` | Estado de la API y del modelo |
| POST | `/transcribe` | Recibe y transcribe un archivo de audio |

### Transcripción de audio

El endpoint `POST /transcribe` recibe datos mediante `multipart/form-data`.

- `file`: archivo de audio obligatorio.
- `language`: código de idioma opcional, por ejemplo `es` o `en`. Si se omite, Whisper intenta detectar el idioma automáticamente.

Formatos admitidos: MP3, WAV, M4A, OGG, FLAC, MP4, MPEG, MPGA y WEBM.

Límite de carga predeterminado: 100 MB.

Ejemplo desde PowerShell:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/transcribe" `
  -F "file=@uploads/prueba.mp3" `
  -F "language=es"
```

Ejemplo de respuesta:

```json
{
  "status": "success",
  "language": "es",
  "language_probability": 0.99,
  "duration": 22.66,
  "transcription": "Texto reconocido del audio.",
  "segments": [
    {
      "start": 0.0,
      "end": 3.5,
      "text": "Texto reconocido del audio."
    }
  ]
}
```

## Variables de configuración

La aplicación utiliza variables de entorno para modificar su configuración:

| Variable | Valor predeterminado | Descripción |
|---|---|---|
| `WHISPER_MODEL` | `small` | Modelo de Whisper |
| `WHISPER_DEVICE` | `cuda` | Dispositivo de ejecución |
| `WHISPER_COMPUTE_TYPE` | `float16` | Precisión de cálculo |
| `WHISPER_BEAM_SIZE` | `5` | Tamaño de búsqueda |
| `MAX_UPLOAD_MB` | `100` | Tamaño máximo de archivo |
| `APP_NAME` | `Audio to Text API` | Nombre de la API |
| `APP_VERSION` | `1.1.0` | Versión de la API |

Las variables deben establecerse en el entorno antes de iniciar Uvicorn. `.env.example` sirve como referencia; la aplicación no carga automáticamente archivos `.env`.

## Pruebas automatizadas

Ejecuta:

```powershell
python -m pytest -q
```

Las pruebas utilizan un servicio de transcripción simulado para comprobar el funcionamiento de los endpoints sin cargar el modelo Whisper ni requerir CUDA.

La transcripción real con GPU se verificó por separado mediante Swagger y archivos de audio válidos.

## Seguridad y limitaciones

- Se validan las extensiones permitidas y se rechazan archivos vacíos.
- Los archivos se reciben por bloques y se aplica un límite de tamaño.
- Los archivos temporales se eliminan al terminar el procesamiento.
- El acceso al modelo se serializa para evitar conflictos entre transcripciones simultáneas.
- No incluye autenticación.
- La extensión del archivo no garantiza que su contenido sea audio válido.
- Para exponer el servicio a Internet se recomienda implementar autenticación, HTTPS, límites de solicitudes y controles de acceso.
- En despliegues públicos también debe configurarse un límite de carga en el servidor frontal o proxy.

## Notas de desarrollo

No subir al repositorio:

- Entorno virtual `.venv/`.
- Bibliotecas CUDA locales `cuda-libs/`.
- Modelos descargados.
- Archivos de audio privados.
- Archivos `.env` con configuración local.
- Cachés y archivos temporales.

Las dependencias y la configuración de cada equipo deben prepararse de acuerdo con sus recursos y compatibilidad de CUDA.