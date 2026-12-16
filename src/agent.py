"""Agentic RAG assistant acting as an MCP client over stdio to NovaCore MCP Server."""

import asyncio
import json
import os
from pathlib import Path
import random
import sys
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

PRIMARY_MODEL = os.getenv("MODEL_NAME", "gemini-3.5-flash-lite")
FALLBACK_MODELS = [PRIMARY_MODEL, "gemini-4-hydrogen", "gemini-3.8-flash"]
# Deduplicate while preserving order
MODEL_CHAIN = list(dict.fromkeys(FALLBACK_MODELS))
MAX_SEARCHES = 3

SYSTEM_INSTRUCTION = """You are the NovaCore Engineering & Operations Assistant.
You answer user questions strictly using information retrieved from the NovaCore knowledge base via MCP tools.

Follow these rules strictly:
1. QUERY REWRITING & MULTI-HOP PLANNING:
   - Rewrite vague or conversational user questions into concise, keyword-rich search queries before calling `search_docs`.
   - For multi-hop questions spanning different topics (e.g., an incident + service owner + on-call SLA), break the question into focused sub-queries across separate `search_docs` calls, using the optional `source` parameter when you know which document applies (`architecture_specs.md`, `service_catalog.md`, `incident_reports.md`, `oncall_policy.md`, `security_compliance.md`).
2. SEARCH BUDGET (MAX 3 SEARCHES):
   - You may call `search_docs` at most 3 times per user question. Make each query count.
3. INLINE CITATIONS:
   - Every factual statement in your final answer MUST include an inline citation formatted as `[source | section]`, e.g., `[incident_reports.md | INC-2026-104: October Query Latency Spike]`.
4. STRICT REFUSAL WHEN NOT FOUND:
   - If the retrieved chunks do not contain the answer after searching, explicitly refuse by stating that the NovaCore documentation does not contain that information. Never guess or rely on outside knowledge.
5. NOTES SUPPORT:
   - Only call `add_note` or `list_notes` when the user explicitly asks to save or view notes.
"""


def _generate_with_retry_and_fallback(
    client: genai.Client,
    contents: list[types.Content],
    tools: list[types.Tool],
    max_attempts_per_model: int = 4,
):
    """Call Gemini with exponential backoff + jitter and multi-model fallback on 503/429 spikes."""
    last_error = None
    for model_name in MODEL_CHAIN:
        for attempt in range(max_attempts_per_model):
            try:
                return client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        tools=tools,
                        temperature=0.1,
                    ),
                )
            except APIError as err:
                last_error = err
                if err.code in (429, 500, 502, 503, 504):
                    if attempt < max_attempts_per_model - 1:
                        delay = min(30.0, (2 ** attempt) * 1.5) + random.uniform(0.5, 2.0)
                        print(
                            f"  [Retry] {model_name} returned {err.code}; waiting {delay:.1f}s "
                            f"(attempt {attempt + 1}/{max_attempts_per_model})...",
                            file=sys.stderr,
                        )
                        time.sleep(delay)
                    else:
                        print(
                            f"  [Fallback] {model_name} unavailable after {max_attempts_per_model} attempts; switching model...",
                            file=sys.stderr,
                        )
                else:
                    raise
    raise last_error


def _mcp_tool_to_gemini_declaration(tool) -> types.FunctionDeclaration:
    """Convert an MCP Tool schema into a Gemini FunctionDeclaration."""
    schema = tool.input_schema or {"type": "object", "properties": {}}
    properties = {}
    for prop_name, prop_def in schema.get("properties", {}).items():
        prop_type = prop_def.get("type")
        if not prop_type and "anyOf" in prop_def:
            non_null = [t.get("type") for t in prop_def["anyOf"] if t.get("type") != "null"]
            prop_type = non_null[0] if non_null else "string"

        type_map = {
            "string": types.Type.STRING,
            "integer": types.Type.INTEGER,
            "number": types.Type.NUMBER,
            "boolean": types.Type.BOOLEAN,
        }
        gemini_type = type_map.get(prop_type, types.Type.STRING)
        properties[prop_name] = types.Schema(
            type=gemini_type,
            description=prop_def.get("description", ""),
        )

    return types.FunctionDeclaration(
        name=tool.name,
        description=tool.description or "",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties=properties,
            required=schema.get("required", []),
        ),
    )


async def run_agent_query(question: str, verbose: bool = True) -> dict:
    """Connect to the MCP server over stdio and answer a single question with tool-use tracking."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to your .env file.")

    gemini_client = genai.Client(api_key=api_key)

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "src.mcp_server"],
        cwd=str(PROJECT_ROOT),
    )

    search_count = 0
    tool_trace = []

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            mcp_tools_resp = await session.list_tools()
            declarations = [_mcp_tool_to_gemini_declaration(t) for t in mcp_tools_resp.tools]
            gemini_tools = [types.Tool(function_declarations=declarations)]

            contents = [
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=question)],
                )
            ]

            for step in range(6):
                response = _generate_with_retry_and_fallback(
                    client=gemini_client,
                    contents=contents,
                    tools=gemini_tools,
                )

                candidate = response.candidates[0]
                contents.append(candidate.content)

                function_calls = [
                    part.function_call
                    for part in candidate.content.parts
                    if part.function_call is not None
                ]

                if not function_calls:
                    final_answer = response.text or ""
                    return {
                        "question": question,
                        "answer": final_answer,
                        "search_count": search_count,
                        "tool_trace": tool_trace,
                    }

                response_parts = []
                for fc in function_calls:
                    tool_name = fc.name
                    tool_args = dict(fc.args) if fc.args else {}

                    if tool_name == "search_docs":
                        if search_count >= MAX_SEARCHES:
                            tool_output = (
                                f"Search limit reached ({MAX_SEARCHES} searches max). "
                                "Synthesize your answer from the chunks already retrieved or refuse if insufficient."
                            )
                        else:
                            search_count += 1
                            if verbose:
                                print(f"  [Search {search_count}/{MAX_SEARCHES}] args={json.dumps(tool_args)}")
                            mcp_result = await session.call_tool(tool_name, arguments=tool_args)
                            tool_output = "\n".join(
                                c.text for c in mcp_result.content if hasattr(c, "text")
                            )
                    else:
                        if verbose:
                            print(f"  [Tool: {tool_name}] args={json.dumps(tool_args)}")
                        mcp_result = await session.call_tool(tool_name, arguments=tool_args)
                        tool_output = "\n".join(
                            c.text for c in mcp_result.content if hasattr(c, "text")
                        )

                    tool_trace.append({"tool": tool_name, "args": tool_args})
                    response_parts.append(
                        types.Part.from_function_response(
                            name=tool_name,
                            response={"result": tool_output},
                        )
                    )

                contents.append(types.Content(role="user", parts=response_parts))

    return {
        "question": question,
        "answer": "Unable to complete reasoning within step limit.",
        "search_count": search_count,
        "tool_trace": tool_trace,
    }


async def interactive_cli() -> None:
    """Interactive terminal loop for testing the Agentic RAG MCP Assistant."""
    print("NovaCore Agentic RAG Assistant (connected via MCP stdio). Type 'exit' to quit.\n")
    while True:
        try:
            user_input = input("Ask > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break
        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            break

        result = await run_agent_query(user_input, verbose=True)
        print(f"\nAnswer (searches used: {result['search_count']}/{MAX_SEARCHES}):\n{result['answer']}\n")
        print("-" * 70)


if __name__ == "__main__":
    asyncio.run(interactive_cli())