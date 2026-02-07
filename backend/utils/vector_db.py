"""
Vector Database Module
Handles storage and retrieval using ChromaDB
"""

import chromadb
import logging
from typing import List, Dict, Optional
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VectorDatabase:
    """Class to manage ChromaDB vector database"""
    
    def __init__(self, persist_directory: str = "data/chroma_db"):
        """
        Initialize VectorDatabase
        
        Args:
            persist_directory: Directory to persist the database
        """
        self.persist_directory = persist_directory
        
        # Create directory if it doesn't exist
        os.makedirs(persist_directory, exist_ok=True)
        
        # Initialize ChromaDB client with NEW API (persistent client)
        self.client = chromadb.PersistentClient(path=persist_directory)
        
        self.collection_name = "smartdocs_collection"
        self.collection = None
        
        logger.info(f"VectorDatabase initialized with persist directory: {persist_directory}")
    
    def create_collection(self, reset: bool = False) -> bool:
        """
        Create or get collection
        
        Args:
            reset: If True, delete existing collection and create new one
            
        Returns:
            True if successful
        """
        try:
            if reset:
                # Delete existing collection
                try:
                    self.client.delete_collection(name=self.collection_name)
                    logger.info(f"Deleted existing collection: {self.collection_name}")
                except:
                    pass
            
            # Create or get collection
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "SmartDocs AI document collection"}
            )
            
            logger.info(f"Collection '{self.collection_name}' ready")
            return True
            
        except Exception as e:
            logger.error(f"Error creating collection: {str(e)}")
            return False
    
    def add_documents(self, embeddings_data: List[Dict]) -> bool:
        """
        Add documents with embeddings to the collection
        
        Args:
            embeddings_data: List of dicts with id, text, embedding, metadata
            
        Returns:
            True if successful
        """
        if not self.collection:
            logger.error("Collection not initialized")
            return False
        
        if not embeddings_data:
            logger.warning("No data to add")
            return False
        
        try:
            # Prepare data for ChromaDB
            ids = [data['id'] for data in embeddings_data]
            embeddings = [data['embedding'] for data in embeddings_data]
            documents = [data['text'] for data in embeddings_data]
            metadatas = [data['metadata'] for data in embeddings_data]
            
            # Add to collection
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas
            )
            
            logger.info(f"Added {len(embeddings_data)} documents to collection")
            return True
            
        except Exception as e:
            logger.error(f"Error adding documents: {str(e)}")
            return False
    
    def query(self, query_embedding: List[float], 
             n_results: int = 5,
             where: Dict = None) -> Dict:
        """
        Query the collection for similar documents
        
        Args:
            query_embedding: Query embedding vector
            n_results: Number of results to return
            where: Filter conditions
            
        Returns:
            Query results
        """
        if not self.collection:
            logger.error("Collection not initialized")
            return {}
        
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where
            )
            
            logger.info(f"Query returned {len(results.get('ids', [[]])[0])} results")
            return results
            
        except Exception as e:
            logger.error(f"Error querying collection: {str(e)}")
            return {}
    
    def get_by_ids(self, ids: List[str]) -> Dict:
        """
        Get documents by IDs
        
        Args:
            ids: List of document IDs
            
        Returns:
            Documents
        """
        if not self.collection:
            logger.error("Collection not initialized")
            return {}
        
        try:
            results = self.collection.get(ids=ids)
            return results
            
        except Exception as e:
            logger.error(f"Error getting documents: {str(e)}")
            return {}
    
    def delete_documents(self, ids: List[str]) -> bool:
        """
        Delete documents by IDs
        
        Args:
            ids: List of document IDs to delete
            
        Returns:
            True if successful
        """
        if not self.collection:
            logger.error("Collection not initialized")
            return False
        
        try:
            self.collection.delete(ids=ids)
            logger.info(f"Deleted {len(ids)} documents")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting documents: {str(e)}")
            return False
    
    def delete_by_source(self, source_file: str) -> bool:
        """
        Delete all documents from a specific source file
        
        Args:
            source_file: Source filename to delete
            
        Returns:
            True if successful
        """
        if not self.collection:
            logger.error("Collection not initialized")
            return False
        
        try:
            # Query all documents from this source
            results = self.collection.get(
                where={"source_file": source_file}
            )
            
            if results and results.get('ids'):
                ids = results['ids']
                self.collection.delete(ids=ids)
                logger.info(f"Deleted {len(ids)} documents from {source_file}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error deleting documents by source: {str(e)}")
            return False
    
    def get_collection_stats(self) -> Dict:
        """
        Get statistics about the collection
        
        Returns:
            Dictionary with collection statistics
        """
        if not self.collection:
            return {
                'exists': False,
                'total_documents': 0
            }
        
        try:
            count = self.collection.count()
            
            # Get sample to check sources
            sample = self.collection.get(limit=1000)
            
            sources = set()
            if sample and sample.get('metadatas'):
                sources = {meta.get('source_file', '') for meta in sample['metadatas']}
            
            return {
                'exists': True,
                'name': self.collection_name,
                'total_documents': count,
                'unique_sources': len(sources),
                'sources': list(sources)
            }
            
        except Exception as e:
            logger.error(f"Error getting collection stats: {str(e)}")
            return {'exists': False, 'error': str(e)}
    
    def check_collection_exists(self) -> bool:
        """
        Check if collection exists and is accessible
        
        Returns:
            True if collection exists
        """
        try:
            collections = self.client.list_collections()
            exists = any(col.name == self.collection_name for col in collections)
            logger.info(f"Collection exists: {exists}")
            return exists
            
        except Exception as e:
            logger.error(f"Error checking collection: {str(e)}")
            return False
    
    def delete_collection(self) -> bool:
        """
        Delete the entire collection
        
        Returns:
            True if successful
        """
        try:
            self.client.delete_collection(name=self.collection_name)
            self.collection = None
            logger.info(f"Deleted collection: {self.collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting collection: {str(e)}")
            return False
    
    def reset_database(self) -> bool:
        """
        Reset the entire database (delete and recreate collection)
        
        Returns:
            True if successful
        """
        try:
            self.delete_collection()
            return self.create_collection()
            
        except Exception as e:
            logger.error(f"Error resetting database: {str(e)}")
            return False