from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from starlette.requests import Request

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = Path(os.getenv("DOCUMENT_AI_JSON", BASE_DIR / "data" / "sample_document_ai.json"))

app = FastAPI(title="Document AI Viewer")
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))


def load_document_ai_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Document AI file not found: {path}")

    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def safe_text_anchor(document_text: str, text_anchor: dict[str, Any] | None) -> str:
    if not text_anchor:
        return ""

    segments = text_anchor.get("textSegments", [])
    text_parts: list[str] = []

    for segment in segments:
        start_index = int(segment.get("startIndex", 0))
        end_index = int(segment.get("endIndex", 0))
        text_parts.append(document_text[start_index:end_index])

    return "".join(text_parts).strip()


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    try:
        payload = load_document_ai_json(DATA_PATH)
    except (json.JSONDecodeError, FileNotFoundError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    document = payload.get("document", payload)
    document_text = document.get("text", "")
    entities = document.get("entities", [])
    pages = document.get("pages", [])

    normalized_entities: list[dict[str, Any]] = []
    for entity in entities:
        mention_text = entity.get("mentionText")
        if not mention_text:
            mention_text = safe_text_anchor(document_text, entity.get("textAnchor"))

        normalized_entities.append(
            {
                "type": entity.get("type", "unknown"),
                "mentionText": mention_text or "(empty)",
                "confidence": round(float(entity.get("confidence", 0)), 3),
            }
        )

    context = {
        "request": request,
        "file_path": str(DATA_PATH),
        "text_length": len(document_text),
        "page_count": len(pages),
        "entities": normalized_entities,
        "entity_count": len(normalized_entities),
    }

    return templates.TemplateResponse("index.html", context)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
