"""
RAG (Retrieval-Augmented Generation) service that combines
vector store retrieval with LLM generation.
"""
import logging
from typing import List, Dict, Optional

from .vector_store import VectorStoreService
from .llm_service import LLMService

logger = logging.getLogger(__name__)


class RAGService:
    """Service for RAG operations combining retrieval and generation."""
    
    def __init__(self, vector_store_service: Optional[VectorStoreService] = None,
                 llm_service: Optional[LLMService] = None):
        """
        Initialize the RAG service.
        
        Args:
            vector_store_service: Optional VectorStoreService instance
            llm_service: Optional LLMService instance
        """
        self.vector_store = vector_store_service or VectorStoreService()
        self.llm_service = llm_service or LLMService()
        logger.info("RAG service initialized")
    
    def query(self, user_query: str, k: int = 4) -> Dict[str, any]:
        """
        Process a user query using RAG.
        
        Args:
            user_query: User's question or message
            k: Number of documents to retrieve
            
        Returns:
            Dictionary containing response, sources, and metadata
        """
        try:
            logger.info(f"Processing query: {user_query[:50]}")
            
            # Step 1: Retrieve relevant documents
            retrieved_docs = self.vector_store.search(user_query, k=k)
            
            # Step 2: Extract context from retrieved documents
            context = [doc['content'] for doc in retrieved_docs]
            
            # Step 3: Generate response using LLM with context
            if context:
                response = self.llm_service.generate_with_context(
                    user_query,
                    context,
                    max_length=300
                )
            else:
                # If no context found, generate a general response
                logger.warning("No context retrieved, generating general response")
                response = self.llm_service.generate(
                    f"User asked: {user_query}\n\nAssistant:",
                    max_length=200
                )
            
            # Step 4: Prepare sources metadata
            sources = [
                {
                    'content': doc['content'][:200] + '...' if len(doc['content']) > 200 else doc['content'],
                    'score': doc['score'],
                    'metadata': doc['metadata']
                }
                for doc in retrieved_docs
            ]
            
            result = {
                'response': response,
                'sources': sources,
                'num_sources': len(sources)
            }
            
            logger.info(f"Generated response with {len(sources)} sources")
            return result
            
        except Exception as e:
            logger.error(f"Error processing RAG query: {str(e)}")
            return {
                'response': f"I apologize, but I encountered an error: {str(e)}",
                'sources': [],
                'num_sources': 0
            }

