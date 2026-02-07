"""
Text Cleaning Module
Handles preprocessing and cleaning of extracted text
"""

import re
import unicodedata
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TextCleaner:
    """Class to handle text preprocessing and cleaning"""
    
    def __init__(self):
        self.whitespace_pattern = re.compile(r'\s+')
        self.special_char_pattern = re.compile(r'[^\w\s\.,!?;:()\-\[\]{}\'\"]+')
    
    def remove_extra_whitespace(self, text: str) -> str:
        """
        Remove extra whitespace and normalize line breaks
        
        Args:
            text: Input text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Replace multiple spaces with single space
        text = self.whitespace_pattern.sub(' ', text)
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        # Normalize line breaks
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # Remove multiple consecutive line breaks
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        return text
    
    def remove_special_characters(self, text: str, keep_punctuation: bool = True) -> str:
        """
        Remove unwanted special characters
        
        Args:
            text: Input text
            keep_punctuation: Whether to keep basic punctuation
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        if keep_punctuation:
            # Remove only non-standard special characters
            text = self.special_char_pattern.sub('', text)
        else:
            # Remove all special characters except spaces
            text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
        
        return text
    
    def remove_headers_footers(self, text: str) -> str:
        """
        Remove common headers and footers patterns
        
        Args:
            text: Input text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line_stripped = line.strip()
            
            # Skip page numbers (standalone numbers or "Page X" patterns)
            if re.match(r'^(Page\s+)?\d+$', line_stripped, re.IGNORECASE):
                continue
            
            # Skip very short lines that are likely headers/footers
            if len(line_stripped) < 5:
                continue
            
            # Skip lines with only special characters
            if re.match(r'^[\W_]+$', line_stripped):
                continue
            
            cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def normalize_text(self, text: str, lowercase: bool = False) -> str:
        """
        Normalize text encoding and optionally convert to lowercase
        
        Args:
            text: Input text
            lowercase: Whether to convert to lowercase
            
        Returns:
            Normalized text
        """
        if not text:
            return ""
        
        # Normalize unicode characters
        text = unicodedata.normalize('NFKD', text)
        
        # Remove non-ASCII characters that couldn't be normalized
        text = text.encode('ascii', 'ignore').decode('ascii')
        
        # Convert to lowercase if requested
        if lowercase:
            text = text.lower()
        
        return text
    
    def remove_urls(self, text: str) -> str:
        """
        Remove URLs from text
        
        Args:
            text: Input text
            
        Returns:
            Text without URLs
        """
        if not text:
            return ""
        
        # Pattern to match URLs
        url_pattern = re.compile(
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        )
        
        text = url_pattern.sub('', text)
        
        return text
    
    def remove_emails(self, text: str) -> str:
        """
        Remove email addresses from text
        
        Args:
            text: Input text
            
        Returns:
            Text without emails
        """
        if not text:
            return ""
        
        # Pattern to match emails
        email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        
        text = email_pattern.sub('', text)
        
        return text
    
    def clean_text(self, text: str, 
                   remove_headers: bool = True,
                   remove_urls_emails: bool = False,
                   normalize: bool = True,
                   lowercase: bool = False) -> str:
        """
        Master cleaning function that applies all cleaning steps
        
        Args:
            text: Input text
            remove_headers: Whether to remove headers/footers
            remove_urls_emails: Whether to remove URLs and emails
            normalize: Whether to normalize text
            lowercase: Whether to convert to lowercase
            
        Returns:
            Fully cleaned text
        """
        if not text or not isinstance(text, str):
            return ""
        
        logger.info(f"Cleaning text of length: {len(text)}")
        
        # Apply cleaning steps in sequence
        cleaned = text
        
        # Remove URLs and emails if requested
        if remove_urls_emails:
            cleaned = self.remove_urls(cleaned)
            cleaned = self.remove_emails(cleaned)
        
        # Remove headers and footers
        if remove_headers:
            cleaned = self.remove_headers_footers(cleaned)
        
        # Remove extra whitespace
        cleaned = self.remove_extra_whitespace(cleaned)
        
        # Remove unwanted special characters
        cleaned = self.remove_special_characters(cleaned, keep_punctuation=True)
        
        # Normalize text
        if normalize:
            cleaned = self.normalize_text(cleaned, lowercase=lowercase)
        
        # Final whitespace cleanup
        cleaned = self.remove_extra_whitespace(cleaned)
        
        logger.info(f"Cleaned text length: {len(cleaned)}")
        
        return cleaned
    
    def clean_text_by_page(self, text_by_page: dict, **kwargs) -> dict:
        """
        Clean text for multiple pages
        
        Args:
            text_by_page: Dictionary of page_number: text
            **kwargs: Arguments to pass to clean_text
            
        Returns:
            Dictionary of cleaned text by page
        """
        cleaned_pages = {}
        
        for page_num, text in text_by_page.items():
            cleaned_pages[page_num] = self.clean_text(text, **kwargs)
        
        return cleaned_pages