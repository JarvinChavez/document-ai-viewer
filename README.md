# Document AI Viewer

Lightweight **FastAPI** app that reads Google **Document AI** JSON output and displays extracted entities in a clean table.

Useful for inspecting parser results without digging through raw JSON — part of my document-processing experiments.

---

## Stack

FastAPI · Jinja2 · Docker · Uvicorn

---

## Run locally

```bash
pip install -r requirements.txt
export DOCUMENT_AI_JSON=data/sample_document_ai.json
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

---

## Run with Docker

```bash
docker compose up --build
```

Open http://localhost:8000

---

## Use your own Document AI output

1. Place your JSON file in `data/`
2. Set `DOCUMENT_AI_JSON` to its path (see `compose.yaml`)
3. Restart the app

---

## API

| Route | Description |
|-------|-------------|
| `GET /` | Entity table UI |
| `GET /health` | Health check |

---

## Author

**Jarvin Chavez** · [GitHub](https://github.com/JarvinChavez)
