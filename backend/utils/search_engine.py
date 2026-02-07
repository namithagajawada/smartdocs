"""
Search Engine Module
Handles similarity search and result ranking
"""

import logging
from typing import List, Dict, Optional
from utils.embeddings import EmbeddingGenerator
from utils.vector_db import VectorDatabase

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SearchEngine:
    """Class to handle document search using vector similarity"""
    
    def __init__(self, vector_db: VectorDatabase, embedding_gen: EmbeddingGenerator):
        """
        Initialize SearchEngine
        
        Args:
            vector_db: VectorDatabase instance
            embedding_gen: EmbeddingGenerator instance
        """
        self.vector_db = vector_db
        self.embedding_gen = embedding_gen
        self.similarity_threshold = 0.7
    
    def search_similar_chunks(self, query: str, 
                            top_k: int = 5,
                            source_filter: str = None) -> List[Dict]:
        """
        Search for similar chunks to the query
        
        Args:
            query: User query text
            top_k: Number of results to return
            source_filter: Optional filter by source file
            
        Returns:
            List of search results with metadata
        """
        if not query or not query.strip():
            logger.warning("Empty query provided")
            return []
        
        try:
            # Generate query embedding
            logger.info(f"Searching for: {query[:100]}...")
            query_embedding = self.embedding_gen.generate_embedding(query)
            
            if not query_embedding:
                logger.error("Failed to generate query embedding")
                return []
            
            # Build filter conditions
            where_clause = None
            if source_filter:
                where_clause = {"source_file": source_filter}
            
            # Query vector database
            results = self.vector_db.query(
                query_embedding=query_embedding,
                n_results=top_k,
                where=where_clause
            )
            
            # Format results
            formatted_results = self.format_search_results(results)
            
            # Filter by threshold
            filtered_results = self.filter_by_threshold(formatted_results)
            
            logger.info(f"Found {len(filtered_results)} results above threshold")
            
            return filtered_results
            
        except Exception as e:
            logger.error(f"Error in search: {str(e)}")
            return []
    
    def format_search_results(self, raw_results: Dict) -> List[Dict]:
        """
        Format raw ChromaDB results into structured format
        
        Args:
            raw_results: Raw results from ChromaDB
            
        Returns:
            List of formatted result dictionaries
        """
        if not raw_results or not raw_results.get('ids'):
            return []
        
        formatted = []
        
        # Extract data from results
        ids = raw_results['ids'][0] if raw_results.get('ids') else []
        documents = raw_results['documents'][0] if raw_results.get('documents') else []
        metadatas = raw_results['metadatas'][0] if raw_results.get('metadatas') else []
        distances = raw_results['distances'][0] if raw_results.get('distances') else []
        
        for i in range(len(ids)):
            # Convert distance to similarity score (ChromaDB returns L2 distance)
            # Smaller distance = higher similarity
            distance = distances[i] if i < len(distances) else 1.0
            similarity_score = max(0, 1 - (distance / 2))  # Normalize to 0-1 range
            
            result = {
                'id': ids[i],
                'text': documents[i] if i < len(documents) else '',
                'metadata': metadatas[i] if i < len(metadatas) else {},
                'distance': distance,
                'relevance_score': round(similarity_score, 4),
                'rank': i + 1
            }
            
            formatted.append(result)
        
        return formatted
    
    def filter_by_threshold(self, results: List[Dict]) -> List[Dict]:
        """
        Filter results by similarity threshold
        
        Args:
            results: List of search results
            
        Returns:
            Filtered results
        """
        filtered = [
            result for result in results 
            if result.get('relevance_score', 0) >= self.similarity_threshold
        ]
        
        return filtered
    
    def calculate_relevance_score(self, distance: float) -> float:
        """
        Calculate relevance score from distance
        
        Args:
            distance: Distance from query
            
        Returns:
            Relevance score (0-1)
        """
        # Convert distance to similarity score
        # Assuming cosine distance (0 = identical, 2 = opposite)
        score = max(0, 1 - (distance / 2))
        return round(score, 4)
    
    def rerank_results(self, results: List[Dict], 
                      boost_recent: bool = False) -> List[Dict]:
        """
        Rerank results based on additional factors
        
        Args:
            results: List of search results
            boost_recent: Whether to boost more recent documents
            
        Returns:
            Reranked results
        """
        if not results:
            return []
        
        # For now, just sort by relevance score
        # Can be enhanced with recency, source quality, etc.
        reranked = sorted(
            results,
            key=lambda x: x.get('relevance_score', 0),
            reverse=True
        )
        
        # Update ranks
        for i, result in enumerate(reranked):
            result['rank'] = i + 1
        
        return reranked
    
    def get_context_window(self, chunk_id: str, 
                          window_size: int = 1) -> List[Dict]:
        """
        Get surrounding chunks for context
        
        Args:
            chunk_id: ID of the central chunk
            window_size: Number of chunks before and after
            
        Returns:
            List of chunks including context
        """
        # Extract info from chunk_id (format: filename_chunk_N)
        try:
            parts = chunk_id.rsplit('_', 1)
            if len(parts) != 2:
                return []
            
            prefix = parts[0]
            chunk_num = int(parts[1])
            
            # Get surrounding chunks
            context_chunks = []
            for i in range(chunk_num - window_size, chunk_num + window_size + 1):
                if i >= 0:
                    neighbor_id = f"{prefix}_{i}"
                    result = self.vector_db.get_by_ids([neighbor_id])
                    
                    if result and result.get('ids'):
                        context_chunks.append({
                            'id': neighbor_id,
                            'text': result['documents'][0],
                            'metadata': result['metadatas'][0],
                            'position': 'center' if i == chunk_num else 'context'
                        })
            
            return context_chunks
            
        except Exception as e:
            logger.error(f"Error getting context window: {str(e)}")
            return []
    
    def search_with_context(self, query: str, 
                          top_k: int = 3,
                          window_size: int = 1) -> Dict:
        """
        Search and include context windows for results
        
        Args:
            query: User query
            top_k: Number of main results
            window_size: Context window size
            
        Returns:
            Results with context
        """
        # Get main search results
        main_results = self.search_similar_chunks(query, top_k=top_k)
        
        # Add context for each result
        results_with_context = []
        for result in main_results:
            context = self.get_context_window(
                result['id'], 
                window_size=window_size
            )
            
            result['context_chunks'] = context
            results_with_context.append(result)
        
        return {
            'query': query,
            'results': results_with_context,
            'total_results': len(results_with_context)
        }
    
    def get_source_distribution(self, results: List[Dict]) -> Dict:
        """
        Analyze source distribution in results
        
        Args:
            results: List of search results
            
        Returns:
            Dictionary with source statistics
        """
        if not results:
            return {}
        
        source_counts = {}
        source_scores = {}
        
        for result in results:
            source = result.get('metadata', {}).get('source_file', 'Unknown')
            score = result.get('relevance_score', 0)
            
            if source not in source_counts:
                source_counts[source] = 0
                source_scores[source] = []
            
            source_counts[source] += 1
            source_scores[source].append(score)
        
        # Calculate statistics
        distribution = {}
        total_chunks = len(results)
        
        for source in source_counts:
            count = source_counts[source]
            scores = source_scores[source]
            
            distribution[source] = {
                'count': count,
                'percentage': round((count / total_chunks) * 100, 2),
                'avg_relevance': round(sum(scores) / len(scores), 4),
                'max_relevance': round(max(scores), 4)
            }
        
        return distribution