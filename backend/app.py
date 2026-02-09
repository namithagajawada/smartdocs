"""
SmartDocs AI - Main Flask Application
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity
)
from werkzeug.utils import secure_filename
import os
import logging
from datetime import timedelta
from dotenv import load_dotenv

# Import utilities
from utils.vector_db import VectorDatabase
from utils.embeddings import EmbeddingGenerator
from utils.search_engine import SearchEngine
from utils.qa_engine import QAEngine
from utils.ingestion_pipeline import DocumentIngestion
from utils.database import get_db
from models.user import User

from datetime import datetime
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key')
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_FILE_SIZE', 10485760))  # 10MB

# Enable CORS
CORS(app, resources={
    r"/*": {
        "origins": os.getenv('CORS_ORIGINS', 'http://localhost:3000').split(','),
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Initialize JWT
jwt = JWTManager(app)

# Create upload directory
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize components
vector_db = VectorDatabase(persist_directory="data/chroma_db")
vector_db.create_collection(reset=True)

embedding_gen = EmbeddingGenerator()
search_engine = SearchEngine(vector_db, embedding_gen)
qa_engine = QAEngine()
ingestion_pipeline = DocumentIngestion(vector_db, embedding_gen)

# Get database instance
db = get_db()


# ==================== AUTH ROUTES ====================

@app.route('/api/auth/register', methods=['POST'])
def register():
    try:
        data = request.get_json(force=True)

        logger.info(f"Register payload received: {data}")

        email = data.get('email')
        password = data.get('password')
        name = data.get('name', '')

        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400

        if not db.is_connected():
            return jsonify({'error': 'Database not available'}), 503

        existing_user = db.users_collection.find_one({'email': email})
        if existing_user:
            return jsonify({'error': 'User already exists'}), 409

        user = User(
            email=email,
            password=password,
            name=name
        )

        user_dict = {
            'email': user.email,
            'name': user.name,
            'password_hash': user.password_hash,
            'created_at': user.created_at,
            'last_login': None,
            'documents': [],
            'query_history': []
        }

        db.users_collection.insert_one(user_dict)

        access_token = create_access_token(identity=email)

        return jsonify({
            'message': 'User registered successfully',
            'access_token': access_token,
            'user': user.to_dict()
        }), 201

    except Exception as e:
        logger.error(f"Registration error FULL: {str(e)}")
        return jsonify({'error': str(e)}), 500



@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password required'}), 400
        
        # Check if running without MongoDB
        if not db.is_connected():
            # Return a guest token for demo purposes
            access_token = create_access_token(identity='guest@demo.com')
            return jsonify({
                'message': 'Logged in as guest',
                'access_token': access_token,
                'user': {
                    'email': 'guest@demo.com',
                    'name': 'Guest User',
                    'is_guest': True
                }
            }), 200
        
        # Find user
        user_data = db.users_collection.find_one({'email': data['email']})
        
        if not user_data:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Verify password
        if not User.verify_password(data['password'], user_data['password_hash']):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Update last login
        from datetime import datetime
        db.users_collection.update_one(
            {'email': data['email']},
            {'$set': {'last_login': datetime.utcnow()}}
        )
        
        # Create user object
        user = User.from_dict(user_data)
        
        # Create access token
        access_token = create_access_token(identity=user.email)
        
        logger.info(f"User logged in: {user.email}")
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({'error': 'Login failed'}), 500


@app.route('/api/auth/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current user info"""
    try:
        email = get_jwt_identity()
        
        if not db.is_connected() or email == 'guest@demo.com':
            return jsonify({
                'email': 'guest@demo.com',
                'name': 'Guest User',
                'is_guest': True
            }), 200
        
        user_data = db.users_collection.find_one({'email': email})
        
        if not user_data:
            return jsonify({'error': 'User not found'}), 404
        
        user = User.from_dict(user_data)
        
        return jsonify(user.to_dict()), 200
        
    except Exception as e:
        logger.error(f"Get user error: {str(e)}")
        return jsonify({'error': 'Failed to get user'}), 500


# ==================== DOCUMENT ROUTES ====================

