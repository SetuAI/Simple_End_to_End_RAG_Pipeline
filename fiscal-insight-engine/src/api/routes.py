'''
Step 2: The Routes (src/api/routes.py)

This is the controller logic.
a. POST /ingest: Receives a file, sends it to ingestion.py.
b. POST /chat: Receives a JSON question, calls the LangChain pipeline, and streams the response back token-by-token.

'''

# src/api/routes.py
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
import json

from src.api.schemas import ChatRequest, IngestResponse
from src.services.ingestion import ingest_file
from src.database.chroma import get_vector_store
from src.chains.retrieval import build_retrieval_chain

router = APIRouter()

@router.post("/ingest", response_model=IngestResponse)
async def ingest_document(file: UploadFile = File(...)):
    """
    Uploads a PDF, processes it, and stores it in ChromaDB.
    """
    try:
        result = await ingest_file(file)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat")
async def chat_with_doc(request: ChatRequest):
    """
    Streams the LLM's answer based on the uploaded documents.
    """
    # 1. Initialize Vector Store & Chain
    # In production, cache this so you don't rebuild the chain on every request
    vector_store = get_vector_store()
    rag_chain = build_retrieval_chain(vector_store)

    # 2. Define the Generator for Streaming
    async def generate():
        # Stream events from the chain
        # We look for two types of events:
        # - "context": The documents retrieved (so we can show sources)
        # - "answer": The actual text chunks from the LLM
        
        async for chunk in rag_chain.astream(
            {"input": request.question, "chat_history": []},
            config={"configurable": {"session_id": request.session_id}}
        ):
            # If the chunk contains the final answer text
            if "answer" in chunk:
                yield f"data: {json.dumps({'type': 'token', 'content': chunk['answer']})}\n\n"
            
            # If the chunk contains retrieved context (sources)
            if "context" in chunk:
                # We format sources just once
                sources = [
                    {
                        "source": doc.metadata.get("source_file", "unknown"),
                        "page_content": doc.page_content[:100] + "..." # Snippet
                    }
                    for doc in chunk["context"]
                ]
                yield f"data: {json.dumps({'type': 'sources', 'content': sources})}\n\n"

    # 3. Return the Stream
    return StreamingResponse(generate(), media_type="text/event-stream")