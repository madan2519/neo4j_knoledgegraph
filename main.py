# a main method which will call both knowledge graph and pinecone vector store as per the user query

from kg.ingest import run_custom_query
from pinecone_db.caller import query_pinecone
from langchain_openai import OpenAIEmbeddings
from config import OPENAI_API_KEY


def retrieve_from_kg(query=None):
    if query is None or not query.strip():
        query = "MATCH (d:Document) RETURN d.id AS document_id, d.title AS title LIMIT 20"
    return run_custom_query(query)


def retrieve_from_pinecone(query, top_k=5):
    embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
    vector = embeddings.embed_query(query)
    return query_pinecone(vector=vector, top_k=top_k)


if __name__ == "__main__":
    kg_results = retrieve_from_kg()
    print("KG results:", kg_results)

    pinecone_results = retrieve_from_pinecone("Example user question", top_k=5)
    print("Pinecone results:", pinecone_results)
