"""
Embeddings Generation Module
Handles creation of vector embeddings using OpenAI
"""

from openai import OpenAI
import time
import logging
from typing import List, Dict
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """Class to generate embeddings using OpenAI API"""
    
    def __init__(self, api_key: str = None):
        """
        Initialize EmbeddingGenerator
        
        Args:
            api_key: OpenAI API key (if not provided, loads from environment)
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key not found")
        
        # Use new OpenAI client initialization
        from openai import OpenAI
        self.client = OpenAI(api_key=self.api_key)
        
        self.model = "text-embedding-ada-002"
        self.embedding_dimension = 1536
        self.max_requests_per_minute = 60
        self.request_delay = 1.0  # seconds between requests
    
    def generate_embedding(self, text: str, max_retries: int = 3) -> List[float]:
        """
        Generate embedding for a single text
        
        Args:
            text: Input text
            max_retries: Maximum number of retry attempts
            
        Returns:
            Embedding vector as list of floats
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for embedding")
            return None
        
        for attempt in range(max_retries):
            try:
                response = self.client.embeddings.create(
                    model=self.model,
                    input=text
                )
                
                embedding = response.data[0].embedding
                
                # Verify dimension
                if len(embedding) != self.embedding_dimension:
                    logger.error(f"Unexpected embedding dimension: {len(embedding)}")
                    return None
                
                return embedding
                
            except Exception as e:
                error_msg = str(e)
                if "rate_limit" in error_msg.lower():
                    logger.warning(f"Rate limit hit, retrying after delay (attempt {attempt + 1})")
                    time.sleep(self.request_delay * (2 ** attempt))
                elif attempt < max_retries - 1:
                    logger.warning(f"Error on attempt {attempt + 1}, retrying: {error_msg}")
                    time.sleep(self.request_delay)
                else:
                    logger.error(f"Error generating embedding: {str(e)}")
                    raise
        
        return None
    
    def generate_batch_embeddings(self, texts: List[str], 
                                 add_delay: bool = True) -> List[Dict]:
        """
        Generate embeddings for multiple texts with rate limiting
        
        Args:
            texts: List of text strings
            add_delay: Whether to add delay between requests
            
        Returns:
            List of dictionaries with text and embedding
        """
        if not texts:
            return []
        
        embeddings_data = []
        failed_count = 0
        
        logger.info(f"Generating embeddings for {len(texts)} texts")
        
        for i, text in enumerate(texts):
            if not text or not text.strip():
                logger.warning(f"Skipping empty text at index {i}")
                failed_count += 1
                continue
            
            try:
                embedding = self.generate_embedding(text)
                
                if embedding:
                    embeddings_data.append({
                        'text': text,
                        'embedding': embedding,
                        'index': i,
                        'dimension': len(embedding)
                    })
                else:
                    failed_count += 1
                
                # Rate limiting
                if add_delay and i < len(texts) - 1:
                    time.sleep(self.request_delay)
                
                # Log progress every 10 items
                if (i + 1) % 10 == 0:
                    logger.info(f"Progress: {i + 1}/{len(texts)} embeddings generated")
                    
            except Exception as e:
                logger.error(f"Failed to generate embedding for text {i}: {str(e)}")
                failed_count += 1
        
        logger.info(f"Generated {len(embeddings_data)} embeddings, {failed_count} failed")
        
        return embeddings_data
    
    def prepare_embedding_data(self, chunks: List[Dict]) -> List[Dict]:
        """
        Prepare embeddings for chunks with metadata
        
        Args:
            chunks: List of chunk dictionaries
            
        Returns:
            List of embedding data with metadata
        """
        if not chunks:
            return []
        
        logger.info(f"Preparing embeddings for {len(chunks)} chunks")
        
        # Extract texts from chunks
        texts = [chunk.get('text', '') for chunk in chunks]
        
        # Generate embeddings
        embeddings_data = self.generate_batch_embeddings(texts)
        
        # Combine with chunk metadata
        prepared_data = []
        for i, emb_data in enumerate(embeddings_data):
            chunk = chunks[emb_data['index']]
            
            prepared_data.append({
                'id': chunk.get('chunk_id', f'chunk_{i}'),
                'text': emb_data['text'],
                'embedding': emb_data['embedding'],
                'metadata': {
                    'source_file': chunk.get('source_file', ''),
                    'page_number': chunk.get('page_number', 0),
                    'chunk_index': chunk.get('chunk_index', i),
                    'token_count': chunk.get('token_count', 0),
                    'char_count': chunk.get('char_count', 0),
                    'word_count': chunk.get('word_count', 0)
                }
            })
        
        logger.info(f"Prepared {len(prepared_data)} embedding entries with metadata")
        
        return prepared_data
    
    def verify_embeddings(self, embeddings_data: List[Dict]) -> bool:
        """
        Verify that all embeddings have correct dimensions
        
        Args:
            embeddings_data: List of embedding dictionaries
            
        Returns:
            True if all embeddings are valid
        """
        if not embeddings_data:
            return False
        
        for i, data in enumerate(embeddings_data):
            embedding = data.get('embedding', [])
            
            if not embedding:
                logger.error(f"Missing embedding at index {i}")
                return False
            
            if len(embedding) != self.embedding_dimension:
                logger.error(f"Invalid embedding dimension at index {i}: {len(embedding)}")
                return False
        
        logger.info(f"All {len(embeddings_data)} embeddings verified successfully")
        return True
    
    def test_connection(self) -> bool:
        """
        Test connection to OpenAI API
        
        Returns:
            True if connection successful
        """
        try:
            test_text = "This is a test."
            embedding = self.generate_embedding(test_text)
            
            if embedding and len(embedding) == self.embedding_dimension:
                logger.info("OpenAI API connection test successful")
                return True
            else:
                logger.error("OpenAI API connection test failed")
                return False
                
        except Exception as e:
            logger.error(f"OpenAI API connection test error: {str(e)}")
            return False