import os
import sys
from pathlib import Path
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD

if not NEO4J_USER or not NEO4J_PASSWORD:
    raise ValueError(
        "Missing Neo4j credentials. Set NEO4J_URI, NEO4J_USER, and NEO4J_PASSWORD in your .env file."
    )

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))


def close_driver():
    driver.close()


def create_document(tx, document_id, title, text):
    tx.run(
        "MERGE (d:Document {id: $document_id}) "
        "SET d.title = $title, d.text = $text",
        document_id=document_id,
        title=title,
        text=text,
    )


def create_entity(tx, name, label):
    tx.run(
        "MERGE (e:Entity {name: $name}) "
        "SET e.label = $label",
        name=name,
        label=label,
    )


def create_relation(tx, document_id, entity_name, relation_type="MENTIONS"):
    tx.run(
        "MATCH (d:Document {id: $document_id}), (e:Entity {name: $entity_name}) "
        "MERGE (d)-[r:MENTIONS {type: $relation_type}]->(e)",
        document_id=document_id,
        entity_name=entity_name,
        relation_type=relation_type,
    )


def load_pdf_text(file_path):
    try:
        from PyPDF2 import PdfReader
    except ImportError as exc:
        raise ImportError(
            "Install PyPDF2 to load PDF documents: pip install PyPDF2"
        ) from exc

    reader = PdfReader(file_path)
    text_parts = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text_parts.append(page_text)
    return "\n".join(text_parts)


def load_text_file(file_path):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def load_documents_from_folder(folder_path="documents/kg"):
    folder = Path(folder_path)
    if not folder.is_absolute():
        folder = ROOT_DIR / folder

    if not folder.exists():
        raise FileNotFoundError(f"Documents folder not found: {folder.resolve()}")

    documents = []
    for path in sorted(folder.glob("*")):
        if path.suffix.lower() not in {".pdf", ".txt", ".md"}:
            continue

        if path.suffix.lower() == ".pdf":
            text = load_pdf_text(path)
        else:
            text = load_text_file(path)

        documents.append(
            {
                "id": path.stem,
                "title": path.name,
                "text": text,
                "entities": [],
            }
        )

    return documents


def ingest_documents(documents):
    with driver.session() as session:
        for document in documents:
            session.execute_write(
                create_document,
                document["id"],
                document.get("title", ""),
                document.get("text", ""),
            )

            for entity in document.get("entities", []):
                session.execute_write(
                    create_entity,
                    entity["name"],
                    entity.get("label", "Entity"),
                )
                session.execute_write(
                    create_relation,
                    document["id"],
                    entity["name"],
                    entity.get("relation", "MENTIONS"),
                )


def run_custom_query(cypher_query, parameters=None):
    with driver.session() as session:
        result = session.run(cypher_query, parameters or {})
        return [record.data() for record in result]


if __name__ == "__main__":
    documents = load_documents_from_folder("documents/kg")
    ingest_documents(documents)
    print(f"Ingested {len(documents)} documents from the documents/kg folder.")
    print(run_custom_query("MATCH (d:Document) RETURN d.id AS document_id, d.title AS title LIMIT 20"))
