import os
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain.agents import create_agent
from config import OPENAI_API_KEY
from main import retrieve_from_kg, retrieve_from_pinecone

load_dotenv()

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY must be set in your environment or .env file.")

class QueryRequest(BaseModel):
    query: str

app = FastAPI(title="Knowledge Agent API")

@tool
def search_pinecone(query: str, top_k: int = 5):
    """Search Pinecone with a text query and return matching vectors."""
    try:
        result = retrieve_from_pinecone(query=query, top_k=top_k)
        print(f"Pinecone search result: {result}")
        return result
    except Exception as e:
        error_msg = f"Error accessing Pinecone: {str(e)}"
        print(f"Pinecone error: {error_msg}")
        return error_msg


@tool
def list_kg_documents():
    """Return a list of documents currently stored in the Neo4j knowledge graph."""
    try:
        result = retrieve_from_kg()
        print(f"Neo4j query result: {result}")
        return result
    except Exception as e:
        error_msg = f"Error accessing Neo4j knowledge graph: {str(e)}"
        print(f"Neo4j error: {error_msg}")
        return error_msg


SYSTEM_PROMPT = """You are a knowledge agent that MUST use tools to answer questions. You have access to the following tools:

- search_pinecone(query, top_k): Use this to search for content, topics, and information within documents. This searches your Pinecone vector database for actual content.
- list_kg_documents(): Use this to get metadata about documents available in the knowledge graph.

CRITICAL: You MUST ALWAYS use at least one tool for every question. For comprehensive answers, consider using BOTH tools.

Process:
1. If user asks about specific topics/content -> use search_pinecone
2. If user asks about what documents exist -> use list_kg_documents  
3. If user asks about "what knowledge you have" or similar -> USE BOTH TOOLS: first list_kg_documents, then search_pinecone with general terms
4. Use the tool results to formulate your answer
5. Only if tools return no relevant results, say: "I don't have information about that in my knowledge base."

Examples:
- "What do you know about X?" -> use search_pinecone
- "Tell me about Y" -> use search_pinecone
- "What documents do you have?" -> use list_kg_documents
- "What knowledge do you have?" -> use list_kg_documents AND search_pinecone
- "List your knowledge" -> use list_kg_documents AND search_pinecone
- "What topics can you help with?" -> use search_pinecone with general terms
""" 

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
tools = [search_pinecone, list_kg_documents]

# Create agent using create_agent
agent = create_agent(llm, tools=tools, system_prompt=SYSTEM_PROMPT)


@app.post("/query")
def query_agent(request: QueryRequest):
    try:
        # Prepare input in the correct format for LangChain agent
        inputs = {
            "messages": [
                {"role": "user", "content": request.query}
            ]
        }
        
        # Invoke the agent
        result = agent.invoke(inputs)
        print(f"Agent result: {result}")
        
        # Extract the final message content
        if "messages" in result and result["messages"]:
            last_message = result["messages"][-1]
            if hasattr(last_message, 'content'):
                result_text = last_message.content
            else:
                result_text = str(last_message)
        else:
            result_text = "No result"
        
        return {
            "query": request.query,
            "result": result_text,
        }
        
    except Exception as e:
        print(f"Error in query_agent: {e}")
        import traceback
        traceback.print_exc()
        
        return {
            "query": request.query,
            "result": f"Error: {str(e)}",
        }


@app.get("/health")
def health_check():
    return {"status": "ok"}
