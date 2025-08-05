#!/usr/bin/env python3
"""
Startup script for the complete RAG Pipeline application.

This script starts both the FastAPI backend and the React frontend,
providing a complete full-stack application experience.
"""

import os
import sys
import subprocess
import time
import threading
from pathlib import Path

from utils import console


def check_dependencies():
    """Check if all required dependencies are installed."""
    console.print("[blue]Checking dependencies...[/blue]")
    
    # Check Python dependencies
    try:
        import fastapi
        import uvicorn
        console.print("[green]✓ FastAPI dependencies found[/green]")
    except ImportError:
        console.print("[red]✗ FastAPI dependencies missing. Run: pip install -r requirements.txt[/red]")
        return False
    
    # Check Node.js dependencies
    if not Path("node_modules").exists():
        console.print("[yellow]Node.js dependencies not found. Installing...[/yellow]")
        try:
            subprocess.run(["npm", "install"], check=True, capture_output=True)
            console.print("[green]✓ Node.js dependencies installed[/green]")
        except subprocess.CalledProcessError:
            console.print("[red]✗ Failed to install Node.js dependencies[/red]")
            return False
    else:
        console.print("[green]✓ Node.js dependencies found[/green]")
    
    return True


def start_backend():
    """Start the FastAPI backend server."""
    console.print("[blue]Starting FastAPI backend server...[/blue]")
    
    try:
        # Start the API server
        subprocess.run([
            sys.executable, "api_server.py"
        ], check=True)
    except subprocess.CalledProcessError as e:
        console.print(f"[red]Backend server failed to start: {e}[/red]")
    except KeyboardInterrupt:
        console.print("[yellow]Backend server stopped[/yellow]")


def start_frontend():
    """Start the React frontend development server."""
    console.print("[blue]Starting React frontend development server...[/blue]")
    
    try:
        # Start the frontend dev server
        subprocess.run([
            "npm", "run", "dev"
        ], check=True)
    except subprocess.CalledProcessError as e:
        console.print(f"[red]Frontend server failed to start: {e}[/red]")
    except KeyboardInterrupt:
        console.print("[yellow]Frontend server stopped[/yellow]")


def main():
    """Main startup function."""
    console.print("[bold cyan]🚀 Starting RAG Pipeline Full-Stack Application[/bold cyan]")
    console.print("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        console.print("[red]Dependency check failed. Please install missing dependencies.[/red]")
        return 1
    
    # Test the RAG pipeline
    console.print("[blue]Testing RAG pipeline components...[/blue]")
    try:
        result = subprocess.run([sys.executable, "test_system.py"], 
                              capture_output=True, text=True, check=True)
        console.print("[green]✓ RAG pipeline test passed[/green]")
    except subprocess.CalledProcessError:
        console.print("[red]✗ RAG pipeline test failed. Please check the system.[/red]")
        return 1
    
    console.print("\n[bold green]Starting servers...[/bold green]")
    console.print("[cyan]Backend API: http://localhost:8000[/cyan]")
    console.print("[cyan]Frontend App: http://localhost:3000[/cyan]")
    console.print("[cyan]API Docs: http://localhost:8000/docs[/cyan]")
    console.print("\n[yellow]Press Ctrl+C to stop all servers[/yellow]\n")
    
    # Start backend in a separate thread
    backend_thread = threading.Thread(target=start_backend, daemon=True)
    backend_thread.start()
    
    # Wait a moment for backend to start
    time.sleep(3)
    
    # Start frontend
    try:
        start_frontend()
    except KeyboardInterrupt:
        console.print("\n[yellow]Shutting down servers...[/yellow]")
    
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        console.print("\n[yellow]Application stopped by user[/yellow]")
        sys.exit(0) 