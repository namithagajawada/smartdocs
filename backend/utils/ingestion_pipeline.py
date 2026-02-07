"""
Document Ingestion Pipeline
Orchestrates the complete document processing workflow
"""

import logging
import os
from typing import List, Dict
from utils.pdf_processor import PDFProcessor
from utils.text_cleaner import TextCleaner
from utils.text_chunker import TextChunker
from utils.embeddings import EmbeddingGenerator
from utils.vector_db import VectorDatabase

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentIngestion:
    """Class to orchestrate document processing pipeline"""
    
    def __init__(self, vector_db: VectorDatabase, embedding_gen: EmbeddingGenerator):
        """
        Initialize DocumentIngestion pipeline
        
        Args:
            vector_db: VectorDatabase instance
            embedding_gen: EmbeddingGenerator instance
        """
        self.vector_db = vector_db
        self.embedding_gen = embedding_gen
        self.pdf_processor = PDFProcessor()
        self.text_cleaner = TextCleaner()
        self.text_chunker = TextChunker(chunk_size=1000, chunk_overlap=200)
        
        self.current_stage = None
        self.total_stages = 5
        self.processed_files = []
        self.failed_files = []
    
    def get_progress(self) -> Dict:
        """
        Get current processing progress
        
        Returns:
            Progress dictionary
        """
        return {
            'current_stage': self.current_stage,
            'total_stages': self.total_stages,
            'processed_files': len(self.processed_files),
            'failed_files': len(self.failed_files)
        }
    
    def process_single_document(self, file_path: str, filename: str) -> Dict:
        """
        Process a single PDF document
        
        Args:
            file_path: Path to the PDF file
            filename: Original filename
            
        Returns:
            Processing result dictionary
        """
        logger.info(f"Starting processing for: {filename}")
        result = {
            'filename': filename,
            'success': False,
            'stages_completed': []
        }
        
        try:
            # Stage 1: Validate PDF
            self.current_stage = 'Validating PDF'
            logger.info(f"Stage 1/5: Validating {filename}")
            
            is_valid, error_msg = self.pdf_processor.validate_pdf(file_path)
            if not is_valid:
                raise Exception(f"Invalid PDF: {error_msg}")
            
            result['stages_completed'].append('validation')
            
            # Stage 2: Extract text
            self.current_stage = 'Extracting text'
            logger.info(f"Stage 2/5: Extracting text from {filename}")
            
            extraction_result = self.pdf_processor.extract_text(file_path, filename)
            if not extraction_result.get('success'):
                raise Exception(f"Text extraction failed: {extraction_result.get('error')}")
            
            text_by_page = extraction_result['text_by_page']
            metadata = extraction_result['metadata']
            result['pages'] = metadata['total_pages']
            result['stages_completed'].append('extraction')
            
            # Stage 3: Clean text
            self.current_stage = 'Cleaning text'
            logger.info(f"Stage 3/5: Cleaning text from {filename}")
            
            cleaned_text_by_page = self.text_cleaner.clean_text_by_page(text_by_page)
            result['stages_completed'].append('cleaning')
            
            # Stage 4: Create chunks
            self.current_stage = 'Creating chunks'
            logger.info(f"Stage 4/5: Creating chunks from {filename}")
            
            chunks = self.text_chunker.create_chunks_from_pages(
                cleaned_text_by_page,
                filename,
                method='tokens'
            )
            
            if not chunks:
                raise Exception("No chunks created from document")
            
            result['chunks'] = len(chunks)
            result['stages_completed'].append('chunking')
            
            # Stage 5: Generate embeddings and store
            self.current_stage = 'Generating embeddings'
            logger.info(f"Stage 5/5: Generating embeddings for {filename}")
            
            embeddings_data = self.embedding_gen.prepare_embedding_data(chunks)
            
            if not embeddings_data:
                raise Exception("Failed to generate embeddings")
            
            # Verify embeddings
            if not self.embedding_gen.verify_embeddings(embeddings_data):
                raise Exception("Embedding verification failed")
            
            result['embeddings'] = len(embeddings_data)
            result['stages_completed'].append('embedding')
            
            # Store in database
            self.current_stage = 'Storing in database'
            logger.info(f"Storing {len(embeddings_data)} chunks in database")
            
            if not self.vector_db.add_documents(embeddings_data):
                raise Exception("Failed to store in database")
            
            result['stages_completed'].append('storage')
            result['success'] = True
            
            self.processed_files.append(filename)
            logger.info(f"Successfully processed: {filename}")
            
        except Exception as e:
            logger.error(f"Error processing {filename}: {str(e)}")
            result['error'] = str(e)
            result['failed_stage'] = self.current_stage
            self.failed_files.append({'filename': filename, 'error': str(e)})
        
        return result
    
    def process_multiple_documents(self, files: List[tuple]) -> Dict:
        """
        Process multiple PDF documents
        
        Args:
            files: List of (file_path, filename) tuples
            
        Returns:
            Overall processing results
        """
        logger.info(f"Starting batch processing of {len(files)} files")
        
        results = {
            'total_files': len(files),
            'successful': 0,
            'failed': 0,
            'file_results': [],
            'total_chunks': 0,
            'total_embeddings': 0
        }
        
        for i, (file_path, filename) in enumerate(files, 1):
            logger.info(f"Processing file {i}/{len(files)}: {filename}")
            
            file_result = self.process_single_document(file_path, filename)
            results['file_results'].append(file_result)
            
            if file_result['success']:
                results['successful'] += 1
                results['total_chunks'] += file_result.get('chunks', 0)
                results['total_embeddings'] += file_result.get('embeddings', 0)
            else:
                results['failed'] += 1
        
        logger.info(f"Batch processing complete: {results['successful']} successful, {results['failed']} failed")
        
        return results
    
    def rollback_on_error(self, filename: str) -> bool:
        """
        Rollback/cleanup on processing error
        
        Args:
            filename: File to rollback
            
        Returns:
            True if successful
        """
        try:
            logger.info(f"Rolling back {filename}")
            
            # Delete all chunks from this file in database
            success = self.vector_db.delete_by_source(filename)
            
            if success:
                logger.info(f"Successfully rolled back {filename}")
            else:
                logger.warning(f"Rollback may have been incomplete for {filename}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error during rollback of {filename}: {str(e)}")
            return False
    
    def get_processing_status(self) -> Dict:
        """
        Get current processing status
        
        Returns:
            Status dictionary
        """
        db_stats = self.vector_db.get_collection_stats()
        
        return {
            'current_stage': self.current_stage,
            'processed_files': self.processed_files,
            'failed_files': self.failed_files,
            'total_processed': len(self.processed_files),
            'total_failed': len(self.failed_files),
            'database_stats': db_stats
        }
    
    def clear_history(self):
        """Clear processing history"""
        self.processed_files = []
        self.failed_files = []
        self.current_stage = None
        logger.info("Processing history cleared")