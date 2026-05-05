# Hybrid Agentic RAG System using Neo4j Knowledge Graph + Pinecone Vector Search

A sophisticated knowledge management system that combines Neo4j graph database with Pinecone vector database to create an intelligent knowledge agent capable of answering questions using both structured metadata and semantic search.

## Architecture

### Dual Database Approach

- **Neo4j**: Stores document metadata, relationships, and structured information
- **Pinecone**: Stores vector embeddings of document content for semantic search
- **LangChain Agent**: Orchestrates queries between both databases intelligently

### Knowledge Agent

The system features an intelligent agent that:
- **Uses both databases** to provide comprehensive answers
- **Understands query intent** to choose the right tools
- **Combines results** from Neo4j metadata and Pinecone semantic search
- **Provides contextual responses** based on actual document content

## Features

### 🤖 Intelligent Knowledge Agent
- **Natural Language Queries**: Ask questions in plain English
- **Dual Source Integration**: Seamlessly combines Neo4j and Pinecone results
- **Context-Aware Responses**: Uses both document metadata and content
- **Tool-Based Architecture**: Agent uses specialized tools for different query types

### 📊 Neo4j Knowledge Graph
- **Document Metadata**: Store document titles, IDs, and relationships
- **Entity Relationships**: Track connections between documents and entities
- **Structured Queries**: Fast retrieval of document information

### 🔍 Pinecone Vector Search
- **Semantic Search**: Find relevant content based on meaning, not just keywords
- **Content Embeddings**: Vector representations of document text
- **Similarity Matching**: Find related documents even with different wording

## API Endpoints

### `/query` - Knowledge Agent Query
**Method**: POST  
**Body**: 
```json
{
  "query": "your question here"
}
```

**Examples**:
- `"what knowledge do you have?"` - Uses both Neo4j and Pinecone
- `"tell me about HR policies"` - Uses Pinecone for content search
- `"what documents are available?"` - Uses Neo4j for metadata
- `"who is Alice Johnson?"` - Searches content for specific entities

### `/health` - Health Check
**Method**: GET  
Returns system status

## How the Agent Works

### Tool Selection Logic

The agent intelligently chooses tools based on query intent:

1. **`list_kg_documents()`** - For questions about document inventory
   - "What documents do you have?"
   - "List available files"
   - "What knowledge sources exist?"

2. **`search_pinecone()`** - For content-specific questions
   - "Tell me about [topic]"
   - "What does [document] say about [subject]?"
   - "Find information about [entity]"

3. **Both Tools** - For comprehensive knowledge questions
   - "What knowledge do you have?"
   - "What can you help me with?"
   - "Show me everything you know"

### Response Generation

The agent:
1. **Analyzes query intent** to select appropriate tools
2. **Executes tool calls** to gather information
3. **Synthesizes results** from multiple sources
4. **Provides contextual answers** based on actual content

## Setup

### Prerequisites
- Python 3.11+
- Neo4j database (AuraDB or local)
- Pinecone account
- OpenAI API key

### Installation

```bash
# Clone repository
git clone https://github.com/madan2519/neo4j_knoledgegraph.git
cd neo4j_knoledgegraph

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

Create `.env` file:
```env
# Neo4j Configuration
NEO4J_URI=neo4j+s://your-database.databases.neo4j.io
NEO4J_USERNAME=your-username
NEO4J_PASSWORD=your-password

# Pinecone Configuration
PINECONE_API_KEY=your-pinecone-api-key
PINECONE_INDEX_NAME=your-index-name
PINECONE_ENV=us-east-1

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key
```

### Data Ingestion

```bash
# Ingest documents into Neo4j
python kg/ingest.py

# Ingest documents into Pinecone
python pinecone_db/ingestion.py
```

### Running the Agent

```bash
# Start the FastAPI server
uvicorn knowledge_agent:app --reload --host 0.0.0.0 --port 8080
```

## Usage Examples

### Query Examples

```bash
# Comprehensive knowledge query
curl -X POST "http://localhost:8080/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "what knowledge do you have?"}'

# Specific content search
curl -X POST "http://localhost:8080/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "tell me about HR policies"}'

# Document listing
curl -X POST "http://localhost:8080/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "what documents do you have?"}'
```

### Sample Responses

**Query**: "what knowledge do you have?"
```json
{
  "query": "what knowledge do you have?",
  "result": "I have access to various documents and knowledge related to HR policies, benefits, and technical designs. Here are some of the documents available in my knowledge base:\n\n1. **Employee Organization Handbook** - A comprehensive guide for employees regarding organizational policies and procedures.\n2. **IT Assets and Incidents** - Documentation related to IT asset management and incident reporting.\n\nAdditionally, I found specific information from the **HR Policies and Benefits Guide** which includes:\n- Eligibility for hybrid work three days per week\n- Annual leave entitlement of 18 days for associates and 24 days for managers\n- Learning reimbursement for approved certifications\n\nFrom the **Project Orion Technical Design**, I have details about:\n- An internal talent intelligence platform\n- Technology stack using React, FastAPI, PostgreSQL, and Redis\n- Vector search implementation using Pinecone"
}
```

## Document Structure

```
documents/
├── kg/                    # Documents for Neo4j ingestion
│   ├── Employee_Org_Handbook.pdf
│   └── IT_Assets_And_Incidents.pdf
└── pinecone/              # Documents for Pinecone ingestion
    ├── HR_Policies_and_Benefits_Guide.pdf
    └── Project_Orion_Technical_Design.pdf
```

## Technology Stack

- **Backend**: FastAPI
- **AI/LLM**: LangChain with OpenAI GPT-4o-mini
- **Graph Database**: Neo4j
- **Vector Database**: Pinecone
- **Embeddings**: OpenAI text-embedding models
- **Python**: 3.11+

## Key Features

- ✅ **Intelligent Tool Selection**: Agent chooses right database based on query
- ✅ **Dual Source Integration**: Combines metadata and content seamlessly
- ✅ **Semantic Search**: Finds relevant content based on meaning
- ✅ **RESTful API**: Clean HTTP interface for integration
- ✅ **Error Handling**: Graceful fallbacks when databases are unavailable
- ✅ **Scalable Architecture**: Can handle large document collections

## Future Enhancements

- [ ] Document upload interface
- [ ] Real-time document indexing
- [ ] Advanced filtering capabilities
- [ ] Multi-language support
- [ ] Document versioning
- [ ] User authentication and authorization

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.
