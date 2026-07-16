from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Protocol

from .schemas import AnalysisResponse, CallMetrics, CallSummary, TranscriptSegment


class TranscriptionError(RuntimeError):
    """Raised when the audio cannot be transcribed."""


class Transcriber(Protocol):
    def transcribe(self, audio_path: Path) -> tuple[str, list[TranscriptSegment]]: ...


@dataclass
class FasterWhisperTranscriber:
    model_size: str
    device: str
    compute_type: str

    def transcribe(self, audio_path: Path) -> tuple[str, list[TranscriptSegment]]:
        try:
            from faster_whisper import WhisperModel
        except ImportError as exc:  # pragma: no cover - installation error
            raise TranscriptionError("faster-whisper is not installed") from exc

        try:
            model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type,
            )
            segments, info = model.transcribe(str(audio_path), vad_filter=True)
            result = [
                TranscriptSegment(
                    start_seconds=round(segment.start, 2),
                    end_seconds=round(segment.end, 2),
                    text=segment.text.strip(),
                )
                for segment in segments
                if segment.text.strip()
            ]
        except Exception as exc:  # model and ffmpeg errors are intentionally hidden from API clients
            raise TranscriptionError("Не удалось обработать аудиофайл") from exc

        if not result:
            raise TranscriptionError("В аудиофайле не найдена речь")
        return info.language or "unknown", result


@lru_cache(maxsize=1)
def get_transcriber() -> FasterWhisperTranscriber:
    return FasterWhisperTranscriber(
        model_size=os.getenv("WHISPER_MODEL", "small"),
        device=os.getenv("WHISPER_DEVICE", "cpu"),
        compute_type=os.getenv("WHISPER_COMPUTE_TYPE", "int8"),
    )


def build_response(filename: str, language: str, segments: list[TranscriptSegment]) -> AnalysisResponse:
    text = " ".join(segment.text for segment in segments)
    duration = max(segment.end_seconds for segment in segments)
    preview = text[:280].rstrip()
    if len(text) > len(preview):
        preview += "…"

    return AnalysisResponse(
        source_filename=filename,
        language=language,
        metrics=CallMetrics(
            duration_seconds=round(duration, 2),
            segments_count=len(segments),
            characters_count=len(text),
        ),
        summary=CallSummary(
            headline="Транскрипция готова к проверке",
            review_note="Сводка детерминированная: перед бизнес-решением проверьте полный текст.",
            preview=preview,
        ),
        transcript=segments,
    )

