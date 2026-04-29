from __future__ import annotations

import asyncio
import os

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, conlist

from engine.attribution import AttributionEngine
from engine.cache import AnalysisCache
from engine.embedder import SentenceEmbedder
from engine.heatmap import HeatmapEngine
from engine.nli_classifier import NLIClassifier

router = APIRouter(tags=["analysis"])


class AnalyzeRequest(BaseModel):
    source_text: str = Field(..., min_length=10)
    response_text: str = Field(..., min_length=10)


class AnalyzeBatchRequest(BaseModel):
    items: conlist(AnalyzeRequest, min_length=1, max_length=64)


def _int_from_env(name: str, default: int) -> int:
    raw = os.getenv(name, str(default))
    try:
        return int(raw)
    except (TypeError, ValueError):
        return default


# Singleton instances, loaded once and reused across requests.
nli_classifier = NLIClassifier()
embedder = SentenceEmbedder()
heatmap_engine = HeatmapEngine()
attribution_engine = AttributionEngine()
_CACHE_MAX_SIZE = max(1, _int_from_env("ANALYSIS_CACHE_MAX_SIZE", 512))
_CACHE_TTL_SECONDS = max(1, _int_from_env("ANALYSIS_CACHE_TTL_SECONDS", 3600))
_BATCH_CONCURRENCY = max(1, _int_from_env("ANALYSIS_BATCH_CONCURRENCY", 4))
analysis_cache = AnalysisCache(
    max_size=_CACHE_MAX_SIZE,
    ttl_seconds=_CACHE_TTL_SECONDS,
    persist_path=os.getenv(
        "ANALYSIS_CACHE_PATH",
        os.path.join("data", "analysis_cache.json"),
    ),
)


def _run_analysis(source_text: str, response_text: str) -> dict:
    cache_key = analysis_cache.key_for(source_text, response_text)
    cached = analysis_cache.get(cache_key)
    if cached is not None:
        return {**cached, "cache_hit": True}

    nli_result = nli_classifier.analyze(source_text, response_text)
    heatmap_result = heatmap_engine.generate_matrix(source_text, response_text, embedder)
    attribution_result = attribution_engine.generate_spans(
        source_text, response_text, nli_result["sentence_results"]
    )

    result = {
        **nli_result,
        **heatmap_result,
        **attribution_result,
        "cache_hit": False,
    }
    analysis_cache.set(cache_key, result)
    return result


@router.post("/analyze")
def analyze_text(payload: AnalyzeRequest) -> JSONResponse:
    """Analyze one source/response pair."""
    try:
        result = _run_analysis(payload.source_text, payload.response_text)
        return JSONResponse(content=result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {exc}") from exc


@router.post("/analyze-batch")
async def analyze_batch(payload: AnalyzeBatchRequest) -> JSONResponse:
    """Analyze many items concurrently with bounded parallelism."""
    try:
        semaphore = asyncio.Semaphore(_BATCH_CONCURRENCY)

        async def _analyze_item(item: AnalyzeRequest) -> dict:
            async with semaphore:
                return await asyncio.to_thread(
                    _run_analysis, item.source_text, item.response_text
                )

        tasks = [_analyze_item(item) for item in payload.items]
        results = await asyncio.gather(*tasks)
        return JSONResponse(
            content={
                "total_items": len(payload.items),
                "results": results,
                "concurrency": _BATCH_CONCURRENCY,
            }
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Batch analysis failed: {exc}") from exc


@router.get("/model-info")
def model_info() -> JSONResponse:
    return JSONResponse(
        content={
            "status": "ready",
            "models": {
                "nli_classifier": {
                    "name": nli_classifier.model_name,
                    "task": "Natural Language Inference",
                    "labels": ["contradiction", "entailment", "neutral"],
                },
                "embedder": {
                    "name": embedder.model_name,
                    "task": "Sentence Embedding",
                },
            },
            "cache": analysis_cache.stats(),
            "batch": {"max_concurrency": _BATCH_CONCURRENCY},
            "api_version": "1.1.0",
        }
    )
