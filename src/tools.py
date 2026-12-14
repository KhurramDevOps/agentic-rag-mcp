"""Core tool implementations for ChromaDB retrieval and SQLite notes storage."""

from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import chromadb
from chromadb.utils import embedding_functions

# Anchor paths to project root so MCP hosts work regardless of current working directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CHROMA_PATH = str(PROJECT_ROOT / "chroma_db")
NOTES_DB_PATH = PROJECT_ROOT / "notes.db"
DOCS_DIR = PROJECT_ROOT / "data" / "docs"
COLLECTION_NAME = "novacore_docs"

_chroma_client = None
_collection = None


def _get_collection():
    """Lazy-initialize persistent ChromaDB collection."""
    global _chroma_client, _collection
    if _collection is None:
        _chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
        ef = embedding_functions.DefaultEmbeddingFunction()
        _collection = _chroma_client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=ef,
        )
    return _collection


def _init_notes_db() -> sqlite3.Connection:
    """Ensure notes table exists and return a SQLite connection."""
    conn = sqlite3.connect(str(NOTES_DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def search_docs(query: str, source: str | None = None, k: int = 3) -> str:
    """Search the NovaCore knowledge base for relevant document chunks.

    Args:
        query: Search query string describing the information needed.
        source: Optional filename filter (e.g., 'incident_reports.md', 'service_catalog.md').
        k: Number of top matching chunks to return (1 to 10).

    Returns:
        Formatted matching chunks with source, section, date, and distance score.
    """
    collection = _get_collection()
    k = max(1, min(int(k), 10))

    where_filter = None
    if source and source.strip():
        clean_source = source.strip()
        if not clean_source.endswith(".md"):
            clean_source += ".md"
        where_filter = {"source": clean_source}

    results = collection.query(
        query_texts=[query],
        n_results=k,
        where=where_filter,
        include=["documents", "metadatas", "distances"],
    )

    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    if not docs:
        filter_msg = f" (filtered by source='{where_filter['source']}')" if where_filter else ""
        return f"No matching documents found for query: '{query}'{filter_msg}."

    formatted_chunks = []
    for i, (doc, meta, dist) in enumerate(zip(docs, metas, distances), start=1):
        src = meta.get("source", "unknown")
        sec = meta.get("section", "unknown")
        date = meta.get("date", "unknown")
        similarity = round(max(0.0, 1.0 - float(dist)), 3)
        formatted_chunks.append(
            f"--- Result {i} [Citation: {src} | Section: {sec} | Date: {date} | Score: {similarity}] ---\n{doc}"
        )

    return "\n\n".join(formatted_chunks)


def add_note(title: str, content: str) -> str:
    """Save a structured note to the persistent SQLite notes database.

    Args:
        title: Short descriptive title for the note.
        content: Detailed body text of the note.

    Returns:
        Confirmation message with the newly created note ID and timestamp.
    """
    if not title.strip() or not content.strip():
        return "Error: Both 'title' and 'content' must be non-empty."

    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    conn = _init_notes_db()
    try:
        cursor = conn.execute(
            "INSERT INTO notes (title, content, created_at) VALUES (?, ?, ?)",
            (title.strip(), content.strip(), created_at),
        )
        conn.commit()
        note_id = cursor.lastrowid
        return f"Note saved successfully (ID: {note_id}, Created: {created_at}): '{title.strip()}'"
    finally:
        conn.close()


def list_notes() -> str:
    """Retrieve all saved notes from the persistent SQLite notes database.

    Returns:
        Formatted list of all saved notes or a message if none exist.
    """
    conn = _init_notes_db()
    try:
        rows = conn.execute(
            "SELECT id, title, content, created_at FROM notes ORDER BY id DESC"
        ).fetchall()
        if not rows:
            return "No notes found in the database."

        output = [f"Found {len(rows)} saved note(s):"]
        for r in rows:
            output.append(
                f"- [ID: {r['id']}] {r['title']} ({r['created_at']})\n  {r['content']}"
            )
        return "\n".join(output)
    finally:
        conn.close()