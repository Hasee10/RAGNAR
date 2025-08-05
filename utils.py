"""
Utility functions for the RAG pipeline.

This module contains helper functions that support the main RAG components:
- File operations (saving, loading, formatting)
- Text processing and cleaning
- Output formatting and display
- Configuration management
"""

import os
import json
import yaml
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import markdown
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

# Initialize Rich console for beautiful output
console = Console()


def ensure_directory(path: str) -> Path:
    """
    Ensure a directory exists, creating it if necessary.
    
    Args:
        path: Directory path to ensure exists
        
    Returns:
        Path object for the directory
    """
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def save_response_to_file(response: Dict[str, Any], output_dir: str = "outputs") -> str:
    """
    Save a RAG response to a JSON file with timestamp.
    
    This function creates a structured output that includes:
    - The original query
    - Retrieved documents
    - Generated response
    - Timestamp and metadata
    
    Args:
        response: Dictionary containing the RAG response
        output_dir: Directory to save the output file
        
    Returns:
        Path to the saved file
    """
    # Ensure output directory exists
    output_path = ensure_directory(output_dir)
    
    # Create filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"rag_response_{timestamp}.json"
    filepath = output_path / filename
    
    # Add metadata to response
    response_with_metadata = {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "version": "1.0",
            "pipeline": "local_rag"
        },
        "response": response
    }
    
    # Save to file
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(response_with_metadata, f, indent=2, ensure_ascii=False)
    
    return str(filepath)


def load_code_snippets_from_directory(directory: str) -> List[Dict[str, str]]:
    """
    Load all code snippets from a directory.
    
    This function scans a directory for .txt and .md files and loads them
    as code snippets for the RAG system. Each file becomes a document
    in the vector database.
    
    Args:
        directory: Path to directory containing code snippets
        
    Returns:
        List of dictionaries with 'content' and 'metadata' keys
    """
    snippets = []
    directory_path = Path(directory)
    
    if not directory_path.exists():
        console.print(f"[yellow]Warning: Directory {directory} does not exist. Creating it.[/yellow]")
        ensure_directory(directory)
        return snippets
    
    # Supported file extensions
    extensions = {'.txt', '.md', '.py', '.js', '.java', '.cpp', '.c'}
    
    for file_path in directory_path.rglob('*'):
        if file_path.suffix.lower() in extensions:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Create snippet metadata
                snippet = {
                    'content': content,
                    'metadata': {
                        'filename': file_path.name,
                        'filepath': str(file_path),
                        'extension': file_path.suffix,
                        'size': len(content),
                        'language': file_path.suffix[1:] if file_path.suffix else 'text'
                    }
                }
                snippets.append(snippet)
                
            except Exception as e:
                console.print(f"[red]Error reading {file_path}: {e}[/red]")
    
    console.print(f"[green]Loaded {len(snippets)} code snippets from {directory}[/green]")
    return snippets


def format_text_for_display(text: str, max_length: int = 1000) -> str:
    """
    Format text for display, truncating if necessary.
    
    Args:
        text: Text to format
        max_length: Maximum length before truncation
        
    Returns:
        Formatted text
    """
    if len(text) <= max_length:
        return text
    
    # Truncate and add ellipsis
    truncated = text[:max_length-3] + "..."
    return truncated


def display_rag_response(response: Dict[str, Any], explain: bool = False) -> None:
    """
    Display a RAG response in a formatted way using Rich.
    
    This function creates a beautiful, structured display of the RAG response
    including the query, retrieved documents, and generated response.
    
    Args:
        response: Dictionary containing the RAG response
        explain: Whether to show detailed explanations
    """
    # Display the query
    query_text = Text("🔍 Query:", style="bold blue")
    query_content = Text(response.get('query', 'No query found'), style="white")
    console.print(Panel(query_content, title=query_text, border_style="blue"))
    
    # Display retrieved documents
    if 'retrieved_documents' in response:
        docs_text = Text("📚 Retrieved Documents:", style="bold green")
        docs_panel = []
        
        for i, doc in enumerate(response['retrieved_documents'], 1):
            doc_content = f"[{i}] {doc.get('metadata', {}).get('filename', 'Unknown')}\n"
            doc_content += format_text_for_display(doc.get('content', ''), 300)
            docs_panel.append(doc_content)
        
        console.print(Panel("\n\n".join(docs_panel), title=docs_text, border_style="green"))
    
    # Display the generated response
    if 'generated_response' in response:
        response_text = Text("🤖 Generated Response:", style="bold magenta")
        response_content = Text(response['generated_response'], style="white")
        console.print(Panel(response_content, title=response_text, border_style="magenta"))
    
    # Display explanation if requested
    if explain and 'explanation' in response:
        explanation_text = Text("🧠 Reasoning:", style="bold yellow")
        explanation_content = Text(response['explanation'], style="white")
        console.print(Panel(explanation_content, title=explanation_text, border_style="yellow"))


