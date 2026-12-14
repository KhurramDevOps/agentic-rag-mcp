"""FastMCP server exposing Agentic RAG tools, document resources, and prompt templates."""

from mcp.server.mcpserver import MCPServer
from src.tools import (
    DOCS_DIR,
    add_note as _add_note,
    list_notes as _list_notes,
    search_docs as _search_docs,
)

mcp = MCPServer(
    name="NovaCore Agentic RAG Server",
    instructions=(
        "Use search_docs to retrieve facts from NovaCore engineering, operations, "
        "and policy documents. Always cite sources as [source | section]. "
        "Use add_note and list_notes to persist investigation findings."
    ),
)


# ---------------------------------------------------------------------------
# MCP Tools (Model-Controlled)
# ---------------------------------------------------------------------------


@mcp.tool()
def search_docs(query: str, source: str | None = None, k: int = 3) -> str:
    """Search NovaCore documents with optional source filename filtering.

    Args:
        query: Natural-language or keyword search query.
        source: Optional filename filter (e.g., 'incident_reports.md', 'oncall_policy.md').
        k: Number of top chunks to return (default 3, max 10).
    """
    return _search_docs(query=query, source=source, k=k)


@mcp.tool()
def add_note(title: str, content: str) -> str:
    """Save a new note to the persistent SQLite notes database.

    Args:
        title: Concise title of the note.
        content: Body content of the note.
    """
    return _add_note(title=title, content=content)


@mcp.tool()
def list_notes() -> str:
    """List all saved notes from the persistent SQLite notes database."""
    return _list_notes()


# ---------------------------------------------------------------------------
# Bonus: MCP Resources (Application-Controlled)
# ---------------------------------------------------------------------------


@mcp.resource("docs://catalog")
def get_document_catalog() -> str:
    """List all available Markdown documents in the NovaCore knowledge base."""
    files = sorted(f.name for f in DOCS_DIR.glob("*.md"))
    if not files:
        return "No documents available."
    return "Available NovaCore Documents:\n" + "\n".join(f"- docs://{name}" for name in files)


@mcp.resource("docs://{doc_name}")
def read_document_resource(doc_name: str) -> str:
    """Read the full raw Markdown content of a specific knowledge base document."""
    safe_name = doc_name.strip()
    if not safe_name.endswith(".md"):
        safe_name += ".md"
    target = (DOCS_DIR / safe_name).resolve()

    # Prevent path traversal outside DOCS_DIR
    if target.parent != DOCS_DIR.resolve() or not target.exists():
        return f"Error: Document '{doc_name}' not found."
    return target.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Bonus: MCP Prompt Template (User-Controlled)
# ---------------------------------------------------------------------------


@mcp.prompt()
def investigate_incident(incident_id: str) -> str:
    """Generate a structured multi-hop investigation prompt for a NovaCore incident."""
    return (
        f"Investigate incident '{incident_id}' using the NovaCore knowledge base tools:\n"
        f"1. Call search_docs to find the root cause and affected service ID in 'incident_reports.md'.\n"
        f"2. Call search_docs on 'service_catalog.md' to identify the owning squad and primary Tech Lead.\n"
        f"3. Call search_docs on 'oncall_policy.md' to determine the SLA and post-mortem deadline.\n"
        f"4. Synthesize a cited summary ([source | section]) and save it using add_note."
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
