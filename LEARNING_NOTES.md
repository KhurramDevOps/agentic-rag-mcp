# Learning Notes: Agentic RAG & Model Context Protocol (MCP)

## Task 1: Contextual Retrieval (Anthropic)
**Two techniques combined:**
1. **Contextual Embeddings:** Prepending a short, LLM-generated chunk-specific context summary (explaining where the chunk sits within the full document) to each chunk *before* generating its vector embedding.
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