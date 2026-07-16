from __future__ import annotations

from pydantic import BaseModel, Field


class TranscriptSegment(BaseModel):
    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(ge=0)
    text: str = Field(min_length=1)


class CallMetrics(BaseModel):
    duration_seconds: float = Field(ge=0)
    segments_count: int = Field(ge=0)
    characters_count: int = Field(ge=0)


class CallSummary(BaseModel):
    headline: str
    review_note: str
    preview: str


class AnalysisResponse(BaseModel):
    source_filename: str
    language: str
    metrics: CallMetrics
    summary: CallSummary
    transcript: list[TranscriptSegment]

