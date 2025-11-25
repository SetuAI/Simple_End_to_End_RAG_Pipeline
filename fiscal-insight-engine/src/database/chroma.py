'''
Phase 2: The Database Layer
Now that dependencies are installing, let's build the database connection. We need to tell our app how to talk to ChromaDB.

This file will handle:

Initializing the ChromaDB client.
Creating the vector collection.
Providing a helper to "get" the vector store.

This code does two things:

get_db_client: Connects to the Chroma server.
get_vector_store: Wraps that connection in LangChain's interface so our Agents can use it.
'''

import os
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from chromadb.config import Settings
import chromadb

def get_chroma_client():
    """
    Returns a raw HTTP client for ChromaDB.
    Used for admin tasks like listing collections or resetting.
    """
    return chromadb.HttpClient(
        host=os.getenv("CHROMA_SERVER_HOST", "localhost"),
        port=int(os.getenv("CHROMA_SERVER_PORT", "8000")),
        settings=Settings(allow_reset=True, anonymized_telemetry=False)
    )

def get_vector_store():
    """
    Returns the LangChain VectorStore interface.
    This is what the RAG chain uses to run .similarity_search()
    """
    # 1. Define the Embedding Function (The "Translator")
    # This turns text into numbers. Must match what was used during ingestion.
    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small",
        api_key=os.getenv("OPENAI_API_KEY")
    )

    # 2. Connect to the Chroma Client
    # We connect to the Docker service defined in docker-compose.yml
    client = get_chroma_client()

    # 3. Return the LangChain Wrapper
    vector_store = Chroma(
        client=client,
        collection_name="financial_docs",
        embedding_function=embeddings,
    )
    
    return vector_store