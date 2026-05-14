"""
LexGuard Core — FastAPI RAG Engine Boilerplate
Production-ready API for DPDP Act 2023 compliance analysis.
"""

import asyncio
import json
import os
import time
from contextlib import asynccontextmanager
from datetime import datetime
from typing import AsyncGenerator, Dict, List, Optional, Tuple

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Core LexGuard Logic
from rag_engine import get_rag_engine
import google.genai as genai
from google.genai import types as genai_types

load_dotenv()

# ── Models ────────────────────────────────────────────────────────────

class AnalysisStatus(BaseModel):
    stage: str
    message: str
    progress: int = Field(ge=0, le=100)

class FlaggedClause(BaseModel):
    clause_id: str
    risk_level: str
    dpdp_section: str
    clause_excerpt: str
    issue: str
    suggested_fix: str

class ChecklistItem(BaseModel):
    focus_area: str
    status: str
    note: str

class AnalysisResult(BaseModel):
    compliance_score: int
    verdict: str
    summary: str
    flagged_clauses: List[FlaggedClause]
    checklist: List[ChecklistItem]

class AnalysisResponse(BaseModel):
    status: str
    result: Optional[AnalysisResult] = None
    processing_time_ms: Optional[int] = None

# ── AI Configuration ──────────────────────────────────────────────────

GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY')
GEMINI_MODEL = os.environ.get('GEMINI_MODEL', 'gemini-2.0-flash')

if not GOOGLE_API_KEY:
    print("WARNING: GOOGLE_API_KEY not set. API will run in mock mode.")
    genai_client = None
else:
    genai_client = genai.Client(api_key=GOOGLE_API_KEY)

# ── App ───────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 LexGuard Core starting...")
    # Pre-initialize RAG engine
    try:
        get_rag_engine()
        print("✅ RAG engine initialized.")
    except Exception as e:
        print(f"⚠️ RAG initialization failed: {e}")
    yield
    print("🛑 LexGuard Core shutting down...")

app = FastAPI(
    title="LexGuard Core API",
    description="Open-source DPDP Compliance RAG Engine",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Helpers ──────────────────────────────────────────────────────────

async def _extract_text(file: UploadFile) -> str:
    content = await file.read()
    if file.filename.lower().endswith(".pdf"):
        from pypdf import PdfReader
        import io
        reader = PdfReader(io.BytesIO(content))
        return "\n".join([p.extract_text() for p in reader.pages]).strip()
    return content.decode("utf-8").strip()

# ── API Endpoints ─────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}

@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze_document(file: UploadFile = File(...)):
    """
    Synchronous analysis of a privacy policy document.
    """
    if not genai_client:
        raise HTTPException(status_code=503, detail="AI Service not configured.")
    
    start = time.time()
    text = await _extract_text(file)
    
    if len(text) < 50:
        raise HTTPException(status_code=400, detail="Document too short.")

    # 1. RAG Enrichment
    rag = get_rag_engine()
    enriched_prompt, _ = rag.build_enriched_prompt(text)
    system_prompt = rag.build_system_prompt()

    # 2. AI Completion
    try:
        response = await genai_client.aio.models.generate_content(
            model=GEMINI_MODEL,
            contents=enriched_prompt,
            config=genai_types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0,
                response_mime_type="application/json",
            )
        )
        data = json.loads(response.text)
        result = AnalysisResult(**data)
        
        return AnalysisResponse(
            status="complete",
            result=result,
            processing_time_ms=int((time.time() - start) * 1000)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
