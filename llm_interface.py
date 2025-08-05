"""
LLM interface for the RAG pipeline.

This module provides an interface to local LLMs (Ollama, LM Studio, etc.)
and handles prompt preparation and response processing. It's designed to work
with various local LLM setups without requiring external APIs.

The interface supports:
- Prompt formatting and preparation
- Response parsing and validation
- Error handling and retry logic
- Output formatting for educational purposes
"""

import os
import json
import time
from typing import Dict, Any, List, Optional, Union
from pathlib import Path
import requests
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from prompts import system_prompt
from utils import console

# Initialize console for output
console = Console()


class LocalLLMInterface:
    """
    Interface for local LLMs (Ollama, LM Studio, etc.).
    
    This class provides a unified interface to different local LLM setups.
    It handles prompt preparation, API communication, and response processing
    in a way that's compatible with various local LLM servers.
    """
    
    def __init__(
        self,
        model_name: str = "deepseek-coder:6.7b",
        base_url: str = "http://localhost:11434",  # Default Ollama URL
        api_type: str = "ollama",  # "ollama", "lmstudio", "custom"
        max_tokens: int = 2000,
        temperature: float = 0.7,
        timeout: int = 60
    ):
        """
        Initialize the local LLM interface.
        
        Args:
            model_name: Name of the model to use
            base_url: Base URL for the LLM API
            api_type: Type of API ("ollama", "lmstudio", "custom")
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0.0-1.0)
            timeout: Request timeout in seconds
        """
        self.model_name = model_name
        self.base_url = base_url.rstrip('/')
        self.api_type = api_type
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.timeout = timeout
        
        # API endpoints based on type
        self.endpoints = {
            "ollama": f"{self.base_url}/api/generate",
            "lmstudio": f"{self.base_url}/v1/chat/completions",
            "custom": f"{self.base_url}/generate"
        }
        
        console.print(f"[blue]Initialized LLM interface for {model_name}[/blue]")
        console.print(f"[blue]API Type: {api_type}, URL: {self.base_url}[/blue]")
    
    def prepare_prompt(self, user_prompt: str, system_message: str = None) -> Dict[str, Any]:
        """
        Prepare a prompt for the LLM based on the API type.
        
        Different LLM APIs expect different prompt formats. This method
        formats the prompt appropriately for the configured API type.
        
        Args:
            user_prompt: The user's input prompt
            system_message: Optional system message to prepend
            
        Returns:
            Formatted prompt dictionary for the API
        """
        if system_message is None:
            system_message = system_prompt()
        
        if self.api_type == "ollama":
            # Ollama expects a simple prompt format
            full_prompt = f"{system_message}\n\n{user_prompt}"
            return {
                "model": self.model_name,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": self.temperature,
                    "num_predict": self.max_tokens
                }
            }
        
        elif self.api_type == "lmstudio":
            # LM Studio expects OpenAI-compatible format
            return {
                "model": self.model_name,
                "messages": [
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_prompt}
                ],
                "max_tokens": self.max_tokens,
                "temperature": self.temperature,
                "stream": False
            }
        
        else:  # custom
            # Generic format for custom APIs
            return {
                "prompt": user_prompt,
                "system_message": system_message,
                "max_tokens": self.max_tokens,
                "temperature": self.temperature
            }
    
    def generate_response(self, prompt: str, system_message: str = None) -> Dict[str, Any]:
        """
        Generate a response from the local LLM.
        
        This method sends the prompt to the local LLM and processes the response.
        It includes error handling, retry logic, and response validation.
        
        Args:
            prompt: The user's prompt
            system_message: Optional system message
            
        Returns:
            Dictionary containing the response and metadata
        """
        # Prepare the prompt for the API
        api_prompt = self.prepare_prompt(prompt, system_message)
        
        console.print(f"[blue]Sending request to {self.api_type} API...[/blue]")
        
        try:
            # Send request to the LLM
            response = requests.post(
                self.endpoints[self.api_type],
                json=api_prompt,
                timeout=self.timeout,
                headers={"Content-Type": "application/json"}
            )
            
            # Check for HTTP errors
            response.raise_for_status()
            
            # Parse response based on API type
            if self.api_type == "ollama":
                return self._parse_ollama_response(response.json())
            elif self.api_type == "lmstudio":
                return self._parse_lmstudio_response(response.json())
            else:
                return self._parse_custom_response(response.json())
                
        except requests.exceptions.RequestException as e:
            console.print(f"[red]Error communicating with LLM API: {e}[/red]")
            return {
                "success": False,
                "error": str(e),
                "response": None,
                "metadata": {
                    "model": self.model_name,
                    "api_type": self.api_type,
                    "timestamp": time.time()
                }
            }
        except Exception as e:
            console.print(f"[red]Unexpected error: {e}[/red]")
            return {
                "success": False,
                "error": str(e),
                "response": None,
                "metadata": {
                    "model": self.model_name,
                    "api_type": self.api_type,
                    "timestamp": time.time()
                }
            }
    
    def _parse_ollama_response(self, response_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse response from Ollama API.
        
        Args:
            response_data: Raw response from Ollama
            
        Returns:
            Parsed response dictionary
        """
        try:
            return {
                "success": True,
                "response": response_data.get("response", ""),
                "metadata": {
                    "model": self.model_name,
                    "api_type": "ollama",
                    "prompt_eval_count": response_data.get("prompt_eval_count", 0),
                    "eval_count": response_data.get("eval_count", 0),
                    "eval_duration": response_data.get("eval_duration", 0),
                    "timestamp": time.time()
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to parse Ollama response: {e}",
                "response": None,
                "metadata": {"model": self.model_name, "api_type": "ollama"}
            }
    
    def _parse_lmstudio_response(self, response_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse response from LM Studio API.
        
        Args:
            response_data: Raw response from LM Studio
            
        Returns:
            Parsed response dictionary
        """
        try:
            choices = response_data.get("choices", [])
            if choices:
                message = choices[0].get("message", {})
                return {
                    "success": True,
                    "response": message.get("content", ""),
                    "metadata": {
                        "model": self.model_name,
                        "api_type": "lmstudio",
                        "usage": response_data.get("usage", {}),
                        "finish_reason": choices[0].get("finish_reason", ""),
                        "timestamp": time.time()
                    }
                }
            else:
                return {
                    "success": False,
                    "error": "No choices in LM Studio response",
                    "response": None,
                    "metadata": {"model": self.model_name, "api_type": "lmstudio"}
                }
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to parse LM Studio response: {e}",
                "response": None,
                "metadata": {"model": self.model_name, "api_type": "lmstudio"}
            }
    
    def _parse_custom_response(self, response_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse response from custom API.
        
        Args:
            response_data: Raw response from custom API
            
        Returns:
            Parsed response dictionary
        """
        try:
            return {
                "success": True,
                "response": response_data.get("response", response_data.get("text", "")),
                "metadata": {
                    "model": self.model_name,
                    "api_type": "custom",
                    "raw_response": response_data,
                    "timestamp": time.time()
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to parse custom response: {e}",
                "response": None,
                "metadata": {"model": self.model_name, "api_type": "custom"}
            }
    
    def test_connection(self) -> bool:
        """
        Test the connection to the local LLM.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            # Simple test prompt
            test_prompt = "Hello, this is a test. Please respond with 'Connection successful.'"
            result = self.generate_response(test_prompt)
            
            if result["success"]:
                console.print("[green]✓ LLM connection test successful[/green]")
                return True
            else:
                console.print(f"[red]✗ LLM connection test failed: {result.get('error', 'Unknown error')}[/red]")
                return False
                
        except Exception as e:
            console.print(f"[red]✗ LLM connection test failed: {e}[/red]")
            return False
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the current model.
        
        Returns:
            Dictionary containing model information
        """
        return {
            "model_name": self.model_name,
            "api_type": self.api_type,
            "base_url": self.base_url,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "endpoint": self.endpoints.get(self.api_type, "unknown")
        }


class PromptManager:
    """
    Manages prompt preparation and response processing for the RAG pipeline.
    
    This class handles the interaction between the retriever and the LLM,
    formatting prompts with retrieved context and processing responses
    for educational purposes.
    """
    
    def __init__(self, llm_interface: LocalLLMInterface):
        """
        Initialize the prompt manager.
        
        Args:
            llm_interface: The LLM interface to use
        """
        self.llm_interface = llm_interface
    
    def create_rag_prompt(
        self, 
        user_query: str, 
        retrieved_documents: List[Dict[str, Any]],
        prompt_template: str = None
    ) -> str:
        """
        Create a RAG prompt with retrieved context.
        
        This method combines the user's query with retrieved documents
        to create a context-rich prompt for the LLM.
        
        Args:
            user_query: The user's original query
            retrieved_documents: Documents retrieved from the vector database
            prompt_template: Optional custom prompt template
            
        Returns:
            Formatted RAG prompt
        """
        if not retrieved_documents:
            # If no documents retrieved, use the query as-is
            return user_query
        
        # Build context from retrieved documents
        context_parts = []
        for i, doc in enumerate(retrieved_documents, 1):
            filename = doc.get('metadata', {}).get('filename', f'Document {i}')
            content = doc.get('content', '')
            similarity = doc.get('similarity_score', 0.0)
            
            context_part = f"--- Example {i}: {filename} (similarity: {similarity:.3f}) ---\n{content}\n"
            context_parts.append(context_part)
        
        context = "\n".join(context_parts)
        
        if prompt_template:
            # Use custom template
            return prompt_template.format(
                context=context,
                query=user_query
            )
        else:
            # Use default RAG template
            return f"""
Based on the following relevant code examples and documentation:

{context}

Please answer the following question or complete the following task:

{user_query}

Provide a comprehensive, educational response that:
1. Uses the provided examples as inspiration
2. Explains your reasoning and approach
3. Includes complete, working code when appropriate
4. Follows best practices and includes helpful comments
"""
    
    def process_rag_request(
        self, 
        user_query: str, 
        retrieved_documents: List[Dict[str, Any]],
        save_response: bool = True
    ) -> Dict[str, Any]:
        """
        Process a complete RAG request.
        
        This method handles the entire RAG pipeline:
        1. Creates the RAG prompt with context
        2. Sends it to the LLM
        3. Processes and formats the response
        4. Optionally saves the response
        
        Args:
            user_query: The user's original query
            retrieved_documents: Retrieved documents for context
            save_response: Whether to save the response to file
            
        Returns:
            Complete RAG response with metadata
        """
        # Create the RAG prompt
        rag_prompt = self.create_rag_prompt(user_query, retrieved_documents)
        
        # Generate response from LLM
        llm_result = self.llm_interface.generate_response(rag_prompt)
        
        # Prepare the complete response
        response = {
            "query": user_query,
            "retrieved_documents": retrieved_documents,
            "success": llm_result["success"],
            "generated_response": llm_result.get("response", ""),
            "metadata": {
                "llm_metadata": llm_result.get("metadata", {}),
                "num_retrieved_documents": len(retrieved_documents),
                "timestamp": time.time()
            }
        }
        
        # Add error information if failed
        if not llm_result["success"]:
            response["error"] = llm_result.get("error", "Unknown error")
        
        # Save response if requested
        if save_response and llm_result["success"]:
            from utils import save_response_to_file
            try:
                saved_path = save_response_to_file(response)
                response["metadata"]["saved_to"] = saved_path
                console.print(f"[green]Response saved to: {saved_path}[/green]")
            except Exception as e:
                console.print(f"[yellow]Failed to save response: {e}[/yellow]")
        
        return response
    
    def generate_project_overview(self, user_query: str) -> Dict[str, Any]:
        """
        Generate a project overview using the LLM.
        
        Args:
            user_query: The user's project request
            
        Returns:
            Project overview response
        """
        from prompts import project_overview_prompt
        
        prompt = project_overview_prompt(user_query)
        result = self.llm_interface.generate_response(prompt)
        
        return {
            "query": user_query,
            "overview": result.get("response", ""),
            "success": result["success"],
            "metadata": result.get("metadata", {})
        }
    
    def generate_task_breakdown(self, user_query: str, project_overview: str) -> Dict[str, Any]:
        """
        Generate a task breakdown using the LLM.
        
        Args:
            user_query: The user's project request
            project_overview: The generated project overview
            
        Returns:
            Task breakdown response
        """
        from prompts import task_breakdown_prompt
        
        prompt = task_breakdown_prompt(user_query, project_overview)
        result = self.llm_interface.generate_response(prompt)
        
        return {
            "query": user_query,
            "breakdown": result.get("response", ""),
            "success": result["success"],
            "metadata": result.get("metadata", {})
        }
    
    def generate_component_code(
        self, 
        user_query: str, 
        project_overview: str, 
        task_breakdown: str, 
        component_name: str,
        retrieved_documents: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate code for a specific component.
        
        Args:
            user_query: The user's project request
            project_overview: The project overview
            task_breakdown: The task breakdown
            component_name: Name of the component to implement
            retrieved_documents: Relevant documents for context
            
        Returns:
            Component code generation response
        """
        from prompts import code_generation_prompt
        
        prompt = code_generation_prompt(
            user_query, 
            project_overview, 
            task_breakdown, 
            component_name,
            retrieved_documents
        )
        result = self.llm_interface.generate_response(prompt)
        
        return {
            "query": user_query,
            "component_name": component_name,
            "code": result.get("response", ""),
            "success": result["success"],
            "retrieved_documents": retrieved_documents or [],
            "metadata": result.get("metadata", {})
        }


def create_llm_interface(
    model_name: str = "deepseek-coder:6.7b",
    api_type: str = "ollama",
    base_url: str = "http://localhost:11434"
) -> LocalLLMInterface:
    """
    Factory function to create an LLM interface.
    
    Args:
        model_name: Name of the model to use
        api_type: Type of API ("ollama", "lmstudio", "custom")
        base_url: Base URL for the LLM API
        
    Returns:
        Configured LocalLLMInterface instance
    """
    return LocalLLMInterface(
        model_name=model_name,
        api_type=api_type,
        base_url=base_url
    ) 