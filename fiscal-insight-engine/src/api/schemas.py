'''
Step 1 : These models define exactly what the API expects. Strict typing here saves hours of debugging later.
'''

# src/api/schemas.py
from pydantic import BaseModel, Field
from typing import Optional, List

# --- Request Models ---

class ChatRequest(BaseModel):
    question: str = Field(..., description="The user's question about the documents")
    session_id: str = Field(..., description="Unique ID for the chat session (for history)")

# --- Response Models ---

class IngestResponse(BaseModel):
    status: str
    filename: str
    chunks_created: int

class Source(BaseModel):
    page_content: str
    source: str
    page: Optional[int] = None

class ChatResponse(BaseModel):
    answer: str
    sources: List[Source]