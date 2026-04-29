# Hallucination Hunter

Hallucination Hunter is a FastAPI + React project that evaluates whether an AI-generated response is faithful to a provided source text.

It runs on local/open-source models (no paid API key required) and provides:

- NLI-based verdicts (`FAITHFUL`, `HALLUCINATED`, `UNCERTAIN`)
- Hallucination severity score (`0-100`)
- Sentence-level confidence breakdown
- Similarity heatmap matrix
- Response span and token-level attribution
- Input caching (TTL + persistence)
- Batch analysis endpoint for higher throughput
- Model metadata endpoint for frontend/system visibility

## Project Structure

```text
hallucination-hunter/
  backend/
    engine/
      attribution.py
      cache.py
      embedder.py
      heatmap.py
      nli_classifier.py
    routers/
      analyze.py
    main.py
    requirements.txt
  frontend/
    ...
```

## How the Site Works

1. User submits `source_text` and `response_text`.
2. Backend runs NLI classification sentence-by-sentence.
3. Backend computes `severity_score` and aggregate stats.
4. Heatmap engine computes sentence similarity matrix.
5. Attribution engine identifies influential response spans/tokens.
6. Result is cached by normalized input hash.
7. Frontend renders verdict, score, heatmap, and highlighted spans.

## All Uses of This Site

You can use Hallucination Hunter for:

- **RAG validation**: check whether generated answers are grounded in retrieved context.
- **LLM QA testing**: compare model outputs against source documents in eval pipelines.
- **Content moderation review**: detect fabricated facts before publishing AI-written content.
- **Education and research**: show where and why model responses diverge from references.
- **Customer support bots**: monitor answer faithfulness to policy docs/knowledge bases.
- **Batch auditing**: score many examples at once for regression testing and benchmarking.
- **Frontend explainability UX**: highlight risky tokens/spans for reviewer workflows.
- **Model observability**: inspect loaded model names, cache health, and service readiness.

## Backend Setup

```bash
cd backend
pip install -r requirements.txt
python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab')"
uvicorn main:app --host 0.0.0.0 --port 8001
```

API base URL (local): `http://localhost:8001`
Swagger docs: `http://localhost:8001/docs`

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend env:

```bash
# frontend/.env
VITE_API_URL=http://localhost:8001
```

## Environment Variables (Backend)

```bash
# CORS
CORS_ORIGINS=http://localhost:5173,https://your-frontend.vercel.app

# Cache controls
ANALYSIS_CACHE_MAX_SIZE=512
ANALYSIS_CACHE_TTL_SECONDS=3600
ANALYSIS_CACHE_PATH=data/analysis_cache.json

# Batch endpoint controls
ANALYSIS_BATCH_CONCURRENCY=4
```

## API Endpoints

### `POST /api/analyze`

Analyze one input pair.

Request:

```json
{
  "source_text": "The Eiffel Tower is in Paris.",
  "response_text": "The Eiffel Tower is located in France."
}
```

Response (shape):

```json
{
  "verdict": "FAITHFUL",
  "confidence": 0.87,
  "severity_score": 12,
  "sentence_results": [],
  "stats": {},
  "matrix": [],
  "source_sentences": [],
  "response_sentences": [],
  "attribution": {
    "response_spans": [],
    "token_spans": []
  },
  "cache_hit": false
}
```

### `POST /api/analyze-batch`

Analyze many items concurrently.

Request:

```json
{
  "items": [
    {
      "source_text": "Water boils at 100C at sea level.",
      "response_text": "At sea level, water boils at 100 degrees Celsius."
    },
    {
      "source_text": "The moon orbits Earth.",
      "response_text": "The moon is a star."
    }
  ]
}
```

Response:

```json
{
  "total_items": 2,
  "results": [],
  "concurrency": 4
}
```

### `GET /api/model-info`

Returns backend model/config metadata.

Example:

```json
{
  "status": "ready",
  "models": {
    "nli_classifier": {
      "name": "cross-encoder/nli-deberta-v3-small",
      "task": "Natural Language Inference",
      "labels": ["contradiction", "entailment", "neutral"]
    },
    "embedder": {
      "name": "all-MiniLM-L6-v2",
      "task": "Sentence Embedding"
    }
  },
  "cache": {
    "entries": 0,
    "max_size": 512,
    "ttl_seconds": 3600,
    "hits": 0,
    "misses": 0,
    "persistent": true
  },
  "batch": {
    "max_concurrency": 4
  },
  "api_version": "1.1.0"
}
```

### `GET /`

Health check:

```json
{"status": "ok"}
```

## Deployment Notes

### Frontend (Vercel)

- Import repo in Vercel.
- Set root directory to `frontend`.
- Build command: `npm run build`.
- Output directory: `dist`.
- Add `VITE_API_URL` pointing to deployed backend.

### Backend

- Deploy `backend` on any Python host (Render, Railway, VM, Docker, etc.).
- Expose port `8001` (or platform-assigned port with equivalent config).
- Set backend env vars listed above.

## Practical Tips

- Warm up startup once so models download before first heavy traffic.
- Use batch endpoint for eval jobs and single endpoint for interactive UI.
- Keep cache persistence enabled in production for better repeat performance.
- Tune `ANALYSIS_BATCH_CONCURRENCY` based on CPU/RAM and expected throughput.
