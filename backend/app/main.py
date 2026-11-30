"""VOIZ FastAPI service. Runs without external API keys."""
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .rules import analyze_text

app = FastAPI(
    title="VOIZ Safety API",
    description="Offline-first voice-first digital safety prototype",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Prototype only; restrict to your deployed frontend in production.
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=3000)
    language: str = Field(default="en", max_length=12)

@app.get("/")
def root():
    return {"service": "VOIZ", "status": "running", "message": "Your voice-first digital safety guardian."}

@app.get("/health")
def health():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}

@app.post("/api/analyze")
def analyze(request: AnalyzeRequest):
    result = analyze_text(request.text, request.language)
    if not result.get("ok"):
        raise HTTPException(status_code=422, detail=result.get("error", "Invalid input"))
    return result

@app.get("/api/languages")
def languages():
    return {
        "languages": [
            {"code": "en-IN", "label": "English"},
            {"code": "ta-IN", "label": "தமிழ்"},
            {"code": "hi-IN", "label": "हिन्दी"},
        ],
        "note": "Speech availability depends on the browser and device language packs."
    }
