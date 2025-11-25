'''
Step 3: The Application Entry Point (src/api/main.py)
This ties it all together. It configures CORS (so your frontend can talk to it) and includes the router.

'''

# src/api/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routes import router
import uvicorn
import os

app = FastAPI(
    title="Fiscal Insight Engine",
    description="RAG Pipeline for Financial Analysis",
    version="1.0.0"
)

# 1. CORS Configuration
# Essential for allowing a React/Next.js frontend to communicate with this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, set this to your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Include Routes
app.include_router(router, prefix="/api/v1")

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "fiscal-insight-engine"}

# 3. Development Server Runner
if __name__ == "__main__":
    uvicorn.run("src.api.main:app", host="0.0.0.0", port=8000, reload=True)