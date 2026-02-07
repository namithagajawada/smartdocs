"""
Text Chunking Module
Handles splitting text into manageable chunks for embeddings
"""

import tiktoken
import logging
from typing import List, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TextChunker:
    """Class to handle text chunking with overlap"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize TextChunker
        
        Args:
            chunk_size: Target size of each chunk in tokens
            chunk_overlap: Number of tokens to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.encoding = tiktoken.get_encoding("cl100k_base")
    
    def count_tokens(self, text: str) -> int:
        """
        Count tokens in text
        
        Args:
            text: Input text
            
        Returns:
            Number of tokens
        """
        return len(self.encoding.encode(text))
    
    def chunk_by_tokens(self, text: str, metadata: Dict = None) -> List[Dict]:
        """
        Split text into chunks based on token count
        
        Args:
            text: Input text
            metadata: Additional metadata to include with each chunk
            
        Returns:
            List of chunk dictionaries
        """
        if not text:
            return []
        
        # Encode text to tokens
        tokens = self.encoding.encode(text)
        chunks = []
        chunk_id = 0
        
        # Calculate number of chunks needed
        start = 0
        while start < len(tokens):
            # Get chunk with overlap
            end = start + self.chunk_size
            chunk_tokens = tokens[start:end]
            
            # Decode tokens back to text
            chunk_text = self.encoding.decode(chunk_tokens)
            
            # Create chunk dictionary
            chunk_dict = {
                'chunk_id': chunk_id,
                'text': chunk_text,
                'chunk_index': chunk_id,
                'token_count': len(chunk_tokens),
                'char_count': len(chunk_text),
                'word_count': len(chunk_text.split()),
                'start_token': start,
                'end_token': end
            }
            
            # Add metadata if provided
            if metadata:
                chunk_dict.update(metadata)
            
            chunks.append(chunk_dict)
            
            # Move start position with overlap
            start = end - self.chunk_overlap
            chunk_id += 1
        
        return chunks
    
    def chunk_by_sentences(self, text: str, metadata: Dict = None) -> List[Dict]:
        """
        Split text into chunks based on sentences
        
        Args:
            text: Input text
            metadata: Additional metadata to include with each chunk
            
        Returns:
            List of chunk dictionaries
        """
        if not text:
            return []
        
        # Simple sentence splitting (can be improved with NLTK)
        import re
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = []
        current_tokens = 0
        chunk_id = 0
        
        for sentence in sentences:
            sentence_tokens = self.count_tokens(sentence)
            
            # If adding this sentence exceeds chunk size, save current chunk
            if current_tokens + sentence_tokens > self.chunk_size and current_chunk:
                chunk_text = ' '.join(current_chunk)
                
                chunk_dict = {
                    'chunk_id': chunk_id,
                    'text': chunk_text,
                    'chunk_index': chunk_id,
                    'token_count': self.count_tokens(chunk_text),
                    'char_count': len(chunk_text),
                    'word_count': len(chunk_text.split()),
                    'sentence_count': len(current_chunk)
                }
                
                if metadata:
                    chunk_dict.update(metadata)
                
                chunks.append(chunk_dict)
                
                # Start new chunk with overlap (keep last sentence)
                current_chunk = [current_chunk[-1]] if current_chunk else []
                current_tokens = self.count_tokens(current_chunk[0]) if current_chunk else 0
                chunk_id += 1
            
            current_chunk.append(sentence)
            current_tokens += sentence_tokens
        
        # Add remaining chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunk_dict = {
                'chunk_id': chunk_id,
                'text': chunk_text,
                'chunk_index': chunk_id,
                'token_count': self.count_tokens(chunk_text),
                'char_count': len(chunk_text),
                'word_count': len(chunk_text.split()),
                'sentence_count': len(current_chunk)
            }
            
            if metadata:
                chunk_dict.update(metadata)
            
            chunks.append(chunk_dict)
        
        return chunks
    
    def create_chunks(self, text: str, source_file: str, 
                     page_number: int = None, 
                     method: str = 'tokens') -> List[Dict]:
        """
        Create chunks from text with metadata
        
        Args:
            text: Input text
            source_file: Original PDF filename
            page_number: Page number in source document
            method: Chunking method ('tokens' or 'sentences')
            
        Returns:
            List of chunk dictionaries
        """
        metadata = {
            'source_file': source_file,
            'page_number': page_number
        }
        
        if method == 'tokens':
            chunks = self.chunk_by_tokens(text, metadata)
        elif method == 'sentences':
            chunks = self.chunk_by_sentences(text, metadata)
        else:
            raise ValueError(f"Unknown chunking method: {method}")
        
        logger.info(f"Created {len(chunks)} chunks from {source_file}" + 
                   (f" page {page_number}" if page_number else ""))
        
        return chunks
    
    def create_chunks_from_pages(self, text_by_page: Dict, 
                                source_file: str,
                                method: str = 'tokens') -> List[Dict]:
        """
        Create chunks from multiple pages
        
        Args:
            text_by_page: Dictionary of page_number: text
            source_file: Original PDF filename
            method: Chunking method
            
        Returns:
            List of all chunks from all pages
        """
        all_chunks = []
        
        for page_num, text in text_by_page.items():
            if text and text.strip():
                chunks = self.create_chunks(
                    text=text,
                    source_file=source_file,
                    page_number=page_num,
                    method=method
                )
                all_chunks.extend(chunks)
        
        # Renumber chunk IDs to be sequential across all pages
        for i, chunk in enumerate(all_chunks):
            chunk['chunk_id'] = f"{source_file}_chunk_{i}"
            chunk['global_chunk_index'] = i
        
        logger.info(f"Total chunks created from {source_file}: {len(all_chunks)}")
        
        return all_chunks
    
    def merge_small_chunks(self, chunks: List[Dict], 
                          min_tokens: int = 100) -> List[Dict]:
        """
        Merge chunks that are too small
        
        Args:
            chunks: List of chunk dictionaries
            min_tokens: Minimum token count for a chunk
            
        Returns:
            List of merged chunks
        """
        if not chunks:
            return []
        
        merged_chunks = []
        current_chunk = None
        
        for chunk in chunks:
            if current_chunk is None:
                current_chunk = chunk.copy()
            elif chunk['token_count'] < min_tokens:
                # Merge with current chunk
                current_chunk['text'] += ' ' + chunk['text']
                current_chunk['token_count'] = self.count_tokens(current_chunk['text'])
                current_chunk['char_count'] = len(current_chunk['text'])
                current_chunk['word_count'] = len(current_chunk['text'].split())
            else:
                # Save current chunk and start new one
                merged_chunks.append(current_chunk)
                current_chunk = chunk.copy()
        
        # Add last chunk
        if current_chunk:
            merged_chunks.append(current_chunk)
        
        return merged_chunks
