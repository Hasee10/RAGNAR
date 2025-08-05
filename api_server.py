#!/usr/bin/env python3
"""
FastAPI server for the RAG pipeline.

This server exposes the RAG pipeline as a web API that can be consumed
by the React frontend. It provides endpoints for chat, project generation,
and system status.
"""

import os
import json
import time
from typing import List, Dict, Any, Optional
from pathlib import Path

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from utils import console, create_sample_code_snippets, get_config
from retriever import create_retriever
from llm_interface import create_llm_interface, PromptManager


# Pydantic models for API requests/responses
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    timestamp: str
    success: bool
    error: Optional[str] = None

class ProjectRequest(BaseModel):
    description: str
    save_output: bool = True

class ProjectResponse(BaseModel):
    overview: str
    breakdown: str
    components: List[Dict[str, Any]]
    success: bool
    error: Optional[str] = None

class SystemStatus(BaseModel):
    retriever_ready: bool
    llm_ready: bool
    documents_count: int
    model_name: str
    api_type: str

class HealthResponse(BaseModel):
    status: str
    components: Dict[str, bool]
    timestamp: str


# Initialize FastAPI app
app = FastAPI(
    title="RAG Pipeline API",
    description="API for the Local RAG Pipeline with Educational Code Generation",
    version="1.0.0"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for RAG components
rag_pipeline = None
config = None


def initialize_rag_pipeline():
    """Initialize the RAG pipeline components."""
    global rag_pipeline, config
    
    try:
        console.print("[blue]Initializing RAG Pipeline for API server...[/blue]")
        
        # Load configuration
        config = get_config()
        
        # Create retriever
        retriever_config = config.get("retriever", {})
        retriever = create_retriever(
            persist_directory=config.get("storage", {}).get("persist_directory", "./chroma_db"),
            embedding_model=retriever_config.get("embedding_model", "all-MiniLM-L6-v2")
        )
        
        # Create LLM interface
        llm_config = config.get("llm", {})
        llm_interface = create_llm_interface(
            model_name=llm_config.get("model_name", "deepseek-coder:6.7b"),
            api_type=llm_config.get("api_type", "ollama"),
            base_url=llm_config.get("base_url", "http://localhost:11434")
        )
        
        # Create prompt manager
        prompt_manager = PromptManager(llm_interface)
        
        # Set up database with sample data
        retriever.load_and_index_directory("data/code_snippets")
        
        rag_pipeline = {
            "retriever": retriever,
            "llm_interface": llm_interface,
            "prompt_manager": prompt_manager,
            "config": config
        }
        
        console.print("[green]✓ RAG Pipeline initialized successfully for API server[/green]")
        return True
        
    except Exception as e:
        console.print(f"[red]Failed to initialize RAG pipeline: {e}[/red]")
        return False


@app.on_event("startup")
async def startup_event():
    """Initialize components on startup."""
    initialize_rag_pipeline()


@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "RAG Pipeline API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    components = {
        "retriever": rag_pipeline is not None and rag_pipeline["retriever"] is not None,
        "llm_interface": rag_pipeline is not None and rag_pipeline["llm_interface"] is not None,
        "prompt_manager": rag_pipeline is not None and rag_pipeline["prompt_manager"] is not None,
    }
    
    status = "healthy" if all(components.values()) else "degraded"
    
    return HealthResponse(
        status=status,
        components=components,
        timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
    )


