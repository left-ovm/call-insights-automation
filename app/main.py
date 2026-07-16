from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile, status

from .schemas import AnalysisResponse
from .services import TranscriptionError, build_response, get_transcriber

app = FastAPI(
    title="Call Insights Automation API",
    version="0.1.0",
    description="Демонстрационный API для транскрибации тестовых аудиозаписей и подготовки сводки.",
)

ALLOWED_SUFFIXES = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".mp4", ".webm"}


@app.get("/health", tags=["service"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/analyses", response_model=AnalysisResponse, tags=["analysis"])
async def create_analysis(audio: UploadFile = File(...)) -> AnalysisResponse:
    filename = audio.filename or "audio"
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Поддерживаются аудио и видеофайлы: mp3, wav, m4a, ogg, flac, mp4, webm.",
        )

    content = await audio.read()
    if not content:
        raise HTTPException(status_code=400, detail="Передан пустой файл.")

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as temp_file:
        temp_file.write(content)
        temp_path = Path(temp_file.name)

    try:
        language, segments = get_transcriber().transcribe(temp_path)
        return build_response(filename, language, segments)
    except TranscriptionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    finally:
        temp_path.unlink(missing_ok=True)

