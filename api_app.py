#!/usr/bin/env python3
"""
FastAPI RAG Service
Provides REST API endpoints for the RAG system to integrate with other projects.
"""

import sys
import os
from typing import Optional, List, Dict, Any
from datetime import datetime
import time

# Add src to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

from src.rag_pipeline import RAGPipeline
from src.config import config

# Initialize FastAPI app
app = FastAPI(
    title="RAG Document Assistant API",
    description="REST API for RAG (Retrieval-Augmented Generation) document assistant",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware for cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global RAG pipeline instance
rag_pipeline: Optional[RAGPipeline] = None

# Pydantic models for request/response
class QueryRequest(BaseModel):
    query: str = Field(..., description="The question to ask the RAG system")
    temperature: Optional[float] = Field(0.0, ge=0.0, le=2.0, description="LLM temperature (0.0-2.0)")
    k_documents: Optional[int] = Field(3, ge=1, le=20, description="Number of documents to retrieve")
    return_context: Optional[bool] = Field(False, description="Whether to return retrieved context")
    response_detail: Optional[str] = Field("detailed", description="Response detail level: concise, detailed, comprehensive")

class QueryResponse(BaseModel):
    query: str
    response: str
    context_documents: Optional[List[str]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: str

class HealthResponse(BaseModel):
    status: str
    message: str
    timestamp: str
    rag_pipeline_loaded: bool

class ConfigResponse(BaseModel):
    weaviate_url: str
    weaviate_collection: str
    llm_model: str
    embedding_model: str
    chunk_size: int
    chunk_overlap: int
    retriever_k: int
    llm_temperature: float

@app.on_event("startup")
async def startup_event():
    """Initialize the RAG pipeline on startup."""
    global rag_pipeline
    try:
        rag_pipeline = RAGPipeline()
        print("✅ RAG Pipeline initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize RAG Pipeline: {str(e)}")
        rag_pipeline = None

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "RAG Document Assistant API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "config": "/config"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy" if rag_pipeline else "unhealthy",
        message="RAG API is running" if rag_pipeline else "RAG Pipeline not initialized",
        timestamp=datetime.now().isoformat(),
        rag_pipeline_loaded=rag_pipeline is not None
    )

@app.get("/config", response_model=ConfigResponse)
async def get_config():
    """Get current configuration."""
    return ConfigResponse(
        weaviate_url=config.WEAVIATE_URL,
        weaviate_collection=config.WEAVIATE_COLLECTION,
        llm_model=config.LLM_MODEL,
        embedding_model=config.EMBEDDING_MODEL,
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        retriever_k=config.RETRIEVER_K,
        llm_temperature=config.LLM_TEMPERATURE
    )

@app.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    """
    Query the RAG system with a question.
    
    This is the main endpoint for interacting with the RAG system.
    """
    if not rag_pipeline:
        raise HTTPException(
            status_code=503,
            detail="RAG Pipeline not initialized. Please check the health endpoint."
        )
    
    if not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty"
        )
    
    try:
        # Update configuration based on request
        if request.temperature is not None:
            config.LLM_TEMPERATURE = request.temperature
        if request.k_documents is not None:
            config.RETRIEVER_K = request.k_documents
        
        # Measure query time
        start_time = time.time()
        
        # Execute query
        if request.return_context:
            response, context_docs = rag_pipeline.query(request.query, return_context=True)
        else:
            response = rag_pipeline.query(request.query)
            context_docs = None
        
        query_time = time.time() - start_time
        
        # Prepare metadata
        metadata = {
            "query_time_seconds": round(query_time, 3),
            "response_length": len(response),
            "temperature": config.LLM_TEMPERATURE,
            "k_documents": config.RETRIEVER_K,
            "response_detail": request.response_detail
        }
        
        return QueryResponse(
            query=request.query,
            response=response,
            context_documents=context_docs,
            metadata=metadata,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )

@app.post("/query/simple")
async def simple_query(query: str):
    """
    Simple query endpoint that accepts just a string.
    Useful for quick integration with other systems.
    """
    if not rag_pipeline:
        raise HTTPException(
            status_code=503,
            detail="RAG Pipeline not initialized"
        )
    
    try:
        response = rag_pipeline.query(query)
        return {
            "query": query,
            "response": response,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )

@app.get("/stats")
async def get_stats():
    """Get API usage statistics."""
    return {
        "api_version": "1.0.0",
        "rag_pipeline_loaded": rag_pipeline is not None,
        "timestamp": datetime.now().isoformat(),
        "endpoints": [
            "GET / - API information",
            "GET /health - Health check",
            "GET /config - Current configuration",
            "POST /query - Main RAG query endpoint",
            "POST /query/simple - Simple query endpoint",
            "GET /stats - This endpoint",
            "GET /docs - API documentation"
        ]
    }

if __name__ == "__main__":
    uvicorn.run(
        "api_app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 