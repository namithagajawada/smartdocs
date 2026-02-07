"""
PDF Processing Module
Handles extraction of text and metadata from PDF files
"""

import fitz  # PyMuPDF
import pdfplumber
import logging
from typing import Dict, List, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PDFProcessor:
    """Class to handle PDF text extraction"""
    
    def __init__(self):
        self.supported_formats = ['.pdf']
    
    def extract_text_pymupdf(self, pdf_path: str) -> Dict:
        """
        Extract text from PDF using PyMuPDF
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing extracted text and metadata
        """
        try:
            doc = fitz.open(pdf_path)
            text_by_page = {}
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                text_by_page[page_num + 1] = text
            
            metadata = {
                'total_pages': len(doc),
                'title': doc.metadata.get('title', ''),
                'author': doc.metadata.get('author', ''),
                'subject': doc.metadata.get('subject', ''),
                'keywords': doc.metadata.get('keywords', '')
            }
            
            doc.close()
            
            return {
                'success': True,
                'text_by_page': text_by_page,
                'metadata': metadata,
                'extraction_method': 'pymupdf'
            }
            
        except Exception as e:
            logger.error(f"Error extracting text with PyMuPDF: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def extract_text_pdfplumber(self, pdf_path: str) -> Dict:
        """
        Extract text from PDF using pdfplumber (fallback method)
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing extracted text and metadata
        """
        try:
            text_by_page = {}
            
            with pdfplumber.open(pdf_path) as pdf:
                for i, page in enumerate(pdf.pages):
                    text = page.extract_text()
                    if text:
                        text_by_page[i + 1] = text
                
                metadata = {
                    'total_pages': len(pdf.pages),
                    'title': pdf.metadata.get('Title', ''),
                    'author': pdf.metadata.get('Author', ''),
                }
            
            return {
                'success': True,
                'text_by_page': text_by_page,
                'metadata': metadata,
                'extraction_method': 'pdfplumber'
            }
            
        except Exception as e:
            logger.error(f"Error extracting text with pdfplumber: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def extract_text(self, pdf_path: str, filename: str) -> Dict:
        """
        Main extraction method with fallback
        
        Args:
            pdf_path: Path to the PDF file
            filename: Original filename
            
        Returns:
            Dictionary with extraction results
        """
        logger.info(f"Starting text extraction for: {filename}")
        
        # Try PyMuPDF first
        result = self.extract_text_pymupdf(pdf_path)
        
        # Fallback to pdfplumber if PyMuPDF fails
        if not result.get('success'):
            logger.info(f"PyMuPDF failed, trying pdfplumber for: {filename}")
            result = self.extract_text_pdfplumber(pdf_path)
        
        if result.get('success'):
            result['filename'] = filename
            logger.info(f"Successfully extracted text from: {filename}")
        else:
            logger.error(f"Failed to extract text from: {filename}")
        
        return result
    
    def get_pdf_metadata(self, pdf_path: str) -> Dict:
        """
        Get metadata from PDF
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary with metadata
        """
        try:
            doc = fitz.open(pdf_path)
            metadata = {
                'total_pages': len(doc),
                'title': doc.metadata.get('title', ''),
                'author': doc.metadata.get('author', ''),
                'subject': doc.metadata.get('subject', ''),
                'keywords': doc.metadata.get('keywords', ''),
                'creator': doc.metadata.get('creator', ''),
                'producer': doc.metadata.get('producer', ''),
                'creation_date': doc.metadata.get('creationDate', ''),
                'modification_date': doc.metadata.get('modDate', '')
            }
            doc.close()
            return metadata
        except Exception as e:
            logger.error(f"Error getting PDF metadata: {str(e)}")
            return {}
    
    def validate_pdf(self, pdf_path: str) -> tuple:
        """
        Validate if PDF can be opened and processed
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            doc = fitz.open(pdf_path)
            
            # Check if PDF is encrypted
            if doc.is_encrypted:
                doc.close()
                return False, "PDF is password protected"
            
            # Check if PDF has pages
            if len(doc) == 0:
                doc.close()
                return False, "PDF has no pages"
            
            doc.close()
            return True, None
            
        except Exception as e:
            return False, f"Invalid PDF file: {str(e)}"