@app.route('/api/documents/upload', methods=['POST'])
@jwt_required()
def upload_documents():
    """Upload and process PDF documents"""
    try:
        if 'files' not in request.files:
            return jsonify({'error': 'No files provided'}), 400
        
        files = request.files.getlist('files')
        
        if not files or files[0].filename == '':
            return jsonify({'error': 'No files selected'}), 400
        
        # Validate and save files
        saved_files = []
        
        for file in files:
            if file and file.filename.endswith('.pdf'):
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                saved_files.append((filepath, filename))
        
        if not saved_files:
            return jsonify({'error': 'No valid PDF files provided'}), 400
        
        # Process documents
        logger.info(f"Processing {len(saved_files)} documents")
        results = ingestion_pipeline.process_multiple_documents(saved_files)
        # Update user's document list (if not guest)
        email = get_jwt_identity()
        if db.is_connected() and email != 'guest@demo.com':
            

            for file_result in results['file_results']:
                db.users_collection.update_one(
                    {'email': email},
                    {'$push': {
                        'documents': {
                            'filename': file_result['filename'],
                            'status': 'processed' if file_result['success'] else 'uploaded',
                            'chunks_count': file_result.get('chunks', 0),
                            'uploaded_at': datetime.utcnow().isoformat()
                        }
                    }}
                )


        # Update user's document list (if not guest)
        #email = get_jwt_identity()
        #if db.is_connected() and email != 'guest@demo.com':
            # for file_result in results['file_results']:
            #     if file_result['success']:
            #         db.users_collection.update_one(
            #             {'email': email},
            #             {'$push': {
            #                 'documents': {
            #                     'filename': file_result['filename'],
            #                     'chunks_count': file_result.get('chunks', 0),
            #                     'uploaded_at': User().created_at.isoformat()
            #                 }
            #             }}
            #         )
            
        
        # Clean up uploaded files
        for filepath, _ in saved_files:
            try:
                os.remove(filepath)
            except:
                pass
        
        logger.info(f"Upload complete: {results['successful']} successful")
        
        return jsonify({
            'message': 'Documents processed successfully',
            'results': results
        }), 200
        
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500


#@app.route('/api/documents/list', methods=['GET'])
#@jwt_required()
# def list_documents():
#     """List all processed documents"""
#     try:
#         stats = vector_db.get_collection_stats()
        
#         return jsonify({
#             'total_documents': stats.get('total_documents', 0),
#             'unique_sources': stats.get('unique_sources', 0),
#             'sources': stats.get('sources', [])
#         }), 200
        
#     except Exception as e:
#         logger.error(f"List documents error: {str(e)}")
#         return jsonify({'error': 'Failed to list documents'}), 500
@app.route('/api/documents/list', methods=['GET'])
@jwt_required()
def list_documents():
    try:
        email = get_jwt_identity()

        if not db.is_connected() or email == 'guest@demo.com':
            return jsonify({
                'documents': [],
                'total_documents': 0
            }), 200

        user = db.users_collection.find_one({'email': email})

        documents = user.get('documents', []) if user else []

        return jsonify({
            'documents': documents,
            'total_documents': len(documents)
        }), 200

    except Exception as e:
        logger.error(f"List documents error: {str(e)}")
        return jsonify({'error': 'Failed to list documents'}), 500



@app.route('/api/documents/delete/<filename>', methods=['DELETE'])
@jwt_required()
def delete_document(filename):
    """Delete a document and its chunks"""
    try:
        success = vector_db.delete_by_source(filename)
        
        if success:
            # Update user's document list
            email = get_jwt_identity()
            if db.is_connected() and email != 'guest@demo.com':
                db.users_collection.update_one(
                    {'email': email},
                    {'$pull': {'documents': {'filename': filename}}}
                )
            
            return jsonify({'message': f'Document {filename} deleted'}), 200
        else:
            return jsonify({'error': 'Failed to delete document'}), 500
        
    except Exception as e:
        logger.error(f"Delete document error: {str(e)}")
        return jsonify({'error': 'Failed to delete document'}), 500


# ==================== QUERY ROUTES ====================

