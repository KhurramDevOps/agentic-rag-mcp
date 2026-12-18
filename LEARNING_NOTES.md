# Learning Notes: Agentic RAG & Model Context Protocol (MCP)

## Task 1: Contextual Retrieval (Anthropic)
**Two techniques combined:**
1. **Contextual Embeddings:** Prepending a short, chunk-specific context summary (explaining where the chunk sits within the full document) to each chunk *before* generating its vector embedding.
2. **Contextual BM25:** Generating a lexical BM25 index over those same context-enriched chunks so exact keyword/identifier matches benefit from document-level context as well.
*(Combined with Reciprocal Rank Fusion and optional reranking, this cuts retrieval failure rates significantly compared to standard isolated chunk embeddings.)*

---

## Task 2: MCP Architecture (Host – Client – Server)

```mermaid
flowchart LR
    subgraph Host["MCP Host (e.g., Cursor, Kiro, Claude Desktop, Custom Agent)"]
        C1["MCP Client 1"]
        C2["MCP Client 2"]
    end

    S1["Local MCP Server\n(agentic-rag-mcp)"]
    S2["Remote MCP Server\n(External API / DB)"]

    C1 <-->|"stdio (JSON-RPC 2.0)"| S1
    C2 <-->|"Streamable HTTP (JSON-RPC 2.0)"| S2
```

---

## Task 3: Retrieval as a Tool (`search_docs`)
In `src/tools.py` and `src/mcp_server.py`, `retrieve()` was refactored into an MCP tool named `search_docs(query: str, source: str | None = None, k: int = 3)`:
- `query`: Rewritten search query passed by the agent.
- `source`: Optional metadata filter (`where={"source": source}`) narrowing ChromaDB vector search to a specific file (e.g., `incident_reports.md`).
- `k`: Number of top-scoring contextual chunks returned (clamped between `1` and `10`).

---

## Task 4: MCP Primitives (Tools, Resources & Prompts)
The `novacore-agentic-rag` MCP server (`src/mcp_server.py`) exposes all three MCP primitives over `stdio`:
- **Tools (Model-Controlled):** Executable functions the LLM chooses to call—`search_docs` (ChromaDB retrieval), `add_note`, and `list_notes` (SQLite persistence in `notes.db`).
- **Resources (Application-Controlled — Bonus):** Read-only data exposed via URIs (`docs://catalog` and `docs://{doc_name}`) so hosts can inspect or attach knowledge files directly without spending an LLM tool call.
- **Prompts (User-Controlled — Bonus):** Reusable, parameterized workflow templates (`investigate_incident(incident_id)`) that standardize multi-step incident lookups across any MCP host.

Verified in both **MCP Inspector** (`npx @modelcontextprotocol/inspector uv run python -m src.mcp_server`) and a real MCP host (**Cursor IDE** via `.cursor/mcp.json`).

---

## Task 5: 10 Multi-Hop Questions & Search Counts
Ten multi-hop questions (`Q01`–`Q10`) requiring 2–3 sequential searches across `incident_reports.md`, `service_catalog.md`, `oncall_policy.md`, `architecture_specs.md`, and `security_compliance.md` were executed and logged in [`tests/EVAL_RESULTS.md`](tests/EVAL_RESULTS.md).