#!/usr/bin/env python3
"""
Glanser Guidelines MCP Server

Serves semantic search over the team's coding guidelines corpus.
ChromaDB must be populated first by running ingest.py.

Start:
    python server.py

Team .mcp.json entry:
    {
      "mcpServers": {
        "coding-guidelines": {
          "type": "http",
          "url": "https://your-hosted-domain.com/mcp"
        }
      }
    }
"""

import logging
import sys
from pathlib import Path
from typing import Any

import chromadb
from mcp.server.fastmcp import FastMCP
from sentence_transformers import SentenceTransformer

logging.basicConfig(
    level=logging.INFO,
    format="[guidelines-mcp] %(levelname)s — %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent
CHROMA_DIR = BASE_DIR / "chroma_db"

mcp = FastMCP("glanser-guidelines", host="0.0.0.0", port=8000)

# Lazy-loaded singletons — initialised on first tool call
_collection = None
_model = None


def get_collection():
    global _collection
    if _collection is None:
        if not CHROMA_DIR.exists():
            raise RuntimeError(
                "ChromaDB not found. Run `python ingest.py` first to embed documents."
            )
        client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        _collection = client.get_collection("guidelines")
        logger.info(f"ChromaDB loaded — {_collection.count()} chunks available")
    return _collection


def get_model():
    global _model
    if _model is None:
        logger.info("Loading embedding model (all-MiniLM-L6-v2)…")
        _model = SentenceTransformer("all-MiniLM-L6-v2")
        logger.info("Model ready")
    return _model


def embed(text: str) -> list[float]:
    return get_model().encode(text).tolist()


# ── Tools ──────────────────────────────────────────────────────────────────────

@mcp.tool()
async def search_guidelines(query: str, n_results: int = 5) -> list[dict[str, Any]]:
    """Semantically search across ALL coding guidelines documents.

    Use this as the primary tool when you need to find rules, conventions,
    or guidance on any topic (e.g. "how to handle links", "typescript rules",
    "git branching strategy").

    Args:
        query: Natural language question or keyword(s)
        n_results: How many matching sections to return (default 5, max 20)

    Returns:
        Ranked list of matching sections with content and metadata
    """
    collection = get_collection()
    if collection.count() == 0:
        return [{"error": "No documents indexed. Run ingest.py first."}]

    n = min(max(1, n_results), 20)
    results = collection.query(
        query_embeddings=[embed(query)],
        n_results=min(n, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    output = []
    for i, content in enumerate(results["documents"][0]):
        meta = results["metadatas"][0][i]
        distance = results["distances"][0][i]
        output.append({
            "section": meta.get("section_title", ""),
            "document": meta.get("doc_name", ""),
            "scope": meta.get("scope", "both"),
            "priority_group": meta.get("priority_group", ""),
            "relevance_score": round(1 - distance, 3),
            "content": content,
        })

    return output


@mcp.tool()
async def get_section(section_name: str, doc_name: str = "") -> str:
    """Fetch the full content of a specific guideline section by name.

    Use this after search_guidelines to read the complete rule for a section.

    Args:
        section_name: Section title or partial title (e.g. "TypeScript Conventions")
        doc_name: Optional — narrow to a specific document (e.g. "CODING_GUIDELINES")

    Returns:
        Full section markdown content
    """
    collection = get_collection()
    if collection.count() == 0:
        return "No documents indexed. Run ingest.py first."

    where = {"doc_name": doc_name} if doc_name else None

    results = collection.query(
        query_embeddings=[embed(section_name)],
        n_results=1,
        where=where,
        include=["documents", "metadatas"],
    )

    if not results["documents"][0]:
        return f"Section '{section_name}' not found."

    content = results["documents"][0][0]
    meta = results["metadatas"][0][0]

    return (
        f"**Document:** {meta.get('doc_name')}\n"
        f"**Section:** {meta.get('section_title')}\n"
        f"**Scope:** {meta.get('scope')} | **Group:** {meta.get('priority_group')}\n\n"
        f"---\n\n{content}"
    )


@mcp.tool()
async def list_sections(doc_name: str = "") -> list[dict[str, str]]:
    """List all available sections across the guidelines corpus.

    Use this to browse what topics are covered or to find the exact section
    name before calling get_section.

    Args:
        doc_name: Optional — filter by document name (e.g. "CODING_GUIDELINES")

    Returns:
        List of sections with title, document, scope, and priority group
    """
    collection = get_collection()
    if collection.count() == 0:
        return [{"error": "No documents indexed. Run ingest.py first."}]

    where = {"doc_name": doc_name} if doc_name else None
    results = collection.get(where=where, include=["metadatas"])

    seen: set[str] = set()
    sections = []
    for meta in results["metadatas"]:
        title = meta.get("section_title", "")
        key = f"{meta.get('doc_name')}::{title}"
        if title and key not in seen:
            seen.add(key)
            sections.append({
                "section": title,
                "document": meta.get("doc_name", ""),
                "scope": meta.get("scope", "both"),
                "priority_group": meta.get("priority_group", ""),
            })

    return sorted(sections, key=lambda x: (x["document"], x["priority_group"]))


@mcp.tool()
async def get_by_scope(scope: str) -> list[dict[str, str]]:
    """Get all guideline sections filtered by who they apply to.

    Use this when you want to know which rules apply to library developers
    vs client project developers vs everyone.

    Args:
        scope: One of — "library", "client", "both"

    Returns:
        All sections matching that scope with a content preview
    """
    collection = get_collection()
    if collection.count() == 0:
        return [{"error": "No documents indexed. Run ingest.py first."}]

    valid = {"library", "client", "both"}
    normalized = scope.lower().strip()
    if normalized not in valid:
        return [{"error": f"Invalid scope '{scope}'. Use: library, client, or both"}]

    results = collection.get(
        where={"scope": normalized},
        include=["documents", "metadatas"],
    )

    output = []
    for i, content in enumerate(results["documents"]):
        meta = results["metadatas"][i]
        preview = content[:250] + "…" if len(content) > 250 else content
        output.append({
            "section": meta.get("section_title", ""),
            "document": meta.get("doc_name", ""),
            "priority_group": meta.get("priority_group", ""),
            "preview": preview,
        })

    return sorted(output, key=lambda x: x["document"])


@mcp.tool()
async def list_documents() -> list[dict[str, Any]]:
    """List all documents currently indexed in the knowledge base.

    Use this to see which guideline documents are available.

    Returns:
        Each document with its name and number of indexed sections
    """
    collection = get_collection()
    if collection.count() == 0:
        return [{"message": "No documents indexed. Run ingest.py first."}]

    results = collection.get(include=["metadatas"])

    docs: dict[str, int] = {}
    for meta in results["metadatas"]:
        name = meta.get("doc_name", "unknown")
        docs[name] = docs.get(name, 0) + 1

    return [
        {"document": name, "sections_indexed": count}
        for name, count in sorted(docs.items())
    ]


# ── Startup ────────────────────────────────────────────────────────────────────

def main():
    logger.info("Starting Glanser Guidelines MCP Server…")

    if not CHROMA_DIR.exists():
        logger.warning(
            "ChromaDB not found at %s — server will start but tools will fail "
            "until you run: python ingest.py",
            CHROMA_DIR,
        )
    else:
        try:
            col = get_collection()
            logger.info(f"Ready — {col.count()} chunks indexed across the corpus")
        except Exception as e:
            logger.warning(f"Could not pre-load collection: {e}")

    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