@app.route('/api/query', methods=['POST'])
@jwt_required()
def query_documents():
    """Query documents and get answer"""
    try:
        data = request.get_json()
        
        if not data or not data.get('question'):
            return jsonify({'error': 'Question required'}), 400
        
        question = data['question']
        top_k = data.get('top_k', 5)
        
        logger.info(f"Processing query: {question[:100]}")
        
        # Search for relevant chunks
        search_results = search_engine.search_similar_chunks(
            query=question,
            top_k=top_k
        )
        
        if not search_results:
            return jsonify({
                'answer': 'I could not find relevant information in the uploaded documents to answer this question.',
                'sources': [],
                'citations': []
            }), 200
        
        # Generate answer
        qa_result = qa_engine.generate_answer(question, search_results)
        
        if not qa_result.get('success'):
            return jsonify({'error': 'Failed to generate answer'}), 500
        
        # Get source distribution
        source_dist = search_engine.get_source_distribution(search_results)
        
        # Save query to history
        email = get_jwt_identity()
        if db.is_connected() and email != 'guest@demo.com':
            db.users_collection.update_one(
                {'email': email},
                {'$push': {
                    'query_history': {
                        'question': question,
                        'answer': qa_result['answer'],
                        'sources': qa_result['sources_used'],
                        'timestamp': User().created_at.isoformat()
                    }
                }}
            )
        
        response = {
            'question': question,
            'answer': qa_result['answer'],
            'citations': qa_result['citations'],
            'sources': qa_result['sources_used'],
            'num_sources': qa_result['num_sources'],
            'source_distribution': source_dist,
            'search_results': search_results,
            'tokens_used': qa_result.get('tokens_used', 0)
        }
        
        logger.info(f"Query completed successfully")
        
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"Query error: {str(e)}")
        return jsonify({'error': f'Query failed: {str(e)}'}), 500


@app.route('/api/query/history', methods=['GET'])
@jwt_required()
def get_query_history():
    """Get user's query history"""
    try:
        email = get_jwt_identity()
        
        if not db.is_connected() or email == 'guest@demo.com':
            return jsonify({'history': []}), 200
        
        user_data = db.users_collection.find_one({'email': email})
        
        if not user_data:
            return jsonify({'history': []}), 200
        
        history = user_data.get('query_history', [])
        
        # Return last 50 queries
        return jsonify({'history': history[-50:]}), 200
        
    except Exception as e:
        logger.error(f"Get history error: {str(e)}")
        return jsonify({'error': 'Failed to get history'}), 500


# ==================== SYSTEM ROUTES ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Check OpenAI connection
        openai_ok = embedding_gen.test_connection()
        
        # Check vector database
        db_stats = vector_db.get_collection_stats()
        db_ok = db_stats.get('exists', False)
        
        # Check MongoDB
        mongo_ok = db.is_connected()
        
        return jsonify({
            'status': 'healthy' if (openai_ok and db_ok) else 'degraded',
            'openai': 'connected' if openai_ok else 'disconnected',
            'vector_db': 'connected' if db_ok else 'disconnected',
            'mongodb': 'connected' if mongo_ok else 'disconnected',
            'total_documents': db_stats.get('total_documents', 0)
        }), 200
        
    except Exception as e:
        logger.error(f"Health check error: {str(e)}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500


@app.route('/api/stats', methods=['GET'])
@jwt_required()
def get_stats():
    """Get system statistics"""
    try:
        db_stats = vector_db.get_collection_stats()
        
        return jsonify({
            'total_documents': db_stats.get('total_documents', 0),
            'unique_sources': db_stats.get('unique_sources', 0),
            'sources': db_stats.get('sources', [])
        }), 200
        
    except Exception as e:
        logger.error(f"Get stats error: {str(e)}")
        return jsonify({'error': 'Failed to get stats'}), 500


@app.route('/')
def index():
    """Root endpoint"""
    return jsonify({
        'message': 'SmartDocs AI API',
        'version': '1.0.0',
        'endpoints': {
            'auth': '/api/auth/*',
            'documents': '/api/documents/*',
            'query': '/api/query',
            'health': '/api/health'
        }
    })


# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    logger.info("Starting SmartDocs AI API server...")
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=os.getenv('FLASK_ENV') == 'development'
    )