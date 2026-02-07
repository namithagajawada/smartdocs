"""
Q&A Engine Module
Handles question answering using OpenAI with retrieved context
"""

from openai import OpenAI
import logging
from typing import List, Dict, Optional
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QAEngine:
    """Class to generate answers using OpenAI with context"""
    
    def __init__(self, api_key: str = None):
        """
        Initialize QAEngine
        
        Args:
            api_key: OpenAI API key
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key not found")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = "gpt-3.5-turbo"
        self.max_tokens = 8000
        self.conversation_history = []
    
    def format_context(self, search_results: List[Dict]) -> str:
        """
        Format search results into context string
        
        Args:
            search_results: List of search result dictionaries
            
        Returns:
            Formatted context string
        """
        if not search_results:
            return ""
        
        context_parts = []
        
        for i, result in enumerate(search_results, 1):
            text = result.get('text', '')
            metadata = result.get('metadata', {})
            source = metadata.get('source_file', 'Unknown')
            page = metadata.get('page_number', 'N/A')
            score = result.get('relevance_score', 0)
            
            context_parts.append(
                f"[Source {i}: {source}, Page {page}, Relevance: {score:.2f}]\n{text}\n"
            )
        
        return "\n---\n".join(context_parts)
    
    def create_prompt(self, question: str, context: str, 
                     include_history: bool = True) -> List[Dict]:
        """
        Create prompt for OpenAI with system instructions and context
        
        Args:
            question: User question
            context: Retrieved context
            include_history: Whether to include conversation history
            
        Returns:
            List of messages for OpenAI API
        """
        system_message = {
            "role": "system",
            "content": """You are a helpful AI assistant that answers questions based on provided documents. 

IMPORTANT INSTRUCTIONS:
1. Answer ONLY using information from the provided context
2. Always cite your sources using the format [Source: filename, Page: X]
3. If the answer is not in the context, clearly state "I cannot find this information in the provided documents"
4. Be concise but comprehensive
5. If multiple sources support your answer, cite all relevant sources
6. Maintain a professional and helpful tone
7. For numerical data or specific facts, always include the source citation immediately after
8. If sources conflict, mention both viewpoints with their respective citations"""
        }
        
        messages = [system_message]
        
        # Add conversation history if requested
        if include_history and self.conversation_history:
            # Include last 3 exchanges for context
            recent_history = self.conversation_history[-6:]  # 3 Q&A pairs
            messages.extend(recent_history)
        
        # Add current question with context
        user_message = {
            "role": "user",
            "content": f"""Context from documents:
{context}

Question: {question}

Please answer the question using only the information from the context above. Remember to cite sources."""
        }
        
        messages.append(user_message)
        
        return messages
    
    def generate_answer(self, question: str, search_results: List[Dict],
                       max_retries: int = 3) -> Dict:
        """
        Generate answer using OpenAI
        
        Args:
            question: User question
            search_results: Retrieved search results
            max_retries: Maximum retry attempts
            
        Returns:
            Dictionary with answer and metadata
        """
        if not question or not search_results:
            return {
                'success': False,
                'error': 'Missing question or search results'
            }
        
        try:
            # Format context
            context = self.format_context(search_results)
            
            # Create prompt
            messages = self.create_prompt(question, context)
            
            # Check token count (approximate)
            total_chars = sum(len(str(msg['content'])) for msg in messages)
            if total_chars > self.max_tokens * 4:  # ~4 chars per token
                logger.warning("Prompt may exceed token limit, truncating context")
                # Truncate to top 3 results
                search_results = search_results[:3]
                context = self.format_context(search_results)
                messages = self.create_prompt(question, context)
            
            # Call OpenAI API
            logger.info(f"Generating answer for question: {question[:100]}...")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.3,  # Lower temperature for factual responses
                max_tokens=1000
            )
            
            answer = response.choices[0].message.content
            
            # Extract citations
            citations = self.extract_citations(answer)
            
            # Update conversation history
            self.conversation_history.append({
                "role": "user",
                "content": question
            })
            self.conversation_history.append({
                "role": "assistant",
                "content": answer
            })
            
            return {
                'success': True,
                'answer': answer,
                'citations': citations,
                'sources_used': [r.get('metadata', {}).get('source_file') for r in search_results],
                'num_sources': len(set([r.get('metadata', {}).get('source_file') for r in search_results])),
                'model_used': self.model,
                'tokens_used': response.usage.total_tokens
            }
            
        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def extract_citations(self, answer: str) -> List[Dict]:
        """
        Extract citations from answer text
        
        Args:
            answer: Generated answer text
            
        Returns:
            List of citation dictionaries
        """
        import re
        
        citations = []
        
        # Pattern to match [Source: filename, Page: X]
        pattern = r'\[Source:\s*([^,]+),\s*Page:\s*([^\]]+)\]'
        
        matches = re.finditer(pattern, answer)
        
        for match in matches:
            source = match.group(1).strip()
            page = match.group(2).strip()
            
            citations.append({
                'source': source,
                'page': page,
                'citation_text': match.group(0)
            })
        
        return citations
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        logger.info("Conversation history cleared")
    
    def get_history(self) -> List[Dict]:
        """
        Get conversation history
        
        Returns:
            List of conversation messages
        """
        return self.conversation_history
    
    def validate_answer_quality(self, answer: str, context: str) -> Dict:
        """
        Validate if answer uses provided context
        
        Args:
            answer: Generated answer
            context: Provided context
            
        Returns:
            Validation results
        """
        # Simple validation - check if answer contains citations
        has_citations = '[Source:' in answer
        
        # Check if answer admits uncertainty
        uncertainty_phrases = [
            "cannot find",
            "not in the provided",
            "don't have information",
            "not mentioned",
            "unclear from"
        ]
        admits_uncertainty = any(phrase in answer.lower() for phrase in uncertainty_phrases)
        
        # Check length
        is_substantial = len(answer.split()) > 10
        
        return {
            'has_citations': has_citations,
            'admits_uncertainty': admits_uncertainty,
            'is_substantial': is_substantial,
            'is_valid': has_citations or admits_uncertainty
        }