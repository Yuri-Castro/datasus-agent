"""
FastAPI server for the DATASUS RAG system.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

from config import settings
from agent import DATASUSAgent
from ingestion import DataIngestion


app = FastAPI(
    title="DATASUS RAG API",
    description="API for querying DATASUS data using RAG and LangChain",
    version="1.0.0"
)

# CORS middleware for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global agent instance
agent: Optional[DATASUSAgent] = None


class QueryRequest(BaseModel):
    """Request model for queries."""
    message: str
    conversationId: Optional[str] = None


class QueryResponse(BaseModel):
    """Response model for queries."""
    id: str
    role: str = "assistant"
    content: str
    sources: List[str]
    createdAt: str


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    knowledge_base_documents: int


class IngestRequest(BaseModel):
    """Request model for ingestion."""
    text: str
    metadata: Optional[dict] = None


@app.on_event("startup")
async def startup_event():
    """Initialize the agent on startup."""
    global agent
    try:
        settings.validate()
        agent = DATASUSAgent()
        
        # Initialize knowledge base with sample documents
        if agent.get_knowledge_count() == 0:
            print("Initializing knowledge base with sample documents...")
            ingestion = DataIngestion()
            sample_docs = ingestion.create_sample_documents()
            agent.add_knowledge(sample_docs)
            print(f"Added {len(sample_docs)} documents to knowledge base")
        else:
            print(f"Knowledge base already contains {agent.get_knowledge_count()} documents")
            
    except Exception as e:
        print(f"Error initializing agent: {e}")
        raise


@app.get("/", response_model=dict)
async def root():
    """Root endpoint."""
    return {
        "message": "DATASUS RAG API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "query": "/api/chat (POST)",
            "ingest": "/api/ingest (POST)",
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    return HealthResponse(
        status="healthy",
        knowledge_base_documents=agent.get_knowledge_count()
    )


@app.post("/api/chat", response_model=QueryResponse)
async def chat(request: QueryRequest):
    """
    Chat endpoint compatible with Next.js frontend.
    
    Processes user queries and returns answers using RAG.
    """
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    if not request.message:
        raise HTTPException(status_code=400, detail="Message is required")
    
    try:
        # Query the agent
        result = agent.query(request.message)
        
        # Format response
        from datetime import datetime
        response = QueryResponse(
            id=f"{datetime.now().timestamp()}-{hash(request.message) % 10000}",
            role="assistant",
            content=result["answer"],
            sources=result.get("sources", ["Base de Conhecimento DATASUS"]),
            createdAt=datetime.now().isoformat()
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@app.post("/api/ingest")
async def ingest(request: IngestRequest):
    """
    Ingest new documents into the knowledge base.
    
    This endpoint allows adding new documentation or data to the RAG system.
    """
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    if not request.text:
        raise HTTPException(status_code=400, detail="Text is required")
    
    try:
        ingestion = DataIngestion()
        documents = ingestion.load_from_text(request.text, request.metadata)
        count = agent.add_knowledge(documents)
        
        return {
            "status": "success",
            "documents_added": count,
            "total_documents": agent.get_knowledge_count()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error ingesting documents: {str(e)}")


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
