"""
Database Connection Helper
Handles MongoDB connection and operations
"""

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import logging
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Database:
    """MongoDB database connection manager"""
    
    _instance = None
    
    def __new__(cls):
        """Singleton pattern for database connection"""
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            cls._instance.initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize database connection"""
        if self.initialized:
            return
        
        self.client = None
        self.db = None
        self.users_collection = None
        self.connect()
        self.initialized = True
    
    def connect(self):
        """Connect to MongoDB"""
        try:
            # Get connection string from environment
            mongo_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
            db_name = os.getenv('DATABASE_NAME', 'smartdocs_db')
            
            logger.info(f"Connecting to MongoDB at {mongo_uri}")
            
            self.client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
            
            # Test connection
            self.client.admin.command('ping')
            
            self.db = self.client[db_name]
            self.users_collection = self.db['users']
            
            # Create indexes
            self.users_collection.create_index('email', unique=True)
            
            logger.info(f"Successfully connected to MongoDB database: {db_name}")
            
        except ConnectionFailure as e:
            logger.error(f"Failed to connect to MongoDB: {str(e)}")
            logger.info("Running without MongoDB - user features will be disabled")
            self.client = None
            self.db = None
            self.users_collection = None
        except Exception as e:
            logger.error(f"Error setting up MongoDB: {str(e)}")
            self.client = None
            self.db = None
            self.users_collection = None
    
    def is_connected(self) -> bool:
        """Check if database is connected"""
        return self.client is not None and self.users_collection is not None
    
    def get_users_collection(self):
        """Get users collection"""
        if not self.is_connected():
            raise Exception("Database not connected")
        return self.users_collection
    
    def close(self):
        """Close database connection"""
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")


# Global database instance
db_instance = Database()


def get_db():
    """Get database instance"""
    return db_instance