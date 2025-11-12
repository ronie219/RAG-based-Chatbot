"""
Factory pattern for creating and managing service instances.
Ensures singleton pattern for expensive resources like LLM and vector store.
"""
import logging
from typing import Optional

from .vector_store import VectorStoreService
from .llm_service import LLMService
from .rag_service import RAGService

logger = logging.getLogger(__name__)


class ServiceFactory:
    """Factory for creating and managing service instances."""
    
    _vector_store_service: Optional[VectorStoreService] = None
    _llm_service: Optional[LLMService] = None
    _rag_service: Optional[RAGService] = None
    
    @classmethod
    def get_vector_store_service(cls) -> VectorStoreService:
        """Get or create vector store service instance."""
        if cls._vector_store_service is None:
            logger.info("Creating new VectorStoreService instance")
            cls._vector_store_service = VectorStoreService()
        return cls._vector_store_service
    
    @classmethod
    def get_llm_service(cls) -> LLMService:
        """Get or create LLM service instance."""
        if cls._llm_service is None:
            logger.info("Creating new LLMService instance")
            cls._llm_service = LLMService()
        return cls._llm_service
    
    @classmethod
    def get_rag_service(cls) -> RAGService:
        """Get or create RAG service instance."""
        if cls._rag_service is None:
            logger.info("Creating new RAGService instance")
            vector_store = cls.get_vector_store_service()
            llm_service = cls.get_llm_service()
            cls._rag_service = RAGService(vector_store, llm_service)
        return cls._rag_service
    
    @classmethod
    def reset_services(cls):
        """Reset all service instances (useful for testing)."""
        cls._vector_store_service = None
        cls._llm_service = None
        cls._rag_service = None
        logger.info("All services reset")

