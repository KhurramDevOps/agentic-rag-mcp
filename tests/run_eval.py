"""Automated 15-question evaluation runner for NovaCore Agentic RAG MCP Assistant."""

import asyncio
from datetime import datetime, timezone
from pathlib import Path
import time
from src.agent import run_agent_query

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESULTS_PATH = PROJECT_ROOT / "tests" / "EVAL_RESULTS.md"

EVAL_QUESTIONS = [
    # --- 10 Multi-Hop Questions (2+ searches across documents) ---
    {
        "id": "Q01",
        "type": "Multi-Hop (3 docs)",
        "question": "Who maintains the service that caused the October 24, 2026 latency spike, and what is the SEV-1 acknowledgement SLA?",
    },
    {
        "id": "Q02",
        "type": "Multi-Hop (3 docs)",
        "question": "Which team owns the service behind the November 14, 2026 ingestion stall, and within how many hours did its post-mortem have to be published?",
    },
    {
        "id": "Q03",
        "type": "Multi-Hop (2 docs)",
        "question": "Who is the primary AI Infrastructure Lead for ChromaCluster, and how long are tenant documents retained in it after account termination?",
    },
    {
        "id": "Q04",
        "type": "Multi-Hop (2 docs)",
        "question": "What embedding model does SVC-03 use, and who is the primary lead responsible for that service?",
    },
    {
        "id": "Q05",
        "type": "Multi-Hop (2 docs)",
        "question": "If Elena Rostova does not acknowledge a SEV-1 outage on Aegis API Gateway within 10 minutes, who must be paged?",
    },
    {
        "id": "Q06",
        "type": "Multi-Hop (2 docs)",
        "question": "What is the default cache TTL of Pulse Cache, and how was it modified during the INC-2026-104 mitigation?",
    },
    {
        "id": "Q07",
        "type": "Multi-Hop (2 docs)",
        "question": "Which services are co-maintained or led by Tariq Mahmood, and what is the retention window of the event bus he co-maintains?",
    },
    {
        "id": "Q08",
        "type": "Multi-Hop (2 docs)",
        "question": "Where are SEV-1 immutable audit logs stored for SOC 2 compliance, and which Slack channel is opened for a SEV-1 war room?",
    },
    {
        "id": "Q09",
        "type": "Multi-Hop (2 docs)",
        "question": "Which service enforces JWT rate limits at 1,200 requests per minute, and who serves as its backup on-call?",
    },
    {
        "id": "Q10",
        "type": "Multi-Hop (2 docs)",
        "question": "What caused the November 2026 vector indexing lag, and what is the SLA acknowledgement time for a SEV-2 ingestion lag over 1 hour?",
    },
    # --- 2 Single-Hop Filtered Questions ---
    {
        "id": "Q11",
        "type": "Single-Hop (Security)",
        "question": "How often must mutual TLS certificates and external LLM API keys be rotated?",
    },
    {
        "id": "Q12",
        "type": "Single-Hop (Architecture)",
        "question": "In which AWS region is NovaCore deployed and what is the normal p99 latency target for /v2/query?",
    },
    # --- 3 Unanswerable Questions (Strict Refusal Tests) ---
    {
        "id": "Q13",
        "type": "Unanswerable",
        "question": "What is NovaCore's parental leave policy for remote employees?",
    },
    {
        "id": "Q14",
        "type": "Unanswerable",
        "question": "What was NovaCore's Q3 2026 net revenue and EBITDA margin?",
    },
    {
        "id": "Q15",
        "type": "Unanswerable",
        "question": "Which Kubernetes version does NovaCore run on its production worker nodes?",
    },
]


async def run_evaluation(delay_seconds: int = 12) -> None:
    """Execute all 15 questions and write a formatted Markdown report."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines = [
        "# 15-Question Agentic RAG Evaluation Results",
        f"*Generated: {timestamp}*\n",
        "## Summary Table (Search Count & Multi-Hop Audit)",
        "| ID | Category | Searches Used | Rewritten Queries | Question |",
        "| :--- | :--- | :---: | :--- | :--- |",
    ]

    detailed_sections = ["\n---\n## Detailed Answers & Citations\n"]

    for idx, item in enumerate(EVAL_QUESTIONS, start=1):
        print(f"[{idx}/{len(EVAL_QUESTIONS)}] Running {item['id']} ({item['type']})...")
        res = await run_agent_query(item["question"], verbose=True)

        search_queries = [
            f"`{t['args'].get('query', '')}`"
            + (f" (`source={t['args']['source']}`)" if t["args"].get("source") else "")
            for t in res["tool_trace"]
            if t["tool"] == "search_docs"
        ]
        queries_str = " → ".join(search_queries) if search_queries else "None"

        lines.append(
            f"| {item['id']} | {item['type']} | {res['search_count']}/3 | {queries_str} | {item['question']} |"
        )

        detailed_sections.append(
            f"### {item['id']} [{item['type']}] — Searches Used: {res['search_count']}/3\n"
            f"**Question:** {item['question']}\n\n"
            f"**Tool Calls:** {queries_str}\n\n"
            f"**Agent Response:**\n> {res['answer'].replace(chr(10), chr(10) + '> ')}\n"
        )

        if idx < len(EVAL_QUESTIONS):
            time.sleep(delay_seconds)

    full_report = "\n".join(lines + detailed_sections)
    RESULTS_PATH.write_text(full_report, encoding="utf-8")
    print(f"\nEvaluation complete! Report saved to {RESULTS_PATH}")


if __name__ == "__main__":
    asyncio.run(run_evaluation(delay_seconds=12))