# NovaCore Agentic RAG & Model Context Protocol (MCP) Server

## Demo Video
Watch the end-to-end walkthrough—covering the GitHub repo, `EVAL_RESULTS.md` (`15/15`), live multi-hop and refusal runs in `src/agent.py`, MCP Inspector (`search_docs`, `docs://catalog`, and `investigate_incident`), and Cursor IDE host integration:

**[▶ Watch the Demo Video on Google Drive](https://drive.google.com/file/d/12N_xekSt6GBVIXVjfTDz8Ds44c3zNe9q/view?usp=sharing)**

An **Agentic Retrieval-Augmented Generation (RAG)** assistant and **MCP Server** built with Python, ChromaDB, SQLite, and the official MCP Python SDK (`mcp` v2.x).

Unlike a static single-pass RAG chain, this assistant treats retrieval as an agentic tool (`search_docs`), rewrites vague user questions into targeted sub-queries, filters searches by document metadata, enforces a strict **3-search budget**, cites every factual claim inline (`[source | section]`), and refuses to answer when facts are absent from the knowledge base.

---

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Rubric & Feature Coverage](#rubric--feature-coverage)
3. [Project Structure](#project-structure)
4. [Setup & Installation](#setup--installation)
5. [Running the System](#running-the-system)
6. [MCP Host Configuration](#mcp-host-configuration)
7. [Example Runs](#example-runs)
8. [15-Question Evaluation Summary](#15-question-evaluation-summary)
9. [Verification Screenshots](#verification-screenshots)

---

## Architecture Overview

```mermaid
flowchart TB
    subgraph Hosts["MCP Hosts"]
        CLI["Python MCP Client Agent\n(src/agent.py + Gemini)"]
        IDE["Cursor IDE MCP Host\n(.cursor/mcp.json)"]
        INSP["MCP Inspector\n(Browser Debugger)"]
    end

    subgraph Server["NovaCore MCP Server (src/mcp_server.py — stdio)"]
        T1["Tool: search_docs(query, source, k)"]
        T2["Tool: add_note(title, content)"]
        T3["Tool: list_notes()"]
        R1["Resource: docs://catalog & docs://{doc_name}"]
        P1["Prompt: investigate_incident(incident_id)"]
    end

    subgraph Storage["Local Persistence Layer"]
        CHROMA[("ChromaDB\n(./chroma_db)\nContextual Embeddings")]
        SQLITE[("SQLite\n(./notes.db)\nPersistent Notes")]
        DOCS["Markdown Knowledge Base\n(data/docs/*.md)"]
    end

    CLI <-->|"stdio (JSON-RPC 2.0)"| Server
    IDE <-->|"stdio (JSON-RPC 2.0)"| Server
    INSP <-->|"stdio (JSON-RPC 2.0)"| Server

    T1 --> CHROMA
    T2 --> SQLITE
    T3 --> SQLITE
    R1 --> DOCS
    DOCS -->|"src/ingest.py"| CHROMA
```

---

## Rubric & Feature Coverage

* **Contextual Retrieval & Metadata Ingestion (`src/ingest.py`):** Splits Markdown documents by section, prepends document-level context (`[Context: Title | Section | Category | Date]`) prior to embedding, and persists rich metadata (`source`, `doc_title`, `section`, `category`, `date`) in ChromaDB.
* **Agentic RAG Loop (`src/agent.py`):**
  * **True MCP Client:** Spawns `src/mcp_server.py` over `stdio` via `ClientSession` and dynamically maps MCP tool schemas into Gemini tool declarations.
  * **Query Rewriting & Multi-Hop Decomposition:** Rewrites conversational queries into keyword-dense sub-queries with optional `source` metadata filters (`incident_reports.md`, `service_catalog.md`, `oncall_policy.md`, `architecture_specs.md`, `security_compliance.md`).
  * **Search Budget Enforcement:** Hard-capped at **3 `search_docs` calls** per user question.
  * **Inline Citations & Strict Refusal:** Enforces `[source | section]` citations on every factual claim and refuses unanswerable questions without hallucination.
  * **API Resilience:** Implements exponential backoff with jitter and multi-model fallback (`gemini-3.5-flash-lite` → `gemini-4-hydrogen` → `gemini-3.8-flash`) against transient `503`/`429` spikes.
* **MCP Server & Bonus Primitives (`src/mcp_server.py`):**
  * **Tools (Model-Controlled):** `search_docs`, `add_note`, `list_notes`
  * **Resources (Application-Controlled — Bonus):** `docs://catalog` (static catalog URI) and `docs://{doc_name}` (dynamic document reader template)
  * **Prompt Template (User-Controlled — Bonus):** `investigate_incident(incident_id)`
* **15-Question Evaluation & Learning Notes (`tests/run_eval.py`, `LEARNING_NOTES.md`):** Automated benchmark auditing 10 multi-hop questions, 2 single-hop filtered questions, and 3 unanswerable refusal questions, alongside completed theoretical answers in [`LEARNING_NOTES.md`](LEARNING_NOTES.md).

---

## Project Structure

```text
agentic-rag-mcp/
├── .cursor/
│   └── mcp.json                 # Portable Cursor IDE MCP server configuration
├── data/
│   └── docs/                    # 5 interconnected NovaCore Markdown knowledge files
│       ├── architecture_specs.md
│       ├── incident_reports.md
│       ├── oncall_policy.md
│       ├── security_compliance.md
│       └── service_catalog.md
├── src/
│   ├── __init__.py
│   ├── ingest.py                # Contextual chunking + ChromaDB persistence pipeline
│   ├── tools.py                 # Core search_docs, add_note, and list_notes logic
│   ├── mcp_server.py            # FastMCP/MCPServer exposing tools, resources & prompt
│   └── agent.py                 # MCP stdio client + ReAct agent with retry/fallback
├── tests/
│   ├── run_eval.py              # 15-question automated evaluation runner
│   └── EVAL_RESULTS.md          # Complete evaluation table, tool traces & citations
├── screenshots/                 # MCP Inspector & Cursor IDE verification screenshots
├── LEARNING_NOTES.md            # Week 3 Learning Phase tasks (Tasks 1–5)
├── pyproject.toml
├── uv.lock
└── README.md
```

---

## Setup & Installation

### 1. Clone the Repository
```bash
git clone [https://github.com/KhurramDevOps/agentic-rag-mcp.git](https://github.com/KhurramDevOps/agentic-rag-mcp.git)
cd agentic-rag-mcp
```

### 2. Install Dependencies with `uv`
```bash
uv sync
```

### 3. Configure Environment Variables
```bash
cp .env.example .env
```
Open `.env` and add your Gemini API key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
MODEL_NAME=gemini-3.5-flash-lite
```

### 4. Ingest Documents into ChromaDB
```bash
uv run python -m src.ingest
```

---

## Running the System

### Interactive Agentic RAG CLI
Start the agent (which automatically launches `src/mcp_server.py` over `stdio`):
```bash
uv run python -m src.agent
```

### MCP Inspector (Visual Browser Debugger)
Inspect and execute all tools, resources, and prompt templates in your browser:
```bash
npx @modelcontextprotocol/inspector uv run python -m src.mcp_server
```

### Automated 15-Question Evaluation Suite
Run the full multi-hop and refusal benchmark and regenerate `tests/EVAL_RESULTS.md`:
```bash
uv run python -m tests.run_eval
```

---

## MCP Host Configuration

To connect `novacore-agentic-rag` to **Cursor IDE** (already included in `.cursor/mcp.json`) or **Kiro / Claude Desktop**, add the following configuration block:

```json
{
  "mcpServers": {
    "novacore-agentic-rag": {
      "command": "uv",
      "args": [
        "--directory",
        ".",
        "run",
        "python",
        "-m",
        "src.mcp_server"
      ]
    }
  }
}
```
*(Note: For global user-level MCP configs outside the project root, replace `"."` with the absolute path to your cloned `agentic-rag-mcp` directory.)*

---

## Example Runs

### Example 1: Multi-Hop Query Across 3 Documents
```text
Ask > Who maintains the service that caused the October 24, 2026 latency spike, and what is the SEV-1 acknowledgement SLA?
  [Search 1/3] args={"query": "October 24 2026 latency spike incident root cause service", "source": "incident_reports.md"}
  [Search 2/3] args={"query": "Pulse Cache SVC-05 owner maintainer", "source": "service_catalog.md"}
  [Search 3/3] args={"query": "SEV-1 acknowledgement SLA", "source": "oncall_policy.md"}

Answer (searches used: 3/3):
The October 24, 2026 latency spike was caused by **Pulse Cache (`SVC-05`)**, which is owned by Squad Atlas and maintained by **Marcus Vance** (`marcus.v@novacore.io`) [incident_reports.md | INC-2026-104: October Query Latency Spike; service_catalog.md | Edge & Gateway Team (Squad Atlas)].

The acknowledgement SLA for a SEV-1 incident is **10 minutes** for the primary service owner [oncall_policy.md | Severity Levels & Response SLAs].
```

### Example 2: Unanswerable Question (Strict Refusal)
```text
Ask > What is NovaCore's parental leave policy for remote employees?
  [Search 1/3] args={"query": "parental leave remote employees"}
  [Search 2/3] args={"query": "parental leave policy benefits HR remote"}
  [Search 3/3] args={"query": "leave benefits remote", "source": "service_catalog.md"}

Answer (searches used: 3/3):
The NovaCore documentation does not contain information regarding a parental leave policy for remote employees.
```

---

## 15-Question Evaluation Summary

All 15 benchmark questions passed (`10/10` multi-hop, `2/2` single-hop filtered, `3/3` unanswerable refusals) within the 3-search budget. Full rewritten queries, tool traces, and cited responses are documented in [`tests/EVAL_RESULTS.md`](tests/EVAL_RESULTS.md).

| Category | Questions | Searches Used | Outcome |
| :--- | :---: | :---: | :--- |
| **Multi-Hop (2–3 documents)** | `Q01` – `Q10` | `1/3` – `3/3` | 10/10 accurately synthesized with `[source | section]` citations |
| **Single-Hop (Metadata-Filtered)** | `Q11` – `Q12` | `1/3` – `2/3` | 2/2 exact specification retrieval with citations |
| **Unanswerable (Refusal Guardrail)** | `Q13` – `Q15` | `2/3` – `3/3` | 3/3 cleanly refused without hallucination |

---

## Verification Screenshots

### 1. MCP Inspector — `search_docs` Tool Execution
![MCP Inspector search_docs](screenshots/inspector_search_docs.png)

### 2. MCP Inspector — `add_note` Tool Execution
![MCP Inspector add_note](screenshots/inspector_add_note.png)

### 3. MCP Inspector — `list_notes` Tool Execution
![MCP Inspector list_notes](screenshots/inspector_list_notes.png)

### 4. MCP Inspector — Resources (`docs://catalog` & `docs://{doc_name}`) (Bonus)
![MCP Inspector Resource Catalog](screenshots/inspector_resource_catalog.png)
![MCP Inspector Resource Document](screenshots/inspector_resource_doc.png)

### 5. MCP Inspector — Prompt Template (`investigate_incident`) (Bonus)
![MCP Inspector Prompt Template](screenshots/inspector_prompt.png)

### 6. Real MCP Host Integration — Cursor IDE Agent Chat
![Cursor IDE MCP Host](screenshots/cursor_mcp_host.png)