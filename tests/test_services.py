from app.schemas import TranscriptSegment
from app.services import build_response


def test_build_response_returns_deterministic_summary() -> None:
    response = build_response(
        "demo.wav",
        "ru",
        [
            TranscriptSegment(start_seconds=0, end_seconds=1.2, text="Добрый день."),
            TranscriptSegment(start_seconds=1.2, end_seconds=3.4, text="Подтверждаю интерес."),
        ],
    )

    assert response.source_filename == "demo.wav"
    assert response.metrics.duration_seconds == 3.4
    assert response.metrics.segments_count == 2
    assert response.summary.preview == "Добрый день. Подтверждаю интерес."

