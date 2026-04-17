#!/usr/bin/env python3
"""
Glanser Guidelines Admin API
REST backend for the management dashboard UI.

Start: python admin_api.py   →  http://0.0.0.0:8001
"""

import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

import chromadb
from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Glanser Guidelines Admin API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).parent
CHROMA_DIR = BASE_DIR / "chroma_db"
DOCUMENTS_DIR = BASE_DIR / "documents"

# In-memory ingestion state (per server process)
_ingest: dict = {"running": False, "logs": [], "last_run": None}

# Lazy-loaded embedding model (shared for search)
_model = None


def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def _get_collection():
    if not CHROMA_DIR.exists():
        return None
    try:
        client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        return client.get_collection("guidelines")
    except Exception:
        return None


# ── Status ─────────────────────────────────────────────────────────────────────

@app.get("/status")
def status():
    col = _get_collection()
    indexed_docs: dict[str, bool] = {}
    total_chunks = 0

    if col:
        total_chunks = col.count()
        for meta in col.get(include=["metadatas"])["metadatas"]:
            indexed_docs[meta.get("doc_name", "")] = True

    files = list(DOCUMENTS_DIR.glob("*.md")) if DOCUMENTS_DIR.exists() else []

    return {
        "chroma_ready": col is not None,
        "total_chunks": total_chunks,
        "total_documents": len(indexed_docs),
        "total_files": len(files),
        "last_ingested": _ingest["last_run"],
        "ingest_running": _ingest["running"],
    }


# ── Documents ──────────────────────────────────────────────────────────────────

@app.get("/documents")
def list_documents():
    col = _get_collection()
    files = list(DOCUMENTS_DIR.glob("*.md")) if DOCUMENTS_DIR.exists() else []

    indexed: dict[str, dict] = {}
    if col:
        for meta in col.get(include=["metadatas"])["metadatas"]:
            name = meta.get("doc_name", "")
            if name not in indexed:
                indexed[name] = {"sections": 0, "scopes": {"library": 0, "client": 0, "both": 0}}
            indexed[name]["sections"] += 1
            s = meta.get("scope", "both")
            indexed[name]["scopes"][s] = indexed[name]["scopes"].get(s, 0) + 1

    result = []
    seen: set[str] = set()

    for f in files:
        name = f.stem
        seen.add(name)
        info = indexed.get(name, {"sections": 0, "scopes": {"library": 0, "client": 0, "both": 0}})
        result.append({
            "name": name,
            "filename": f.name,
            "sections_indexed": info["sections"],
            "scopes": info["scopes"],
            "is_indexed": name in indexed,
            "file_size_kb": round(f.stat().st_size / 1024, 1),
            "file_missing": False,
        })

    # Docs indexed but file no longer on disk
    for name, info in indexed.items():
        if name not in seen:
            result.append({
                "name": name,
                "filename": f"{name}.md",
                "sections_indexed": info["sections"],
                "scopes": info["scopes"],
                "is_indexed": True,
                "file_size_kb": 0,
                "file_missing": True,
            })

    return result


@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or not file.filename.endswith(".md"):
        raise HTTPException(400, "Only .md files are accepted")
    DOCUMENTS_DIR.mkdir(exist_ok=True)
    dest = DOCUMENTS_DIR / file.filename
    dest.write_bytes(await file.read())
    return {"message": f"Uploaded {file.filename}", "name": Path(file.filename).stem}


@app.delete("/documents/{doc_name}")
def delete_document(doc_name: str, remove_file: bool = True):
    removed_chunks = 0
    col = _get_collection()
    if col:
        try:
            existing = col.get(where={"doc_name": doc_name})
            if existing["ids"]:
                col.delete(ids=existing["ids"])
                removed_chunks = len(existing["ids"])
        except Exception:
            pass

    file_removed = False
    if remove_file:
        p = DOCUMENTS_DIR / f"{doc_name}.md"
        if p.exists():
            p.unlink()
            file_removed = True

    return {
        "message": f"Deleted '{doc_name}'",
        "chunks_removed": removed_chunks,
        "file_removed": file_removed,
    }


# ── Ingestion ──────────────────────────────────────────────────────────────────

def _run_ingest(file_path: Optional[str], reset: bool) -> None:
    _ingest["running"] = True
    _ingest["logs"] = []

    cmd = [sys.executable, str(BASE_DIR / "ingest.py")]
    if file_path:
        cmd += ["--file", file_path]
    if reset:
        cmd += ["--reset"]

    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        for line in proc.stdout:  # type: ignore[union-attr]
            line = line.rstrip()
            if line:
                _ingest["logs"].append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "msg": line,
                })
        proc.wait()
        _ingest["last_run"] = datetime.now().isoformat()
    except Exception as e:
        _ingest["logs"].append({"time": datetime.now().strftime("%H:%M:%S"), "msg": f"Error: {e}"})
    finally:
        _ingest["running"] = False


@app.post("/ingest")
def trigger_ingest(background_tasks: BackgroundTasks, reset: bool = False):
    if _ingest["running"]:
        raise HTTPException(409, "Ingestion already in progress")
    background_tasks.add_task(_run_ingest, None, reset)
    return {"message": "Ingestion started"}


@app.post("/ingest/{doc_name}")
def reingest_doc(doc_name: str, background_tasks: BackgroundTasks):
    if _ingest["running"]:
        raise HTTPException(409, "Ingestion already in progress")
    file_path = str(DOCUMENTS_DIR / f"{doc_name}.md")
    if not Path(file_path).exists():
        raise HTTPException(404, f"File {doc_name}.md not found in documents/")
    background_tasks.add_task(_run_ingest, file_path, False)
    return {"message": f"Re-ingesting '{doc_name}'"}


@app.get("/ingest/status")
def ingest_status():
    return {
        "running": _ingest["running"],
        "logs": _ingest["logs"],
        "last_run": _ingest["last_run"],
    }


# ── Search ─────────────────────────────────────────────────────────────────────

@app.get("/search")
def search(query: str, n_results: int = 5, scope: str = "all"):
    col = _get_collection()
    if not col or col.count() == 0:
        return []

    model = _get_model()
    embedding = model.encode(query).tolist()
    where = {"scope": scope} if scope and scope != "all" else None

    results = col.query(
        query_embeddings=[embedding],
        n_results=min(n_results, col.count()),
        where=where,
        include=["documents", "metadatas", "distances"],
    )

    return [
        {
            "section": results["metadatas"][0][i].get("section_title", ""),
            "document": results["metadatas"][0][i].get("doc_name", ""),
            "scope": results["metadatas"][0][i].get("scope", "both"),
            "priority_group": results["metadatas"][0][i].get("priority_group", ""),
            "relevance_score": round(1 - results["distances"][0][i], 3),
            "content": content,
        }
        for i, content in enumerate(results["documents"][0])
    ]


# ── Entry point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    DOCUMENTS_DIR.mkdir(exist_ok=True)
    uvicorn.run(app, host="0.0.0.0", port=8001, reload=False)
