"""
User Model
Handles user data and authentication
"""

from datetime import datetime
import bcrypt


class User:
    """User model for authentication"""
    
    def __init__(self, email, password=None, name=None, _id=None):
        """
        Initialize User
        
        Args:
            email: User email
            password: Plain text password (will be hashed)
            name: User full name
            _id: MongoDB document ID
        """
        self._id = _id
        self.email = email
        self.name = name or email.split('@')[0]
        self.password_hash = None
        if password:
            self.password_hash = self.hash_password(password)
        self.created_at = datetime.utcnow()
        self.last_login = None
        self.documents = []
        self.query_history = []
    
    @staticmethod
    def hash_password(password: str) -> str:
        """
        Hash password using bcrypt
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password
        """
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """
        Verify password against hash
        
        Args:
            password: Plain text password
            password_hash: Stored password hash
            
        Returns:
            True if password matches
        """
        return bcrypt.checkpw(
            password.encode('utf-8'),
            password_hash.encode('utf-8')
        )
    
    def to_dict(self) -> dict:
        """
        Convert user to dictionary
        
        Returns:
            User dictionary
        """
        return {
            '_id': str(self._id) if self._id else None,
            'email': self.email,
            'name': self.name,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'document_count': len(self.documents),
            'query_count': len(self.query_history)
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """
        Create User from dictionary
        
        Args:
            data: User dictionary
            
        Returns:
            User instance
        """
        user = cls(
            email=data.get('email'),
            name=data.get('name'),
            _id=data.get('_id')
        )
        user.password_hash = data.get('password_hash')
        user.created_at = data.get('created_at', datetime.utcnow())
        user.last_login = data.get('last_login')
        user.documents = data.get('documents', [])
        user.query_history = data.get('query_history', [])
        return user
    
    def add_document(self, filename: str, chunks_count: int):
        """
        Add document to user's collection
        
        Args:
            filename: Document filename
            chunks_count: Number of chunks created
        """
        self.documents.append({
            'filename': filename,
            'chunks_count': chunks_count,
            'uploaded_at': datetime.utcnow().isoformat()
        })
    
    def add_query(self, question: str, answer: str, sources: list):
        """
        Add query to history
        
        Args:
            question: User question
            answer: Generated answer
            sources: List of source files used
        """
        self.query_history.append({
            'question': question,
            'answer': answer,
            'sources': sources,
            'timestamp': datetime.utcnow().isoformat()
        })
    
    def update_last_login(self):
        """Update last login timestamp"""
        self.last_login = datetime.utcnow()