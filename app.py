#!/usr/bin/env python3
"""
Main application for the Local RAG Pipeline.

This is the entry point for the RAG system that provides a learning-centric
command-line interface. It orchestrates all the components (retriever, LLM,
prompts) to create a complete educational experience.

The application supports:
- Project generation with modular breakdown
- Interactive learning sessions
- Response saving and explanation modes
- Educational output formatting
"""

import sys
import argparse
import json
from typing import Dict, Any, List, Optional
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt, Confirm
from rich.layout import Layout

from utils import (
    console, 
    display_rag_response, 
    save_response_to_file, 
    create_sample_code_snippets,
    get_config
)
from retriever import create_retriever, DocumentRetriever
from llm_interface import create_llm_interface, LocalLLMInterface, PromptManager


class RAGPipeline:
    """
    Main RAG pipeline that orchestrates all components.
    
    This class brings together the retriever, LLM interface, and prompt manager
    to create a complete RAG system. It handles the workflow from user input
    to final response generation.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize the RAG pipeline.
        
        Args:
            config: Configuration dictionary (optional)
        """
        if config is None:
            config = get_config()
        
        self.config = config
        
        # Initialize components
        console.print("[blue]Initializing RAG Pipeline...[/blue]")
        
        # Create retriever
        retriever_config = config.get("retriever", {})
        self.retriever = create_retriever(
            persist_directory=config.get("storage", {}).get("persist_directory", "./chroma_db"),
            embedding_model=retriever_config.get("embedding_model", "all-MiniLM-L6-v2")
        )
        
        # Create LLM interface
        llm_config = config.get("llm", {})
        self.llm_interface = create_llm_interface(
            model_name=llm_config.get("model_name", "deepseek-coder:6.7b"),
            api_type=llm_config.get("api_type", "ollama"),
            base_url=llm_config.get("base_url", "http://localhost:11434")
        )
        
        # Create prompt manager
        self.prompt_manager = PromptManager(self.llm_interface)
        
        console.print("[green]✓ RAG Pipeline initialized successfully[/green]")
    
    def setup_database(self, snippets_directory: str = "data/code_snippets") -> None:
        """
        Set up the vector database with code snippets.
        
        Args:
            snippets_directory: Directory containing code snippets
        """
        console.print(f"[blue]Setting up vector database with snippets from: {snippets_directory}[/blue]")
        
        # Check if snippets directory exists and has content
        snippets_path = Path(snippets_directory)
        if not snippets_path.exists() or not any(snippets_path.iterdir()):
            console.print("[yellow]No code snippets found. Creating sample snippets...[/yellow]")
            create_sample_code_snippets()
        
        # Load and index documents
        self.retriever.load_and_index_directory(snippets_directory)
        
        # Display collection info
        info = self.retriever.get_collection_info()
        if info:
            console.print(f"[green]Database ready with {info.get('document_count', 0)} documents[/green]")
    
    def test_components(self) -> bool:
        """
        Test all pipeline components.
        
        Returns:
            True if all tests pass, False otherwise
        """
        console.print("[blue]Testing pipeline components...[/blue]")
        
        # Test retriever
        try:
            info = self.retriever.get_collection_info()
            console.print(f"[green]✓ Retriever: {info.get('document_count', 0)} documents available[/green]")
        except Exception as e:
            console.print(f"[red]✗ Retriever test failed: {e}[/red]")
            return False
        
        # Test LLM connection
        if not self.llm_interface.test_connection():
            console.print("[red]✗ LLM connection test failed[/red]")
            return False
        
        console.print("[green]✓ All components tested successfully[/green]")
        return True
    
    def generate_project(
        self, 
        user_query: str, 
        save_output: bool = True,
        explain: bool = False
    ) -> Dict[str, Any]:
        """
        Generate a complete project from user query.
        
        This method implements the full RAG pipeline:
        1. Generate project overview
        2. Break down into components
        3. Generate code for each component with RAG context
        
        Args:
            user_query: The user's project request
            save_output: Whether to save responses to files
            explain: Whether to include detailed explanations
            
        Returns:
            Complete project generation result
        """
        console.print(f"[blue]Starting project generation for: {user_query}[/blue]")
        
        # Step 1: Generate project overview
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Generating project overview...", total=None)
            
            overview_result = self.prompt_manager.generate_project_overview(user_query)
            
            if not overview_result["success"]:
                console.print(f"[red]Failed to generate project overview: {overview_result.get('error', 'Unknown error')}[/red]")
                return {"success": False, "error": "Project overview generation failed"}
            
            progress.update(task, description="Project overview generated ✓")
        
        # Display overview
        console.print("\n[bold cyan]📋 PROJECT OVERVIEW[/bold cyan]")
        console.print(Panel(overview_result["overview"], border_style="cyan"))
        
        # Step 2: Generate task breakdown
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Breaking down into components...", total=None)
            
            breakdown_result = self.prompt_manager.generate_task_breakdown(
                user_query, 
                overview_result["overview"]
            )
            
            if not breakdown_result["success"]:
                console.print(f"[red]Failed to generate task breakdown: {breakdown_result.get('error', 'Unknown error')}[/red]")
                return {"success": False, "error": "Task breakdown generation failed"}
            
            progress.update(task, description="Task breakdown generated ✓")
        
        # Display breakdown
        console.print("\n[bold green]🔧 TASK BREAKDOWN[/bold green]")
        console.print(Panel(breakdown_result["breakdown"], border_style="green"))
        
        # Step 3: Generate code for each component
        console.print("\n[bold magenta]💻 GENERATING COMPONENTS[/bold magenta]")
        
        # Extract component names from breakdown (simple heuristic)
        # In a real implementation, you might want to parse the breakdown more carefully
        component_names = self._extract_component_names(breakdown_result["breakdown"])
        
        if not component_names:
            component_names = ["Main Component"]  # Fallback
        
        components = []
        
        for i, component_name in enumerate(component_names, 1):
            console.print(f"\n[blue]Generating component {i}/{len(component_names)}: {component_name}[/blue]")
            
            # Retrieve relevant documents for this component
            retrieved_docs = self.retriever.retrieve_documents(
                f"{component_name} {user_query}",
                top_k=self.config.get("retriever", {}).get("top_k", 3)
            )
            
            # Generate code for the component
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task(f"Generating {component_name}...", total=None)
                
                component_result = self.prompt_manager.generate_component_code(
                    user_query,
                    overview_result["overview"],
                    breakdown_result["breakdown"],
                    component_name,
                    retrieved_docs
                )
                
                if component_result["success"]:
                    progress.update(task, description=f"{component_name} generated ✓")
                    
                    # Display component
                    console.print(f"\n[bold yellow]Component: {component_name}[/bold yellow]")
                    console.print(Panel(component_result["code"], border_style="yellow"))
                    
                    components.append(component_result)
                else:
                    progress.update(task, description=f"{component_name} failed ✗")
                    console.print(f"[red]Failed to generate {component_name}: {component_result.get('error', 'Unknown error')}[/red]")
        
        # Prepare final result
        result = {
            "success": True,
            "query": user_query,
            "overview": overview_result["overview"],
            "breakdown": breakdown_result["breakdown"],
            "components": components,
            "metadata": {
                "num_components": len(components),
                "total_documents_retrieved": sum(len(comp.get("retrieved_documents", [])) for comp in components),
                "llm_model": self.llm_interface.model_name,
                "embedding_model": self.retriever.embedding_model_name
            }
        }
        
        # Save result if requested
        if save_output:
            try:
                saved_path = save_response_to_file(result, "outputs")
                result["saved_to"] = saved_path
                console.print(f"\n[green]Project saved to: {saved_path}[/green]")
            except Exception as e:
                console.print(f"[yellow]Failed to save project: {e}[/yellow]")
        
        console.print(f"\n[bold green]✅ Project generation completed![/bold green]")
        console.print(f"[green]Generated {len(components)} components[/green]")
        
        return result
    
    def _extract_component_names(self, breakdown: str) -> List[str]:
        """
        Extract component names from the task breakdown.
        
        This is a simple heuristic that looks for common patterns
        in the breakdown text to identify component names.
        
        Args:
            breakdown: The task breakdown text
            
        Returns:
            List of component names
        """
        # Simple heuristic: look for lines that might be component names
        lines = breakdown.split('\n')
        components = []
        
        for line in lines:
            line = line.strip()
            # Look for patterns like "Component:", "Module:", "1.", "2.", etc.
            if any(keyword in line.lower() for keyword in ['component:', 'module:', 'class:', 'function:']):
                # Extract the name after the colon
                if ':' in line:
                    name = line.split(':', 1)[1].strip()
                    if name:
                        components.append(name)
            elif line.startswith(('1.', '2.', '3.', '4.', '5.')):
                # Extract the name after the number
                name = line.split('.', 1)[1].strip()
                if name and not name.startswith('**'):
                    components.append(name)
        
        return components[:5]  # Limit to 5 components
    
    def interactive_mode(self) -> None:
        """
        Run the RAG pipeline in interactive mode.
        
        This mode allows users to have a conversation with the system,
        asking questions and getting responses with educational explanations.
        """
        console.print("[bold cyan]🎓 Welcome to Interactive RAG Learning Mode![/bold cyan]")
        console.print("[cyan]Ask questions, request projects, or type 'help' for commands.[/cyan]")
        console.print("[cyan]Type 'quit' to exit.[/cyan]\n")
        
        while True:
            try:
                # Get user input
                user_input = Prompt.ask("\n[bold green]You[/bold green]")
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    console.print("[yellow]Goodbye! Happy learning! 👋[/yellow]")
                    break
                
                if user_input.lower() == 'help':
                    self._show_help()
                    continue
                
                if user_input.lower() == 'status':
                    self._show_status()
                    continue
                
                # Process the input
                if any(keyword in user_input.lower() for keyword in ['build', 'create', 'make', 'generate']):
                    # This looks like a project request
                    console.print("[blue]Detected project request. Starting project generation...[/blue]")
                    result = self.generate_project(user_input, save_output=True, explain=True)
                else:
                    # This looks like a question
                    console.print("[blue]Processing your question...[/blue]")
                    result = self._process_question(user_input)
                
                # Display result
                if result.get("success"):
                    console.print("[green]Response generated successfully![/green]")
                else:
                    console.print(f"[red]Error: {result.get('error', 'Unknown error')}[/red]")
                
            except KeyboardInterrupt:
                console.print("\n[yellow]Interrupted. Type 'quit' to exit.[/yellow]")
            except Exception as e:
                console.print(f"[red]Unexpected error: {e}[/red]")
    
    def _process_question(self, question: str) -> Dict[str, Any]:
        """
        Process a general question using RAG.
        
        Args:
            question: The user's question
            
        Returns:
            Response to the question
        """
        # Retrieve relevant documents
        retrieved_docs = self.retriever.retrieve_documents(question, top_k=3)
        
        # Process with RAG
        result = self.prompt_manager.process_rag_request(question, retrieved_docs, save_output=False)
        
        # Display the response
        if result["success"]:
            console.print("\n[bold magenta]🤖 Answer:[/bold magenta]")
            console.print(Panel(result["generated_response"], border_style="magenta"))
            
            if retrieved_docs:
                console.print("\n[bold green]📚 Sources:[/bold green]")
                for i, doc in enumerate(retrieved_docs, 1):
                    filename = doc.get('metadata', {}).get('filename', f'Document {i}')
                    similarity = doc.get('similarity_score', 0.0)
                    console.print(f"[green]{i}. {filename} (similarity: {similarity:.3f})[/green]")
        
        return result
    
    def _show_help(self) -> None:
        """Show help information for interactive mode."""
        help_text = """
[bold]Available Commands:[/bold]
• [green]help[/green] - Show this help message
• [green]status[/green] - Show system status
• [green]quit[/green] - Exit the application

[bold]Project Requests:[/bold]
Use words like "build", "create", "make", or "generate" to request projects:
• "Build me a Python calculator"
• "Create a web scraper"
• "Generate a data analysis script"

[bold]Questions:[/bold]
Ask any programming questions:
• "How do I use Python decorators?"
• "What's the difference between lists and tuples?"
• "Explain object-oriented programming"

[bold]Tips:[/bold]
• Be specific in your requests for better results
• The system uses retrieved code examples to provide context
• All responses are educational and include explanations
        """
        console.print(Panel(help_text, title="Help", border_style="blue"))
    
    def _show_status(self) -> None:
        """Show system status information."""
        # Get collection info
        collection_info = self.retriever.get_collection_info()
        
        # Get LLM info
        llm_info = self.llm_interface.get_model_info()
        
        status_table = Table(title="System Status")
        status_table.add_column("Component", style="cyan")
        status_table.add_column("Status", style="green")
        status_table.add_column("Details", style="white")
        
        # Retriever status
        doc_count = collection_info.get('document_count', 0)
        status_table.add_row("Vector Database", "✓ Ready", f"{doc_count} documents")
        
        # LLM status
        model_name = llm_info.get('model_name', 'Unknown')
        status_table.add_row("Language Model", "✓ Connected", model_name)
        
        # Embedding model
        embedding_model = collection_info.get('embedding_model', 'Unknown')
        status_table.add_row("Embedding Model", "✓ Loaded", embedding_model)
        
        console.print(status_table)


