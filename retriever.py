"""
Document retriever for the RAG pipeline.

This module handles the vector database operations for storing and retrieving
code snippets. It uses ChromaDB as the vector store and sentence transformers
for generating embeddings.

The retriever is responsible for:
- Loading and processing code snippets
- Generating embeddings for documents and queries
- Storing documents in the vector database
- Retrieving relevant documents based on similarity search
"""

import os
import uuid
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import numpy as np

from utils import console, load_code_snippets_from_directory, clean_text_for_embedding


class DocumentRetriever:
    """
    A document retriever that uses ChromaDB for vector storage and retrieval.
    
    This class manages the entire lifecycle of document storage and retrieval:
    - Initializing the vector database
    - Loading and embedding documents
    - Performing similarity searches
    - Managing the embedding model
    """
    
    def __init__(
        self, 
        persist_directory: str = "./chroma_db",
        embedding_model: str = "all-MiniLM-L6-v2",
        collection_name: str = "code_snippets"
    ):
        """
        Initialize the document retriever.
        
        Args:
            persist_directory: Directory to persist the ChromaDB data
            embedding_model: Name of the sentence transformer model to use
            collection_name: Name of the ChromaDB collection
        """
        self.persist_directory = persist_directory
        self.embedding_model_name = embedding_model
        self.collection_name = collection_name
        
        # Initialize the embedding model
        # This model converts text into numerical vectors (embeddings)
        # that capture semantic meaning for similarity search
        console.print(f"[blue]Loading embedding model: {embedding_model}[/blue]")
        self.embedding_model = SentenceTransformer(embedding_model)
        
        # Initialize ChromaDB client
        # ChromaDB is a vector database that stores embeddings and allows
        # fast similarity search over large collections of documents
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,  # Disable telemetry for privacy
                allow_reset=True
            )
        )
        
        # Get or create the collection
        # A collection is like a table in a traditional database
        # It stores documents and their embeddings
        try:
            self.collection = self.client.get_collection(name=collection_name)
            console.print(f"[green]Loaded existing collection: {collection_name}[/green]")
        except Exception:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": "Code snippets for RAG pipeline"}
            )
            console.print(f"[green]Created new collection: {collection_name}[/green]")
    
    def add_documents(self, documents: List[Dict[str, Any]]) -> None:
        """
        Add documents to the vector database.
        
        This method processes documents, generates embeddings, and stores them
        in ChromaDB for later retrieval. Each document becomes searchable
        based on its semantic content.
        
        Args:
            documents: List of document dictionaries with 'content' and 'metadata' keys
        """
        if not documents:
            console.print("[yellow]No documents to add[/yellow]")
            return
        
        console.print(f"[blue]Processing {len(documents)} documents...[/blue]")
        
        # Prepare data for ChromaDB
        ids = []
        texts = []
        metadatas = []
        
        for doc in documents:
            # Generate a unique ID for each document
            doc_id = str(uuid.uuid4())
            
            # Clean the text for better embedding quality
            # This removes extra whitespace and normalizes the text
            cleaned_text = clean_text_for_embedding(doc['content'])
            
            # Skip empty documents
            if not cleaned_text.strip():
                continue
            
            ids.append(doc_id)
            texts.append(cleaned_text)
            metadatas.append(doc.get('metadata', {}))
        
        if not ids:
            console.print("[yellow]No valid documents found after processing[/yellow]")
            return
        
        # Add documents to ChromaDB
        # This automatically generates embeddings using the sentence transformer
        # and stores them in the vector database
        self.collection.add(
            ids=ids,
            documents=texts,
            metadatas=metadatas
        )
        
        console.print(f"[green]Successfully added {len(ids)} documents to the database[/green]")
    
    def retrieve_documents(
        self, 
        query: str, 
        top_k: int = 3,
        similarity_threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents based on a query.
        
        This method performs semantic search by:
        1. Converting the query into an embedding
        2. Finding the most similar document embeddings in the database
        3. Returning the top-k most relevant documents
        
        Args:
            query: The search query
            top_k: Number of documents to retrieve
            similarity_threshold: Minimum similarity score (0-1)
            
        Returns:
            List of relevant documents with their metadata
        """
        if not query.strip():
            console.print("[yellow]Empty query provided[/yellow]")
            return []
        
        # Clean the query text for consistent embedding generation
        cleaned_query = clean_text_for_embedding(query)
        
        console.print(f"[blue]Searching for documents similar to: {cleaned_query[:100]}...[/blue]")
        
        try:
            # Perform similarity search in ChromaDB
            # This uses the embedding model to find the most semantically similar documents
            results = self.collection.query(
                query_texts=[cleaned_query],
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            
            # Process and filter results
            documents = []
            if results['documents'] and results['documents'][0]:
                for i, (doc, metadata, distance) in enumerate(zip(
                    results['documents'][0],
                    results['metadatas'][0],
                    results['distances'][0]
                )):
                    # Convert distance to similarity score (ChromaDB uses L2 distance)
                    # Lower distance = higher similarity
                    similarity_score = 1.0 / (1.0 + distance)
                    
                    # Filter by similarity threshold
                    if similarity_score >= similarity_threshold:
                        document = {
                            'content': doc,
                            'metadata': metadata,
                            'similarity_score': similarity_score,
                            'rank': i + 1
                        }
                        documents.append(document)
                        
                        console.print(f"[green]Found document {i+1}: {metadata.get('filename', 'Unknown')} (similarity: {similarity_score:.3f})[/green]")
            
            console.print(f"[green]Retrieved {len(documents)} relevant documents[/green]")
            return documents
            
        except Exception as e:
            console.print(f"[red]Error during document retrieval: {e}[/red]")
            return []
    
    def load_and_index_directory(self, directory: str) -> None:
        """
        Load documents from a directory and add them to the vector database.
        
        This is a convenience method that combines loading documents from
        a directory and indexing them in the vector database.
        
        Args:
            directory: Path to directory containing code snippets
        """
        console.print(f"[blue]Loading documents from: {directory}[/blue]")
        
        # Load documents from the directory
        documents = load_code_snippets_from_directory(directory)
        
        if documents:
            # Add them to the vector database
            self.add_documents(documents)
        else:
            console.print(f"[yellow]No documents found in {directory}[/yellow]")
    
    def get_collection_info(self) -> Dict[str, Any]:
        """
        Get information about the current collection.
        
        Returns:
            Dictionary containing collection statistics
        """
        try:
            count = self.collection.count()
            return {
                "collection_name": self.collection_name,
                "document_count": count,
                "embedding_model": self.embedding_model_name,
                "persist_directory": self.persist_directory
            }
        except Exception as e:
            console.print(f"[red]Error getting collection info: {e}[/red]")
            return {}
    
    def reset_collection(self) -> None:
        """
        Reset the collection (delete all documents).
        
        This is useful for testing or when you want to start fresh
        with a new set of documents.
        """
        try:
            self.client.delete_collection(name=self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "Code snippets for RAG pipeline"}
            )
            console.print(f"[green]Reset collection: {self.collection_name}[/green]")
        except Exception as e:
            console.print(f"[red]Error resetting collection: {e}[/red]")
    
    def search_similar_documents(self, document_content: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Find documents similar to a given document.
        
        This method is useful for finding related code snippets
        or detecting duplicate/similar code patterns.
        
        Args:
            document_content: Content of the document to find similar ones for
            top_k: Number of similar documents to return
            
        Returns:
            List of similar documents
        """
        return self.retrieve_documents(document_content, top_k=top_k)
    
    def get_embedding_dimension(self) -> int:
        """
        Get the dimension of the embeddings generated by the model.
        
        Returns:
            Dimension of the embedding vectors
        """
        # Get embedding dimension by encoding a sample text
        sample_embedding = self.embedding_model.encode("sample text")
        return len(sample_embedding)


class HybridRetriever:
    """
    A hybrid retriever that combines vector search with keyword matching.
    
    This class provides an alternative retrieval strategy that can be useful
    when you want to combine semantic similarity with exact keyword matching.
    """
    
    def __init__(self, vector_retriever: DocumentRetriever):
        """
        Initialize the hybrid retriever.
        
        Args:
            vector_retriever: The underlying vector-based retriever
        """
        self.vector_retriever = vector_retriever
    
    def retrieve_documents(
        self, 
        query: str, 
        top_k: int = 3,
        vector_weight: float = 0.7,
        keyword_weight: float = 0.3
    ) -> List[Dict[str, Any]]:
        """
        Retrieve documents using both vector similarity and keyword matching.
        
        Args:
            query: The search query
            top_k: Number of documents to retrieve
            vector_weight: Weight for vector similarity scores
            keyword_weight: Weight for keyword matching scores
            
        Returns:
            List of relevant documents
        """
        # Get vector-based results
        vector_results = self.vector_retriever.retrieve_documents(query, top_k=top_k*2)
        
        # Simple keyword matching (can be enhanced with more sophisticated approaches)
        query_words = set(query.lower().split())
        
        # Calculate hybrid scores
        for doc in vector_results:
            doc_words = set(doc['content'].lower().split())
            keyword_overlap = len(query_words.intersection(doc_words)) / len(query_words)
            
            # Combine scores
            hybrid_score = (
                vector_weight * doc['similarity_score'] + 
                keyword_weight * keyword_overlap
            )
            doc['hybrid_score'] = hybrid_score
        
        # Sort by hybrid score and return top_k
        vector_results.sort(key=lambda x: x['hybrid_score'], reverse=True)
        return vector_results[:top_k]


def create_retriever(
    persist_directory: str = "./chroma_db",
    embedding_model: str = "all-MiniLM-L6-v2",
    collection_name: str = "code_snippets"
) -> DocumentRetriever:
    """
    Factory function to create a document retriever.
    
    This function provides a convenient way to create and configure
    a document retriever with default settings.
    
    Args:
        persist_directory: Directory to persist the ChromaDB data
        embedding_model: Name of the sentence transformer model to use
        collection_name: Name of the ChromaDB collection
        
    Returns:
        Configured DocumentRetriever instance
    """
    return DocumentRetriever(
        persist_directory=persist_directory,
        embedding_model=embedding_model,
        collection_name=collection_name
    ) 