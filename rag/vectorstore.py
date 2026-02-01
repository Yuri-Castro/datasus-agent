"""
Vector store management using ChromaDB.
"""
from typing import List, Optional
import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.schema import Document

from config import settings


class VectorStore:
    """Manages the ChromaDB vector store for document retrieval."""
    
    def __init__(self):
        """Initialize the vector store."""
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIRECTORY,
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        self.vectorstore = Chroma(
            client=self.client,
            collection_name=settings.COLLECTION_NAME,
            embedding_function=self.embeddings,
        )
    
    def add_documents(self, documents: List[Document]) -> List[str]:
        """
        Add documents to the vector store.
        
        Args:
            documents: List of Document objects to add
            
        Returns:
            List of document IDs
        """
        return self.vectorstore.add_documents(documents)
    
    def similarity_search(
        self, 
        query: str, 
        k: int = None
    ) -> List[Document]:
        """
        Search for similar documents.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of relevant documents
        """
        k = k or settings.TOP_K_RESULTS
        return self.vectorstore.similarity_search(query, k=k)
    
    def similarity_search_with_score(
        self, 
        query: str, 
        k: int = None
    ) -> List[tuple[Document, float]]:
        """
        Search for similar documents with relevance scores.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of tuples (document, score)
        """
        k = k or settings.TOP_K_RESULTS
        return self.vectorstore.similarity_search_with_score(query, k=k)
    
    def get_retriever(self, **kwargs):
        """
        Get a retriever interface.
        
        Returns:
            Retriever object
        """
        return self.vectorstore.as_retriever(
            search_kwargs={"k": settings.TOP_K_RESULTS, **kwargs}
        )
    
    def delete_collection(self):
        """Delete the entire collection."""
        self.client.delete_collection(settings.COLLECTION_NAME)
    
    def get_collection_count(self) -> int:
        """Get the number of documents in the collection."""
        collection = self.client.get_collection(settings.COLLECTION_NAME)
        return collection.count()
