# knowledge graph retrieval module
from neo4j import GraphDatabase
from dotenv import load_dotenv
import os

load_dotenv()

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

if not NEO4J_USER or not NEO4J_PASSWORD:
    raise ValueError(
        "Missing Neo4j credentials. Set NEO4J_URI, NEO4J_USER, and NEO4J_PASSWORD in your .env file."
    )

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))


def close_driver():
    driver.close()
    print("Driver closed")

def retrieve_documents_by_entity(entity_name):
    with driver.session() as session:
        result = session.run(
            "MATCH (d:Document)-[:MENTIONS]->(e:Entity {name: $entity_name}) "
            "RETURN d.id AS document_id, d.title AS title, d.text AS text",
            entity_name=entity_name,
        )
        documents = []
        for record in result:
            documents.append(
                {
                    "document_id": record["document_id"],
                    "title": record["title"],
                    "text": record["text"],
                }
            )
        return documents


if __name__ == "__main__":
    entity_name = "Python"
    documents = retrieve_documents_by_entity(entity_name)
    print(f"Documents mentioning '{entity_name}':")
    for doc in documents:
        print(f"- {doc['title']} (ID: {doc['document_id']})")