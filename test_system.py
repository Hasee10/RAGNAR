#!/usr/bin/env python3
"""
Test script for the RAG pipeline.

This script tests all components of the RAG system to ensure
everything is working correctly before running the main application.
"""

import sys
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from utils import console, create_sample_code_snippets
from retriever import create_retriever
from llm_interface import create_llm_interface


def test_utils():
    """Test utility functions."""
    console.print("[blue]Testing utility functions...[/blue]")
    
    try:
        # Test sample code snippet creation
        create_sample_code_snippets()
        console.print("[green]✓ Sample code snippets created successfully[/green]")
        return True
    except Exception as e:
        console.print(f"[red]✗ Utility test failed: {e}[/red]")
        return False


def test_retriever():
    """Test the document retriever."""
    console.print("[blue]Testing document retriever...[/blue]")
    
    try:
        # Create retriever
        retriever = create_retriever()
        
        # Test collection info
        info = retriever.get_collection_info()
        console.print(f"[green]✓ Retriever created successfully[/green]")
        console.print(f"[green]  Collection: {info.get('collection_name', 'Unknown')}[/green]")
        console.print(f"[green]  Documents: {info.get('document_count', 0)}[/green]")
        
        # Test document retrieval (even if no documents)
        docs = retriever.retrieve_documents("test query", top_k=1)
        console.print(f"[green]✓ Document retrieval test passed[/green]")
        
        return True
    except Exception as e:
        console.print(f"[red]✗ Retriever test failed: {e}[/red]")
        return False


def test_llm_interface():
    """Test the LLM interface."""
    console.print("[blue]Testing LLM interface...[/blue]")
    
    try:
        # Create LLM interface
        llm = create_llm_interface()
        
        # Test model info
        info = llm.get_model_info()
        console.print(f"[green]✓ LLM interface created successfully[/green]")
        console.print(f"[green]  Model: {info.get('model_name', 'Unknown')}[/green]")
        console.print(f"[green]  API Type: {info.get('api_type', 'Unknown')}[/green]")
        
        # Note: We don't test actual LLM connection here as it requires a running LLM
        console.print("[yellow]⚠ LLM connection test skipped (requires running LLM)[/yellow]")
        
        return True
    except Exception as e:
        console.print(f"[red]✗ LLM interface test failed: {e}[/red]")
        return False


def test_prompts():
    """Test prompt generation."""
    console.print("[blue]Testing prompt generation...[/blue]")
    
    try:
        from prompts import (
            project_overview_prompt,
            task_breakdown_prompt,
            code_generation_prompt,
            system_prompt
        )
        
        # Test prompt generation
        test_query = "Build me a simple calculator"
        overview_prompt = project_overview_prompt(test_query)
        breakdown_prompt = task_breakdown_prompt(test_query, "Test overview")
        code_prompt = code_generation_prompt(test_query, "Test overview", "Test breakdown", "Test Component")
        system_msg = system_prompt()
        
        # Check that prompts are generated
        assert len(overview_prompt) > 0, "Overview prompt is empty"
        assert len(breakdown_prompt) > 0, "Breakdown prompt is empty"
        assert len(code_prompt) > 0, "Code generation prompt is empty"
        assert len(system_msg) > 0, "System prompt is empty"
        
        console.print("[green]✓ All prompt templates generated successfully[/green]")
        return True
    except Exception as e:
        console.print(f"[red]✗ Prompt test failed: {e}[/red]")
        return False


def main():
    """Run all tests."""
    console.print("[bold cyan]🧪 RAG Pipeline System Test[/bold cyan]")
    console.print("=" * 50)
    
    tests = [
        ("Utility Functions", test_utils),
        ("Document Retriever", test_retriever),
        ("LLM Interface", test_llm_interface),
        ("Prompt Generation", test_prompts),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        console.print(f"\n[bold]{test_name}[/bold]")
        if test_func():
            passed += 1
        else:
            console.print(f"[red]Test failed: {test_name}[/red]")
    
    console.print("\n" + "=" * 50)
    console.print(f"[bold]Test Results: {passed}/{total} tests passed[/bold]")
    
    if passed == total:
        console.print("[bold green]🎉 All tests passed! System is ready to use.[/bold green]")
        console.print("\n[cyan]Next steps:[/cyan]")
        console.print("1. Set up a local LLM (Ollama or LM Studio)")
        console.print("2. Run: python app.py --interactive")
        console.print("3. Try: python app.py 'Build me a Python calculator'")
        return 0
    else:
        console.print("[bold red]❌ Some tests failed. Please check the errors above.[/bold red]")
        return 1


if __name__ == "__main__":
    sys.exit(main()) 