@app.get("/status", response_model=SystemStatus)
async def get_system_status():
    """Get system status and component information."""
    if not rag_pipeline:
        raise HTTPException(status_code=503, detail="RAG pipeline not initialized")
    
    try:
        retriever = rag_pipeline["retriever"]
        llm_interface = rag_pipeline["llm_interface"]
        
        # Get collection info
        collection_info = retriever.get_collection_info()
        documents_count = collection_info.get("document_count", 0)
        
        # Get LLM info
        llm_info = llm_interface.get_model_info()
        
        return SystemStatus(
            retriever_ready=True,
            llm_ready=True,
            documents_count=documents_count,
            model_name=llm_info.get("model_name", "Unknown"),
            api_type=llm_info.get("api_type", "Unknown")
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting status: {str(e)}")


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Chat endpoint for general questions and conversation."""
    if not rag_pipeline:
        raise HTTPException(status_code=503, detail="RAG pipeline not initialized")
    
    try:
        retriever = rag_pipeline["retriever"]
        prompt_manager = rag_pipeline["prompt_manager"]
        
        # Retrieve relevant documents
        retrieved_docs = retriever.retrieve_documents(
            request.message, 
            top_k=config.get("retriever", {}).get("top_k", 3)
        )
        
        # Process with RAG
        result = prompt_manager.process_rag_request(
            request.message, 
            retrieved_docs, 
            save_output=False
        )
        
        if result["success"]:
            return ChatResponse(
                response=result["generated_response"],
                conversation_id=request.conversation_id or f"conv_{int(time.time())}",
                timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
                success=True
            )
        else:
            return ChatResponse(
                response="I apologize, but I encountered an error processing your request.",
                conversation_id=request.conversation_id or f"conv_{int(time.time())}",
                timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
                success=False,
                error=result.get("error", "Unknown error")
            )
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")


@app.post("/generate-project", response_model=ProjectResponse)
async def generate_project_endpoint(request: ProjectRequest):
    """Generate a complete project from description."""
    if not rag_pipeline:
        raise HTTPException(status_code=503, detail="RAG pipeline not initialized")
    
    try:
        from app import RAGPipeline
        
        # Create a temporary pipeline instance for project generation
        temp_pipeline = RAGPipeline(config)
        temp_pipeline.retriever = rag_pipeline["retriever"]
        temp_pipeline.llm_interface = rag_pipeline["llm_interface"]
        temp_pipeline.prompt_manager = rag_pipeline["prompt_manager"]
        
        # Generate project
        result = temp_pipeline.generate_project(
            request.description,
            save_output=request.save_output,
            explain=True
        )
        
        if result["success"]:
            return ProjectResponse(
                overview=result["overview"],
                breakdown=result["breakdown"],
                components=result["components"],
                success=True
            )
        else:
            return ProjectResponse(
                overview="",
                breakdown="",
                components=[],
                success=False,
                error=result.get("error", "Unknown error")
            )
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating project: {str(e)}")


@app.post("/test-llm")
async def test_llm_connection():
    """Test LLM connection."""
    if not rag_pipeline:
        raise HTTPException(status_code=503, detail="RAG pipeline not initialized")
    
    try:
        llm_interface = rag_pipeline["llm_interface"]
        success = llm_interface.test_connection()
        
        return {
            "success": success,
            "message": "LLM connection test completed",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error testing LLM: {str(e)}")


@app.post("/reset-database")
async def reset_database():
    """Reset the vector database and reload sample data."""
    if not rag_pipeline:
        raise HTTPException(status_code=503, detail="RAG pipeline not initialized")
    
    try:
        retriever = rag_pipeline["retriever"]
        
        # Reset collection
        retriever.reset_collection()
        
        # Create sample data
        create_sample_code_snippets()
        
        # Reload data
        retriever.load_and_index_directory("data/code_snippets")
        
        return {
            "success": True,
            "message": "Database reset and sample data reloaded",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error resetting database: {str(e)}")


# Serve static files for the frontend (if needed)
if os.path.exists("dist"):
    app.mount("/", StaticFiles(directory="dist", html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    
    # Initialize pipeline before starting server
    if initialize_rag_pipeline():
        console.print("[green]Starting API server...[/green]")
        uvicorn.run(
            "api_server:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    else:
        console.print("[red]Failed to initialize RAG pipeline. Server not started.[/red]") 