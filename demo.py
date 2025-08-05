#!/usr/bin/env python3
"""
Demonstration script for the RAG pipeline.

This script demonstrates how the RAG system works by showing:
1. How documents are retrieved from the vector database
2. How prompts are generated with context
3. How the system would integrate with an LLM

This demo works without requiring a local LLM to be running.
"""

import sys
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from utils import console, create_sample_code_snippets
from retriever import create_retriever
from prompts import (
    project_overview_prompt,
    task_breakdown_prompt,
    code_generation_prompt
)


def demo_retrieval():
    """Demonstrate document retrieval."""
    console.print("[bold cyan]🔍 Document Retrieval Demo[/bold cyan]")
    console.print("=" * 50)
    
    # Create retriever and load sample data
    retriever = create_retriever()
    create_sample_code_snippets()
    retriever.load_and_index_directory("data/code_snippets")
    
    # Test queries
    test_queries = [
        "How do I create a Python function?",
        "What is object-oriented programming?",
        "How do I handle files in Python?",
        "Build me a web application"
    ]
    
    for query in test_queries:
        console.print(f"\n[bold blue]Query: {query}[/bold blue]")
        
        # Retrieve documents
        documents = retriever.retrieve_documents(query, top_k=2)
        
        if documents:
            console.print(f"[green]Found {len(documents)} relevant documents:[/green]")
            for i, doc in enumerate(documents, 1):
                filename = doc['metadata']['filename']
                similarity = doc['similarity_score']
                content_preview = doc['content'][:100] + "..."
                
                console.print(f"  {i}. {filename} (similarity: {similarity:.3f})")
                console.print(f"     Preview: {content_preview}")
        else:
            console.print("[yellow]No relevant documents found[/yellow]")


def demo_prompt_generation():
    """Demonstrate prompt generation with context."""
    console.print("\n[bold cyan]📝 Prompt Generation Demo[/bold cyan]")
    console.print("=" * 50)
    
    # Create retriever and get some documents
    retriever = create_retriever()
    documents = retriever.retrieve_documents("Python functions and classes", top_k=2)
    
    # Demo project overview prompt
    console.print("\n[bold green]1. Project Overview Prompt[/bold green]")
    user_query = "Build me a Python calculator"
    overview_prompt = project_overview_prompt(user_query)
    console.print(f"User Query: {user_query}")
    console.print(f"Generated Prompt Length: {len(overview_prompt)} characters")
    console.print("Preview:")
    console.print(overview_prompt[:300] + "...")
    
    # Demo task breakdown prompt
    console.print("\n[bold green]2. Task Breakdown Prompt[/bold green]")
    project_overview = "A simple calculator that can perform basic arithmetic operations"
    breakdown_prompt = task_breakdown_prompt(user_query, project_overview)
    console.print(f"Generated Prompt Length: {len(breakdown_prompt)} characters")
    console.print("Preview:")
    console.print(breakdown_prompt[:300] + "...")
    
    # Demo code generation prompt with context
    console.print("\n[bold green]3. Code Generation Prompt (with RAG context)[/bold green]")
    component_name = "Calculator Class"
    code_prompt = code_generation_prompt(
        user_query, 
        project_overview, 
        "Break down into Calculator class and main function", 
        component_name,
        documents
    )
    console.print(f"Generated Prompt Length: {len(code_prompt)} characters")
    console.print("Preview:")
    console.print(code_prompt[:400] + "...")


def demo_rag_workflow():
    """Demonstrate the complete RAG workflow."""
    console.print("\n[bold cyan]🔄 Complete RAG Workflow Demo[/bold cyan]")
    console.print("=" * 50)
    
    # Simulate a complete RAG workflow
    user_query = "Create a Python web scraper"
    
    console.print(f"[bold blue]User Query: {user_query}[/bold blue]")
    
    # Step 1: Retrieve relevant documents
    console.print("\n[bold green]Step 1: Document Retrieval[/bold green]")
    retriever = create_retriever()
    documents = retriever.retrieve_documents(user_query, top_k=3)
    
    console.print(f"Retrieved {len(documents)} relevant documents:")
    for i, doc in enumerate(documents, 1):
        filename = doc['metadata']['filename']
        similarity = doc['similarity_score']
        console.print(f"  {i}. {filename} (similarity: {similarity:.3f})")
    
    # Step 2: Generate project overview
    console.print("\n[bold green]Step 2: Project Overview Generation[/bold green]")
    overview_prompt = project_overview_prompt(user_query)
    console.print("Generated overview prompt (would be sent to LLM)")
    console.print(f"Prompt length: {len(overview_prompt)} characters")
    
    # Step 3: Generate task breakdown
    console.print("\n[bold green]Step 3: Task Breakdown Generation[/bold green]")
    mock_overview = "A web scraper that can extract data from websites"
    breakdown_prompt = task_breakdown_prompt(user_query, mock_overview)
    console.print("Generated breakdown prompt (would be sent to LLM)")
    console.print(f"Prompt length: {len(breakdown_prompt)} characters")
    
    # Step 4: Generate code with RAG context
    console.print("\n[bold green]Step 4: Code Generation with RAG Context[/bold green]")
    component_name = "Web Scraper"
    code_prompt = code_generation_prompt(
        user_query,
        mock_overview,
        "Break down into scraper class and main function",
        component_name,
        documents
    )
    console.print("Generated code prompt with retrieved context:")
    console.print(f"Prompt length: {len(code_prompt)} characters")
    console.print("Context includes:")
    for i, doc in enumerate(documents, 1):
        filename = doc['metadata']['filename']
        console.print(f"  - {filename}")
    
    console.print("\n[bold green]✅ RAG Workflow Complete![/bold green]")
    console.print("The system would now send these prompts to the LLM to generate responses.")


def main():
    """Run the demonstration."""
    console.print("[bold cyan]🎓 RAG Pipeline Demonstration[/bold cyan]")
    console.print("This demo shows how the RAG system works without requiring a local LLM.")
    console.print("=" * 60)
    
    try:
        # Run demonstrations
        demo_retrieval()
        demo_prompt_generation()
        demo_rag_workflow()
        
        console.print("\n" + "=" * 60)
        console.print("[bold green]🎉 Demonstration completed successfully![/bold green]")
        console.print("\n[cyan]What you learned:[/cyan]")
        console.print("• How documents are retrieved based on semantic similarity")
        console.print("• How prompts are generated with retrieved context")
        console.print("• How the complete RAG workflow operates")
        console.print("\n[cyan]Next steps:[/cyan]")
        console.print("1. Set up a local LLM (Ollama or LM Studio)")
        console.print("2. Run: python app.py --interactive")
        console.print("3. Experience the full RAG pipeline in action!")
        
    except Exception as e:
        console.print(f"[red]Demo failed: {e}[/red]")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main()) 