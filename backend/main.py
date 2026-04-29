import logging
import os

import nltk
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
# Keep startup logs focused on actionable errors.
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("transformers").setLevel(logging.ERROR)

from routers.analyze import router as analyze_router
from routers.analyze import embedder, nli_classifier

app = FastAPI(
    title="Hallucination Hunter API",
    description=(
        "Analyze model outputs against source text using local/open-source models. "
        "Includes sentence-level NLI verdicts, severity scoring, heatmap similarity, "
        "attribution spans, input caching, batch analysis, and model metadata."
    ),
    version="1.1.0",
)

cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analyze_router, prefix="/api")


@app.get("/")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.on_event("startup")
def preload_models() -> None:
    # Ensure sentence tokenizer resources exist across newer NLTK versions.
    nltk.download("punkt", quiet=True)
    nltk.download("punkt_tab", quiet=True)
    # Touch both singleton-backed models so they are loaded before first request.
    _ = nli_classifier.model
    _ = embedder.model


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=False)
