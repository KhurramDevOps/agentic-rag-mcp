"""Contextual document ingestion pipeline into ChromaDB with rich metadata."""

from pathlib import Path
import re
import chromadb
from chromadb.utils import embedding_functions

DOCS_DIR = Path("data/docs")
CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "novacore_docs"


def parse_markdown_file(file_path: Path) -> list[dict]:
    """Parse frontmatter metadata and split markdown into contextualized section chunks."""
    raw_text = file_path.read_text(encoding="utf-8")

    # Extract simple frontmatter (date, category)
    date_val = "unknown"
    category_val = "general"
    fm_match = re.match(r"^---\n(.*?)\n---\n(.*)$", raw_text, re.DOTALL)
    if fm_match:
        fm_block, body = fm_match.group(1), fm_match.group(2)
        for line in fm_block.splitlines():
            if line.startswith("date:"):
                date_val = line.split(":", 1)[1].strip()
            elif line.startswith("category:"):
                category_val = line.split(":", 1)[1].strip()
    else:
        body = raw_text

    # Extract document title (# Heading)
    title_match = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
    doc_title = title_match.group(1).strip() if title_match else file_path.stem

    # Split by ## Section headings
    sections = re.split(r"(?=^##\s+)", body, flags=re.MULTILINE)
    chunks = []

    for idx, sec in enumerate(sections):
        sec = sec.strip()
        if not sec or sec.startswith("# "):
            continue

        lines = sec.splitlines()
        section_title = lines[0].replace("##", "").strip()
        section_body = "\n".join(lines[1:]).strip()
        if not section_body:
            continue

        # Contextual Retrieval: prepend document & section context before embedding
        contextual_prefix = (
            f"[Context: {doc_title} ({file_path.name}) | "
            f"Section: {section_title} | Category: {category_val} | Date: {date_val}]\n"
        )
        enriched_text = contextual_prefix + section_body

        chunks.append(
            {
                "id": f"{file_path.stem}_sec_{idx}",
                "text": enriched_text,
                "metadata": {
                    "source": file_path.name,
                    "doc_title": doc_title,
                    "section": section_title,
                    "category": category_val,
                    "date": date_val,
                    "chunk_index": idx,
                },
            }
        )

    return chunks


def run_ingestion() -> None:
    """Ingest all markdown documents from data/docs into persistent ChromaDB."""
    if not DOCS_DIR.exists():
        raise FileNotFoundError(f"Documents directory not found: {DOCS_DIR}")

    client = chromadb.PersistentClient(path=CHROMA_PATH)
    ef = embedding_functions.DefaultEmbeddingFunction()

    # Reset collection on re-ingestion for idempotency
    try:
        client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        embedding_function=ef,
        metadata={"description": "NovaCore contextual knowledge base"},
    )

    all_chunks = []
    for md_file in sorted(DOCS_DIR.glob("*.md")):
        file_chunks = parse_markdown_file(md_file)
        all_chunks.extend(file_chunks)
        print(f"Parsed {md_file.name}: {len(file_chunks)} contextual chunks")

    if not all_chunks:
        print("No chunks found to ingest.")
        return

    collection.add(
        ids=[c["id"] for c in all_chunks],
        documents=[c["text"] for c in all_chunks],
        metadatas=[c["metadata"] for c in all_chunks],
    )
    print(f"\nSuccessfully ingested {len(all_chunks)} chunks into '{COLLECTION_NAME}' at {CHROMA_PATH}.")


if __name__ == "__main__":
    run_ingestion()