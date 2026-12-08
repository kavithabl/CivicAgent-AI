from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import shutil, json
from backend.api.schemas import ChatRequest, ChatResponse, FeedbackRequest
from backend.graph.orchestrator import ask
from backend.config import settings
from backend.rag.store import load_documents

app = FastAPI(title="CivicAgent AI API", version="1.0.0", description="Four-agent public-service assistant")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "CivicAgent AI",
        "primary_llm": "Ollama / " + settings.ollama_model,
        "embeddings": "all-MiniLM-L6-v2",
        "similarity": "NumPy cosine similarity",
        "gemini_verifier_configured": bool(
            settings.gemini_api_key and settings.gemini_verify_enabled
        ),
    }



@app.get("/integrations")
def integrations():
    """Report which optional external data connections are configured (never expose secrets)."""
    return {
        "data_gov_in": {
            "configured": bool(settings.data_gov_in_api_key),
            "note": "A dataset resource ID is also required for each domain."
        },
        "direct_rest_apis": {
            "education": bool(settings.education_api_url),
            "transport": bool(settings.transport_api_url),
            "civic": bool(settings.civic_api_url),
            "general": bool(settings.general_api_url),
            "note": "These must be exact provider endpoints. API Setu has provider-specific URLs and credentials; there is no universal API Setu endpoint."
        },
        "tavily_web_search": bool(settings.tavily_api_key),
        "gemini_verifier": bool(settings.gemini_api_key and settings.gemini_verify_enabled),
        "fallback": "Official local RAG documents are used when optional APIs are not configured or unavailable."
    }


@app.get("/agents")
def agents():
    return {"agents": [
        {"id": "education", "name": "Education Agent"},
        {"id": "transport", "name": "Transport Agent"},
        {"id": "civic", "name": "Civic Agent"},
        {"id": "general", "name": "General AI Agent"},
    ]}

@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest):
    try:
        result = ask(payload.message, payload.history)
        return ChatResponse(agent=result["domain"].title() + (" AI Agent" if result["domain"] == "general" else " Agent"), answer=result["answer"])
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc))

@app.post("/documents/upload")
async def upload_document(domain: str, file: UploadFile = File(...)):
    if domain not in {"education", "transport", "civic", "general"}:
        raise HTTPException(status_code=400, detail="Invalid domain.")
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".txt", ".md", ".pdf"}:
        raise HTTPException(status_code=400, detail="Only TXT, MD and PDF files are supported.")
    folder = settings.data_dir / domain
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / Path(file.filename).name
    with destination.open("wb") as out:
        shutil.copyfileobj(file.file, out)
    count = load_documents()
    return {"uploaded": destination.name, "indexed_chunks": count}

@app.get("/documents")
def documents():
    path = settings.storage_dir / "documents.json"
    if not path.exists():
        load_documents()
    records = json.loads(path.read_text(encoding="utf-8"))
    return {"documents": sorted({r["source"] for r in records}), "chunks": len(records)}

@app.post("/feedback")
def feedback(payload: FeedbackRequest):
    settings.log_dir.mkdir(parents=True, exist_ok=True)
    with (settings.log_dir / "feedback.jsonl").open("a", encoding="utf-8") as f:
        f.write(payload.model_dump_json() + "\n")
    return {"saved": True}