def clean_text_for_embedding(text: str) -> str:
    """
    Clean text for embedding generation.
    
    This function removes unnecessary whitespace, normalizes text,
    and prepares it for optimal embedding generation.
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text ready for embedding
    """
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Remove special characters that might interfere with embeddings
    # Keep alphanumeric, spaces, and common punctuation
    import re
    text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\{\}]', '', text)
    
    return text.strip()


def create_sample_code_snippets() -> None:
    """
    Create sample code snippets for demonstration purposes.
    
    This function creates a set of sample code snippets that demonstrate
    different programming concepts and patterns. These are useful for
    testing the RAG system and understanding how it works.
    """
    sample_snippets = {
        "python_basics.txt": """
# Python Basics - Variables and Data Types
name = "Alice"
age = 30
height = 1.75
is_student = True

# Lists and dictionaries
fruits = ["apple", "banana", "orange"]
person = {"name": "Bob", "age": 25}

# Basic operations
result = 10 + 5
message = f"Hello, {name}!"
        """,
        
        "python_functions.txt": """
# Python Functions
def greet(name):
    \"\"\"Simple greeting function\"\"\"
    return f"Hello, {name}!"

def calculate_area(length, width):
    \"\"\"Calculate area of rectangle\"\"\"
    return length * width

# Function with default parameters
def create_user(name, age=18, city="Unknown"):
    return {"name": name, "age": age, "city": city}

# Lambda functions
square = lambda x: x ** 2
        """,
        
        "python_classes.txt": """
# Python Classes and Objects
class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age
    
    def greet(self):
        return f"Hello, I'm {self.name}"
    
    def have_birthday(self):
        self.age += 1
        return f"Now I'm {self.age} years old"

# Inheritance
class Student(Person):
    def __init__(self, name, age, student_id):
        super().__init__(name, age)
        self.student_id = student_id
    
    def study(self):
        return f"{self.name} is studying"
        """,
        
        "python_file_handling.txt": """
# Python File Handling
# Reading files
with open('file.txt', 'r') as file:
    content = file.read()

# Writing files
with open('output.txt', 'w') as file:
    file.write("Hello, World!")

# Reading line by line
with open('data.txt', 'r') as file:
    for line in file:
        print(line.strip())

# Working with CSV
import csv
with open('data.csv', 'r') as file:
    reader = csv.DictReader(file)
    for row in reader:
        print(row)
        """,
        
        "python_web_basics.txt": """
# Python Web Development Basics
# Using Flask
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/')
def home():
    return "Hello, World!"

@app.route('/api/users', methods=['GET'])
def get_users():
    users = [{"name": "Alice"}, {"name": "Bob"}]
    return jsonify(users)

@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    return jsonify({"message": "User created", "data": data})

if __name__ == '__main__':
    app.run(debug=True)
        """
    }
    
    # Create the data/code_snippets directory
    snippets_dir = ensure_directory("data/code_snippets")
    
    # Write sample snippets
    for filename, content in sample_snippets.items():
        filepath = snippets_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content.strip())
    
    console.print(f"[green]Created {len(sample_snippets)} sample code snippets in data/code_snippets/[/green]")


def get_config() -> Dict[str, Any]:
    """
    Load configuration from config file or return defaults.
    
    Returns:
        Configuration dictionary
    """
    config_file = Path("config.yaml")
    
    if config_file.exists():
        with open(config_file, 'r') as f:
            return yaml.safe_load(f)
    
    # Default configuration
    default_config = {
        "retriever": {
            "top_k": 3,
            "similarity_threshold": 0.7,
            "embedding_model": "all-MiniLM-L6-v2"
        },
        "llm": {
            "model_name": "local_llm",
            "max_tokens": 1000,
            "temperature": 0.7
        },
        "storage": {
            "vector_db": "chroma",
            "persist_directory": "./chroma_db"
        },
        "output": {
            "save_responses": True,
            "output_directory": "./outputs"
        }
    }
    
    # Save default config
    with open(config_file, 'w') as f:
        yaml.dump(default_config, f, default_flow_style=False)
    
    return default_config 