# Caller for Pinecone API
import os
from pinecone import Pinecone
from dotenv import load_dotenv
load_dotenv()

from config import PINECONE_API_KEY, PINECONE_INDEX_NAME

if not PINECONE_API_KEY or not PINECONE_INDEX_NAME:
    raise ValueError(
        "Missing Pinecone configuration. Set PINECONE_API_KEY and PINECONE_INDEX_NAME in your .env file."
    )

pc = Pinecone(api_key=PINECONE_API_KEY)


def upsert_to_pinecone(vectors):
    index = pc.Index(PINECONE_INDEX_NAME)
    index.upsert(vectors=vectors)
    return True


def query_pinecone(vector, top_k=5):
    index = pc.Index(PINECONE_INDEX_NAME)
    query_response = index.query(vector=vector, top_k=top_k, include_metadata=True)
    return query_response.to_dict().get("matches", [])

