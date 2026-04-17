#!/usr/bin/env python3
"""
Glanser Guidelines — Document Ingestion Script

Run this ONCE to embed documents into ChromaDB.
Re-run only when adding a new document.

Usage:
    python ingest.py                           # ingest all .md files in documents/
    python ingest.py --file documents/foo.md   # ingest a specific file
    python ingest.py --reset                   # wipe ChromaDB and re-ingest everything
    python ingest.py --list                    # list what is currently indexed
"""

import argparse
import logging
import re
import sys
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

logging.basicConfig(
    level=logging.INFO,
    format="[ingest] %(levelname)s — %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent
CHROMA_DIR = BASE_DIR / "chroma_db"
DOCUMENTS_DIR = BASE_DIR / "documents"

# Maps emoji scope indicators found in the doc to clean strings
SCOPE_EMOJI_MAP = {
    "📦": "library",
    "🖥": "client",
    "🌐": "both",
}

# Priority group detection based on section title keywords
PRIORITY_GROUPS = {
    "foundation": [
        "git", "branching", "local development", "library.*client workflow",
        "package manager", "pre-commit",
    ],
    "coding_standards": [
        "absolute imports", "links", "images", "buy.*button", "price.*display",
        "svg", "icons", "styling", "design system", "text.*translations", "typescript",
    ],
    "block_guidelines": [
        "block component", "field naming", "color field", "block registry", "graphql",
    ],
    "library_infrastructure": ["template map", "bundle map"],
    "client_project": ["client portal", "glanser-upgrade"],
    "reference": ["project overview", "accessibility", "performance", "checklist"],
}


# ── Helpers ────────────────────────────────────────────────────────────────────

def detect_scope(text: str) -> str:
    """Detect scope (library / client / both) from emoji in section text."""
    for emoji, scope in SCOPE_EMOJI_MAP.items():
        if emoji in text:
            return scope
    return "both"


def detect_priority_group(title: str) -> str:
    """Map a section title to its priority group."""
    title_lower = title.lower()
    for group, patterns in PRIORITY_GROUPS.items():
        for pattern in patterns:
            if re.search(pattern, title_lower):
                return group
    return "general"


def chunk_markdown(content: str, doc_name: str) -> list[dict]:
    """
    Split a markdown document into chunks at every ## (h2) heading.
    Each chunk stores: id, content, and metadata dict.
    """
    chunks = []

    # Find all h1/h2 heading positions
    heading_re = re.compile(r"^(#{1,2}\s+.+)$", re.MULTILINE)
    positions = [(m.start(), m.group()) for m in heading_re.finditer(content)]

    for i, (pos, header) in enumerate(positions):
        end_pos = positions[i + 1][0] if i + 1 < len(positions) else len(content)
        section_content = content[pos:end_pos].strip()

        # Skip near-empty sections
        if len(section_content) < 60:
            continue

        # Clean title: strip leading # chars and trailing emoji/whitespace
        raw_title = re.sub(r"^#+\s+", "", header).strip()
        clean_title = re.sub(r"[📦🖥🌐]", "", raw_title).strip()

        scope = detect_scope(section_content)
        priority_group = detect_priority_group(clean_title)

        # Stable unique id per section
        section_id = f"{doc_name}::{clean_title}"

        chunks.append({
            "id": section_id,
            "content": section_content,
            "metadata": {
                "doc_name": doc_name,
                "section_title": clean_title,
                "scope": scope,
                "priority_group": priority_group,
            },
        })

    logger.info(f"  {doc_name} -> {len(chunks)} sections extracted")
    return chunks


# ── Core ingestion ─────────────────────────────────────────────────────────────

def ingest_file(file_path: Path, collection, model) -> int:
    """Embed and store a single markdown file. Returns number of chunks added."""
    doc_name = file_path.stem

    logger.info(f"Processing: {file_path.name}")
    content = file_path.read_text(encoding="utf-8")
    chunks = chunk_markdown(content, doc_name)

    if not chunks:
        logger.warning(f"  No sections found — skipping {file_path.name}")
        return 0

    # Remove any previously indexed chunks for this doc so re-ingestion is clean
    try:
        existing = collection.get(where={"doc_name": doc_name})
        if existing["ids"]:
            collection.delete(ids=existing["ids"])
            logger.info(f"  Removed {len(existing['ids'])} old chunks for '{doc_name}'")
    except Exception:
        pass

    texts = [c["content"] for c in chunks]
    logger.info(f"  Embedding {len(chunks)} sections with all-MiniLM-L6-v2…")
    embeddings = model.encode(texts, show_progress_bar=True, batch_size=32)

    collection.add(
        ids=[c["id"] for c in chunks],
        documents=texts,
        embeddings=embeddings.tolist(),
        metadatas=[c["metadata"] for c in chunks],
    )

    logger.info(f"  [done] {len(chunks)} chunks stored for '{doc_name}'")
    return len(chunks)


# ── CLI ────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Ingest markdown docs into ChromaDB")
    parser.add_argument("--file", type=str, help="Path to a specific .md file to ingest")
    parser.add_argument("--reset", action="store_true", help="Wipe ChromaDB and re-ingest all docs")
    parser.add_argument("--list", action="store_true", help="List currently indexed documents")
    args = parser.parse_args()

    DOCUMENTS_DIR.mkdir(exist_ok=True)

    # Connect to persistent ChromaDB
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    # --list: just show what's indexed and exit
    if args.list:
        try:
            collection = client.get_collection("guidelines")
            results = collection.get(include=["metadatas"])
            docs: dict[str, int] = {}
            for m in results["metadatas"]:
                name = m.get("doc_name", "unknown")
                docs[name] = docs.get(name, 0) + 1
            if docs:
                print("\nCurrently indexed documents:")
                for name, count in sorted(docs.items()):
                    print(f"  • {name}  ({count} sections)")
                print(f"\nTotal chunks: {collection.count()}")
            else:
                print("No documents indexed yet.")
        except Exception:
            print("ChromaDB not initialised yet. Run ingest.py without --list first.")
        return

    # --reset: wipe the collection
    if args.reset:
        logger.info("Resetting ChromaDB collection…")
        try:
            client.delete_collection("guidelines")
            logger.info("Collection deleted.")
        except Exception:
            pass

    collection = client.get_or_create_collection(
        name="guidelines",
        metadata={"hnsw:space": "cosine"},
    )

    # Load embedding model (cached to ~/.cache/torch by sentence-transformers)
    logger.info("Loading embedding model (all-MiniLM-L6-v2) — only downloads once…")
    model = SentenceTransformer("all-MiniLM-L6-v2")
    logger.info("Model ready.")

    # Determine files to ingest
    if args.file:
        files = [Path(args.file)]
    else:
        files = sorted(DOCUMENTS_DIR.glob("*.md"))

    if not files:
        logger.error(f"No .md files found in {DOCUMENTS_DIR}")
        logger.info("Copy your markdown documents into the documents/ folder and re-run.")
        sys.exit(1)

    total_chunks = 0
    for f in files:
        if f.exists():
            total_chunks += ingest_file(f, collection, model)
        else:
            logger.error(f"File not found: {f}")

    print(f"\n[done] {total_chunks} chunks indexed across {len(files)} document(s).")
    print(f"  ChromaDB saved to: {CHROMA_DIR}")
    print(f"  Total in collection: {collection.count()}")


if __name__ == "__main__":
    main()
