# Hallucination Hunter

Production-grade hallucination detection app with a FastAPI backend and React frontend, using fully local/open-source models from Hugging Face (no API keys).

## Backend setup

```bash
cd backend
pip install -r requirements.txt
python -c "import nltk; nltk.download('punkt')"
uvicorn main:app --port 8001
```

Optional backend env for production CORS:

```bash
# Comma-separated list
CORS_ORIGINS=http://localhost:5173,https://your-frontend.vercel.app
```

## Frontend setup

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

## Vercel deploy (frontend)

- Import repo in Vercel
- Set **Root Directory** to `frontend`
- Build command: `npm run build`
- Output directory: `dist`
- Add env var `VITE_API_URL` pointing to your deployed backend URL