def main():
    """Main entry point for the application."""
    parser = argparse.ArgumentParser(
        description="Local RAG Pipeline for Educational Code Generation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python app.py "Build me a Python calculator"
  python app.py --interactive
  python app.py --test
  python app.py "Explain Python decorators" --save
        """
    )
    
    parser.add_argument(
        "query",
        nargs="?",
        help="Your project request or question"
    )
    
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode"
    )
    
    parser.add_argument(
        "--test", "-t",
        action="store_true",
        help="Test all components"
    )
    
    parser.add_argument(
        "--save", "-s",
        action="store_true",
        help="Save responses to files"
    )
    
    parser.add_argument(
        "--explain", "-e",
        action="store_true",
        help="Include detailed explanations"
    )
    
    parser.add_argument(
        "--config", "-c",
        type=str,
        help="Path to configuration file"
    )
    
    args = parser.parse_args()
    
    # Initialize the pipeline
    try:
        config = get_config()
        pipeline = RAGPipeline(config)
        
        # Set up the database
        pipeline.setup_database()
        
        # Test components if requested
        if args.test:
            if pipeline.test_components():
                console.print("[green]All tests passed![/green]")
                return 0
            else:
                console.print("[red]Some tests failed. Please check your setup.[/red]")
                return 1
        
        # Interactive mode
        if args.interactive:
            pipeline.interactive_mode()
            return 0
        
        # Single query mode
        if args.query:
            console.print(f"[blue]Processing: {args.query}[/blue]")
            
            if any(keyword in args.query.lower() for keyword in ['build', 'create', 'make', 'generate']):
                # Project generation
                result = pipeline.generate_project(args.query, save_output=args.save, explain=args.explain)
            else:
                # Question answering
                result = pipeline._process_question(args.query)
            
            if not result.get("success"):
                console.print(f"[red]Error: {result.get('error', 'Unknown error')}[/red]")
                return 1
            
            return 0
        
        # No arguments provided
        console.print("[yellow]No query provided. Use --help for usage information.[/yellow]")
        console.print("[yellow]Try: python app.py --interactive[/yellow]")
        return 0
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user.[/yellow]")
        return 0
    except Exception as e:
        console.print(f"[red]Unexpected error: {e}[/red]")
        return 1


if __name__ == "__main__":
    sys.exit(main()) 