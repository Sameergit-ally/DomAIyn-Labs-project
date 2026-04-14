# Hallucination Hunter

Production-grade hallucination detection app with a FastAPI backend and React frontend, using fully local/open-source models from Hugging Face (no API keys).

## Backend setup

```bash
cd backend
pip install -r requirements.txt
python -c "import nltk; nltk.download('punkt')"
uvicorn main:app --port 8001
```

## Frontend setup

```bash
cd frontend
npm install
npm run dev
```
