# Pinecone ingestion script for loading documents from a folder and indexing them into Pinecone.
import os
import sys
from dotenv import load_dotenv
load_dotenv()

from pathlib import Path
from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from pinecone import Pinecone
from langchain.schema import Document
from PyPDF2 import PdfReader

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from config import PINECONE_API_KEY, PINECONE_INDEX_NAME, OPENAI_API_KEY

if not PINECONE_API_KEY or not PINECONE_INDEX_NAME:
    raise ValueError(
        "Missing Pinecone configuration. Set PINECONE_API_KEY and PINECONE_INDEX_NAME in your .env file."
    )

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY must be set in your environment or .env file.")

pinecone = Pinecone(api_key=PINECONE_API_KEY)

SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}


def load_text_file(file_path: Path) -> str:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def load_pdf_text(file_path: Path) -> str:
    if PdfReader is None:
        raise ImportError("Install PyPDF2 to read PDF files: pip install PyPDF2")

    reader = PdfReader(str(file_path))
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)
    return "\n\n".join(pages)


def load_documents_from_folder(folder_path: str = "documents"):
    folder = Path(folder_path)
    if not folder.exists():
        raise FileNotFoundError(f"Documents folder not found: {folder.resolve()}")

    documents = []
    for path in sorted(folder.rglob("*")):
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        if path.suffix.lower() == ".pdf":
            text = load_pdf_text(path)
        else:
            text = load_text_file(path)

        if not text.strip():
            continue

        documents.append(
            Document(
                page_content=text,
                metadata={
                    "source": str(path),
                    "title": path.name,
                },
            )
        )

    return documents


def ingest_to_pinecone(folder_path: str = "documents"):
    print(f"Loading documents from: {folder_path}")
    documents = load_documents_from_folder(folder_path)
    if not documents:
        print("No supported documents found to ingest.")
        return

    print(f"Loaded {len(documents)} documents. Creating embeddings and ingesting to Pinecone...")
    embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
    vectorstore = PineconeVectorStore.from_documents(
        index_name=PINECONE_INDEX_NAME,
        embedding=embeddings,
        documents=documents,
    )
    vectorstore.add_documents(documents)
    print(f"Ingested {len(documents)} documents into Pinecone index '{PINECONE_INDEX_NAME}'.")


if __name__ == "__main__":
    ingest_to_pinecone("documents/pinecone")
