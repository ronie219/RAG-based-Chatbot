"""
Vector store service for managing document embeddings and retrieval.
Uses FAISS as the vector database and Langchain for document processing.
"""
import os
import logging
from pathlib import Path
from typing import List, Optional

try:
    # Try newer Langchain imports (v0.1.0+)
    from langchain_community.vectorstores import FAISS
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_community.document_loaders import TextLoader, DirectoryLoader
except ImportError:
    # Fallback to older Langchain imports (v0.0.x)
    try:
        from langchain.vectorstores import FAISS
        from langchain.embeddings import HuggingFaceEmbeddings
        from langchain.document_loaders import TextLoader, DirectoryLoader
    except ImportError:
        # Alternative import paths
        from langchain_community.vectorstores.faiss import FAISS
        from langchain_community.embeddings.huggingface import HuggingFaceEmbeddings
        from langchain_community.document_loaders.text import TextLoader
        from langchain_community.document_loaders import DirectoryLoader

from langchain.text_splitter import RecursiveCharacterTextSplitter

logger = logging.getLogger(__name__)


class VectorStoreService:
    """Service for managing vector store operations."""
    
    def __init__(self, knowledge_base_path: Optional[str] = None, 
                 embeddings_model: Optional[str] = None,
                 vector_store_path: Optional[str] = None):
        """
        Initialize the vector store service.
        
        Args:
            knowledge_base_path: Path to the knowledge base directory
            embeddings_model: HuggingFace model name for embeddings
            vector_store_path: Path to save/load the vector store
        """
        self.knowledge_base_path = knowledge_base_path or os.environ.get(
            'KNOWLEDGE_BASE_PATH',
            os.path.join(Path(__file__).resolve().parent.parent.parent, 'knowledge_base')
        )
        self.vector_store_path = vector_store_path or os.environ.get(
            'VECTOR_STORE_PATH',
            os.path.join(Path(__file__).resolve().parent.parent.parent, 'vector_store')
        )
        self.embeddings_model = embeddings_model or os.environ.get(
            'EMBEDDINGS_MODEL',
            'sentence-transformers/all-MiniLM-L6-v2'
        )
        self.embeddings = None
        self.vector_store = None
        self._initialize_embeddings()
        self._load_or_create_vector_store()
    
    def _initialize_embeddings(self):
        """Initialize the embeddings model."""
        try:
            logger.info(f"Initializing embeddings model: {self.embeddings_model}")
            self.embeddings = HuggingFaceEmbeddings(
                model_name=self.embeddings_model
            )
            logger.info("Embeddings model initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing embeddings: {str(e)}")
            raise
    
    def _load_or_create_vector_store(self):
        """Load existing vector store or create a new one."""
        try:
            if os.path.exists(self.vector_store_path) and os.listdir(self.vector_store_path):
                logger.info(f"Loading vector store from {self.vector_store_path}")
                self.vector_store = FAISS.load_local(
                    self.vector_store_path,
                    self.embeddings
                )
                logger.info("Vector store loaded successfully")
            else:
                logger.info("Creating new vector store")
                self._create_vector_store()
        except Exception as e:
            logger.error(f"Error loading vector store: {str(e)}")
            self._create_vector_store()
    
    def _create_vector_store(self):
        """Create a new vector store from knowledge base documents."""
        try:
            os.makedirs(self.knowledge_base_path, exist_ok=True)
            
            # Load documents from knowledge base
            loader = DirectoryLoader(
                self.knowledge_base_path,
                glob="**/*.txt",
                loader_cls=TextLoader,
                loader_kwargs={'encoding': 'utf-8'}
            )
            documents = loader.load()
            
            if not documents:
                logger.warning("No documents found in knowledge base. Creating empty vector store.")
                # Create empty vector store
                try:
                    from langchain.schema import Document
                except ImportError:
                    from langchain_core.documents import Document
                documents = [Document(page_content="", metadata={})]
            
            # Split documents into chunks
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                length_function=len,
            )
            texts = text_splitter.split_documents(documents)
            
            logger.info(f"Creating vector store with {len(texts)} text chunks")
            
            # Create FAISS vector store
            self.vector_store = FAISS.from_documents(texts, self.embeddings)
            
            # Save vector store
            os.makedirs(self.vector_store_path, exist_ok=True)
            self.vector_store.save_local(self.vector_store_path)
            logger.info(f"Vector store saved to {self.vector_store_path}")
            
        except Exception as e:
            logger.error(f"Error creating vector store: {str(e)}")
            raise
    
    def search(self, query: str, k: int = 4) -> List[dict]:
        """
        Search for relevant documents in the vector store.
        
        Args:
            query: Search query
            k: Number of documents to retrieve
            
        Returns:
            List of relevant documents with metadata
        """
        try:
            if self.vector_store is None:
                logger.error("Vector store not initialized")
                return []
            
            # Perform similarity search
            docs = self.vector_store.similarity_search_with_score(query, k=k)
            
            results = []
            for doc, score in docs:
                results.append({
                    'content': doc.page_content,
                    'metadata': doc.metadata,
                    'score': float(score)
                })
            
            logger.info(f"Retrieved {len(results)} documents for query: {query[:50]}")
            return results
            
        except Exception as e:
            logger.error(f"Error searching vector store: {str(e)}")
            return []
    
    def add_documents(self, documents: List[str], metadatas: Optional[List[dict]] = None):
        """
        Add new documents to the vector store.
        
        Args:
            documents: List of document texts
            metadatas: Optional list of metadata dictionaries
        """
        try:
            try:
                from langchain.schema import Document
            except ImportError:
                from langchain_core.documents import Document
            
            if metadatas is None:
                metadatas = [{}] * len(documents)
            
            docs = [
                Document(page_content=text, metadata=meta)
                for text, meta in zip(documents, metadatas)
            ]
            
            if self.vector_store is None:
                self.vector_store = FAISS.from_documents(docs, self.embeddings)
            else:
                self.vector_store.add_documents(docs)
            
            # Save updated vector store
            os.makedirs(self.vector_store_path, exist_ok=True)
            self.vector_store.save_local(self.vector_store_path)
            logger.info(f"Added {len(documents)} documents to vector store")
            
        except Exception as e:
            logger.error(f"Error adding documents: {str(e)}")
            raise

