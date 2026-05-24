"""
Agentic AI Document Review System — Weeks 1–3 Demo Server
===========================================================
A FastAPI backend demonstrating work completed through Week 3:

  Week 1 → Prompt Engineering & System Prompts
  Week 2 → Multi-Agent Graph (LangGraph Workflow)
  Week 3 → Structured Output, JSON Mode & Programmatic Guardrails

Scope:
  ✅ Text input → Writer → Critic → Decision loop
  ✅ Structured JSON critique with Pydantic validation
  ✅ Programmatic guardrails (6 code-based checks)
  ✅ Revision loop with max_revisions guard
  ❌ No Human-in-the-Loop (Week 4)
  ❌ No file upload / .docx parsing (Week 4)

Run:
  1. pip install -r requirements.txt
  2. Copy .env.example → .env and add your GROQ_API_KEY
  3. python main.py
  4. Open http://localhost:8000/ui/
"""

import os
from datetime import datetime
from typing import Dict, Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from dotenv import load_dotenv

from models import DocumentInput, DocumentState
from workflow import DocumentWorkflow

# Load environment variables
load_dotenv()

# ── Initialize FastAPI ──
app = FastAPI(
    title="Agentic Document Review — Weeks 1–3 Demo",
    description=(
        "Multi-agent Writer→Critic loop with structured JSON output, "
        "Pydantic validation, and programmatic guardrails. "
        "Scoped to Weeks 1–3 (no HITL, no file upload)."
    ),
    version="0.3.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static UI
app.mount("/ui", StaticFiles(directory="static", html=True), name="ui")

# Workflow manager
workflow_manager = DocumentWorkflow()


# ── Routes ──

@app.get("/", include_in_schema=False)
async def root():
    """Redirect root to the UI."""
    return RedirectResponse(url="/ui/")


@app.post("/documents", response_model=Dict[str, Any])
async def create_document(input_data: DocumentInput):
    """
    Start a new document workflow.

    Runs the Writer → Critic → Decision loop until the document either
    passes (score ≥ 90) or hits the max revision limit.
    """
    try:
        document_id = workflow_manager.start_document(input_data)
        status = workflow_manager.get_status(document_id)

        return {
            "document_id": document_id,
            "status": status.get("status"),
            "revision_count": status.get("revision_count"),
            "max_revisions": status.get("max_revisions"),
            "message": "Document workflow completed",
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to run document workflow: {str(e)}",
        )


@app.get("/documents/{document_id}", response_model=Dict[str, Any])
async def get_document_status(document_id: str):
    """Get the full status of a document: draft, critique, revision count."""
    try:
        status = workflow_manager.get_status(document_id)
        return {
            "document_id": document_id,
            "status": status.get("status"),
            "document_type": status.get("document_type"),
            "revision_count": status.get("revision_count"),
            "max_revisions": status.get("max_revisions"),
            "raw_input": status.get("raw_input"),
            "current_draft": status.get("current_draft"),
            "critique": status.get("critique"),
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve status: {str(e)}",
        )


@app.get("/documents/{document_id}/draft", response_model=Dict[str, str])
async def get_document_draft(document_id: str):
    """Get the current draft markdown content."""
    try:
        status = workflow_manager.get_status(document_id)
        draft = status.get("current_draft")
        if not draft:
            raise HTTPException(status_code=404, detail="No draft available")
        return {
            "document_id": document_id,
            "content": draft,
            "status": status.get("status"),
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/active-documents")
async def list_active_documents():
    """List all document sessions processed so far."""
    sessions = []
    for doc_id, state in workflow_manager.active_sessions.items():
        sessions.append({
            "document_id": doc_id,
            "status": state.get("status"),
            "document_type": state.get("document_type"),
            "revision_count": state.get("revision_count"),
            "created_at": state.get("created_at"),
        })
    return {"documents": sessions, "count": len(sessions)}


@app.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document session."""
    if document_id in workflow_manager.active_sessions:
        del workflow_manager.active_sessions[document_id]
        return {"message": f"Document {document_id} deleted"}
    raise HTTPException(status_code=404, detail="Document not found")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Agentic Document Review — Weeks 1–3",
        "scope": "Prompt Engineering + Multi-Agent Graph + Structured Output",
        "timestamp": datetime.utcnow().isoformat(),
    }


# ── Entry Point ──
if __name__ == "__main__":
    import uvicorn

    print("\n  🚀  Agentic Document Review — Weeks 1–3 Demo")
    print("  ─────────────────────────────────────────────")
    print("  UI:   http://localhost:8000/ui/")
    print("  Docs: http://localhost:8000/docs")
    print()
    uvicorn.run(app, host="0.0.0.0", port=8000)
