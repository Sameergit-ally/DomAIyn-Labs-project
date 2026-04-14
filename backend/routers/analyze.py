from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from engine.embedder import SentenceEmbedder
from engine.heatmap import HeatmapEngine
from engine.nli_classifier import NLIClassifier

router = APIRouter()


class AnalyzeRequest(BaseModel):
    source_text: str = Field(..., min_length=10)
    response_text: str = Field(..., min_length=10)


# Singleton instances, loaded once and reused across requests.
nli_classifier = NLIClassifier()
embedder = SentenceEmbedder()
heatmap_engine = HeatmapEngine()


@router.post("/analyze")
def analyze_text(payload: AnalyzeRequest) -> JSONResponse:
    try:
        nli_result = nli_classifier.analyze(payload.source_text, payload.response_text)
        heatmap_result = heatmap_engine.generate_matrix(
            payload.source_text, payload.response_text, embedder
        )
        result = {**nli_result, **heatmap_result}
        return JSONResponse(content=result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {exc}") from exc
