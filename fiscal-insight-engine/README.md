# Simple_End_to_End_RAG_Pipeline

To create virtual env
python -m venv ragpipelineenv
source ragpipelineenv/Scripts/activate

1. Project Overview: What are we building?

This is a History-Aware Retrieval Augmented Generation (RAG) system.The Problem:Students usually build "stateless" RAG (Ask a question ->  Get answer -> Forget context). 

Real users ask follow-up questions: "What was the revenue?" by "How does that compare to last year?". 

The Solution:We will build a pipeline that:

Ingests & Persists: Parses PDFs, splits text intelligently, and saves embeddings to ChromaDB (persistent storage, not in-memory).

Re-phrases Queries: Uses a "History Aware Retriever" to transform vague follow-up questions into standalone search queries.

Cites Sources: Returns the exact page numbers and text chunks used to generate the answer.

Observes: Sends all traces (latency, token usage, prompt inputs) to LangSmith for debugging.

2. System Architecture (The "Linear" Pipeline):

Since we are avoiding LangGraph, we will use standard LangChain Runnables (| operator).

A. The Ingestion Service (Write Path)

User uploads nvidia_q3.pdf via FastAPI.

Loader: PyPDFLoader reads the file.

Splitter: RecursiveCharacterTextSplitter (Chunk size: 1000, Overlap: 200).

Vector Store: Embeds with OpenAI text-embedding-3-small and saves to ChromaDB (running as a service).


B. The Chat Service (Read Path):

User sends POST /chat with {"question": "What is the guidance?", "session_id": "user_123"}.

Contextualize Chain:

Input: User Question + Chat History.

LLM Task: "Rewrite this question to stand alone, ignoring the history if not needed."

Retrieval Chain:

Uses the rewritten question to query ChromaDB.

Retrieves top 5 relevant chunks.

Answer Chain:

Input: Context (Chunks) + Rewritten Question.

LLM Task: "Answer based ONLY on the context."

LangSmith: Logs the entire execution trace in the background.

3. The Project Structure

project-root/
├── .env                     # OPENAI_API_KEY, LANGCHAIN_API_KEY (for LangSmith)
├── pyproject.toml           # Dependencies (langchain, chromadb, fastapi, pydantic)
├── docker-compose.yml       # API + ChromaDB Service
├── Dockerfile               # API Container
│
├── src/
│   ├── config.py            # Env vars (Chunk sizes, Paths)
│   │
│   ├── api/                 # Interface
│   │   ├── main.py          # FastAPI App
│   │   ├── routes.py        # /ingest and /chat endpoints
│   │   └── schemas.py       # Pydantic Models (Request/Response)
│   │
│   ├── database/            # Persistence
│   │   └── chroma.py        # Logic to get ChromaDB client (Collection management)
│   │
│   ├── services/            # Business Logic
│   │   ├── ingestion.py     # PDF -> Chunks -> Add to Chroma
│   │   └── chat.py          # Handles chat history & invokes the chain
│   │
│   └── chains/              # LangChain Definitions
│       ├── retrieval.py     # Defines the "History Aware" chain
│       └── prompts.py       # System prompts (Contextualize + QA)
│
├── data/                    # Volume mapped folder to store ChromaDB files
│   └── chroma_db/           # The actual vector database files (Persistent)
│
└── tests/                   # Unit tests


5. Docker Compose Strategy

We will run ChromaDB as a separate service in Docker. This is "Client-Server" mode, which is much closer to production than running it inside the Python app process.

docker-compose.yml Preview:

version: '3.9'

services:
  # The FastAPI Backend
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - CHROMA_SERVER_HOST=chromadb
      - CHROMA_SERVER_PORT=8000
    depends_on:
      - chromadb
    volumes:
      - ./src:/app/src # Hot reload for coding

  # The Vector Database
  chromadb:
    image: chromadb/chroma:latest
    ports:
      - "8001:8000"
    volumes:
      - ./data/chroma_db:/chroma/chroma # Persistent storage


6. Why this structure?
"LangSmith Tracing": You can show students the LangSmith dashboard. They will see the Latency of the retrieval vs. the generation. 

Contextualization: By implementing the "History Aware" step, you teach them that LLMs have no memory unless you explicitly provide it.

Client/Server DB: Using Chroma as a separate Docker service teaches them about microservices communication, rather than just saving files to disk.