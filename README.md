# SmartDocs AI - Complete Full-Stack Application

Transform your documents into intelligent conversations using AI-powered document intelligence.

## 🎯 Features

- **AI-Powered Analysis**: Advanced natural language processing to understand and extract insights
- **Multi-Document Search**: Search across all your documents simultaneously with intelligent context retrieval
- **Source Attribution**: Every answer includes citations with document names and page numbers
- **Interactive Charts**: Visual representation of source contribution
- **PDF Preview**: View relevant pages from source documents
- **Conversation Memory**: Maintains context across multiple questions
- **User Authentication**: Secure login/signup system
- **Beautiful Modern UI**: Gradient animations, glassmorphism effects, and responsive design

## 🏗️ Architecture

### Backend (Flask + Python)
- **PDF Processing**: PyMuPDF and pdfplumber for text extraction
- **Text Cleaning**: Advanced preprocessing and normalization
- **Chunking**: Intelligent text chunking with overlap
- **Embeddings**: OpenAI Ada-002 embeddings
- **Vector Database**: ChromaDB for similarity search
- **Q&A Engine**: GPT-3.5-turbo for answer generation
- **Authentication**: JWT-based auth with bcrypt password hashing

### Frontend (React)
- **Modern React**: Hooks, Context API, functional components
- **Routing**: React Router for navigation
- **Charts**: Recharts for data visualization
- **Styling**: Custom CSS with animations and gradients
- **State Management**: Context API for global state

## 📋 Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- MongoDB (optional - for user authentication)
- OpenAI API key

## 🚀 Installation & Setup

### 1. Backend Setup

```bash
cd smartdocs-ai/backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# The .env file is already configured with your API key
# If needed, you can edit backend/.env to update configurations
```

### 2. Frontend Setup

```bash
cd smartdocs-ai/frontend

# Install dependencies
npm install
```

### 3. MongoDB Setup (Optional)

If you want full user authentication features:

#### Option A: Local MongoDB
```bash
# Install MongoDB from https://www.mongodb.com/try/download/community
# Start MongoDB service
mongod

# Update backend/.env if needed:
MONGODB_URI=mongodb://localhost:27017/
```

#### Option B: MongoDB Atlas (Cloud)
1. Create account at https://www.mongodb.com/cloud/atlas
2. Create a free cluster
3. Get connection string
4. Update backend/.env:
```
MONGODB_URI=your_mongodb_atlas_connection_string
```

#### Option C: Run Without MongoDB
The application will work in guest mode without MongoDB. User features will be limited but all core document processing and Q&A features will work.

## 🎮 Running the Application

### Start Backend Server

```bash
cd smartdocs-ai/backend

# Activate virtual environment if not already active
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Run the Flask server
python app.py
```

Backend will run on `http://localhost:5000`

### Start Frontend Development Server

Open a NEW terminal window:

```bash
cd smartdocs-ai/frontend

# Start React development server
npm start
```

Frontend will automatically open in your browser at `http://localhost:3000`

## 📖 Usage Guide

### 1. Create Account
- Go to `http://localhost:3000`
- Click "Sign up for free"
- Enter your details and create account
- You'll be automatically logged in

### 2. Upload Documents
- Click on "Upload Documents" tab
- Select one or more PDF files (max 10MB each)
- Click "Upload and Process"
- Wait for processing to complete (you'll see progress)

### 3. Ask Questions
- Click on "Ask Questions" tab
- Type your question in the input box
- Press Enter or click the send button
- View the AI-generated answer with citations

### 4. View Source Attribution
- Each answer shows:
  - **Citations**: Specific references with document and page numbers
  - **Sources Used**: List of documents that contributed
  - **Contribution Chart**: Bar chart showing percentage contribution from each source

### 5. Manage Documents
- Click "My Documents" tab
- View all uploaded documents
- Delete documents you no longer need

## 🎨 UI Features

### Login/Register Page
- Animated gradient background
- Floating gradient circles
- Glassmorphism card design
- Smooth animations and transitions

### Dashboard
- Modern dark theme with purple gradients
- Stats cards showing document count and query count
- Sidebar navigation with active state
- Chat interface with typing indicators
- Color-coded messages (user vs AI)
- Interactive charts for source distribution
- Citation badges with source information

## 🔧 Configuration

### Environment Variables (backend/.env)

```env
# OpenAI API (Already configured with your key)
OPENAI_API_KEY=your_api_key_here

# MongoDB (Optional)
MONGODB_URI=mongodb://localhost:27017/
DATABASE_NAME=smartdocs_db

# JWT Settings
JWT_SECRET_KEY=your-jwt-secret
JWT_ACCESS_TOKEN_EXPIRES=3600

# Flask Settings
FLASK_ENV=development
SECRET_KEY=your-flask-secret
UPLOAD_FOLDER=uploads
MAX_FILE_SIZE=10485760

# CORS Settings
CORS_ORIGINS=http://localhost:3000,http://localhost:5000
```

## 📁 Project Structure

```
smartdocs-ai/
├── backend/
│   ├── app.py                  # Main Flask application
│   ├── models/
│   │   └── user.py            # User model
│   ├── routes/                # API routes (integrated in app.py)
│   ├── utils/
│   │   ├── pdf_processor.py   # PDF text extraction
│   │   ├── text_cleaner.py    # Text preprocessing
│   │   ├── text_chunker.py    # Text chunking
│   │   ├── embeddings.py      # Embedding generation
│   │   ├── vector_db.py       # ChromaDB interface
│   │   ├── search_engine.py   # Similarity search
│   │   ├── qa_engine.py       # Answer generation
│   │   ├── ingestion_pipeline.py  # Document processing pipeline
│   │   └── database.py        # MongoDB connection
│   ├── uploads/               # Temporary file storage
│   ├── data/chroma_db/        # Vector database storage
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # Environment variables
│
└── frontend/
    ├── public/
    │   └── index.html
    ├── src/
    │   ├── components/        # Reusable components
    │   ├── pages/
    │   │   ├── Login.js       # Login page
    │   │   ├── Register.js    # Registration page
    │   │   └── Dashboard.js   # Main dashboard
    │   ├── context/
    │   │   └── AuthContext.js # Authentication state
    │   ├── styles/
    │   │   ├── index.css      # Global styles
    │   │   ├── App.css        # App styles
    │   │   ├── Auth.css       # Auth pages styles
    │   │   └── Dashboard.css  # Dashboard styles
    │   ├── App.js             # Main app component
    │   └── index.js           # Entry point
    ├── package.json           # Node dependencies
    └── .env                   # Frontend environment variables (if needed)
```

## 🐛 Troubleshooting

### Backend Issues

**Problem**: ModuleNotFoundError
```bash
# Solution: Reinstall dependencies
pip install -r requirements.txt
```

**Problem**: OpenAI API Error
```bash
# Solution: Check your API key in backend/.env
# Verify you have credits: https://platform.openai.com/account/usage
```

**Problem**: ChromaDB Error
```bash
# Solution: Delete and recreate the database
rm -rf backend/data/chroma_db
# Restart the backend server
```

### Frontend Issues

**Problem**: npm install fails
```bash
# Solution: Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

**Problem**: CORS Error
```bash
# Solution: Check backend/.env CORS_ORIGINS includes http://localhost:3000
# Restart both servers
```

**Problem**: Cannot connect to backend
```bash
# Solution: Ensure backend is running on port 5000
# Check if REACT_APP_API_URL is set correctly (defaults to http://localhost:5000)
```

## 🔐 Security Notes

- The `.env` file contains your actual OpenAI API key
- **Never commit .env files to public repositories**
- Change JWT_SECRET_KEY and SECRET_KEY in production
- Use environment-specific API keys
- Enable HTTPS in production
- Implement rate limiting for production use

## 📊 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user

### Documents
- `POST /api/documents/upload` - Upload and process PDFs
- `GET /api/documents/list` - List all documents
- `DELETE /api/documents/delete/<filename>` - Delete document

### Query
- `POST /api/query` - Ask question about documents
- `GET /api/query/history` - Get query history

### System
- `GET /api/health` - Health check
- `GET /api/stats` - Get system statistics

## 🎯 Performance Tips

1. **Upload smaller PDFs first** to test the system
2. **Use specific questions** for better results
3. **Upload related documents together** for better context
4. **Limit to 5-10 documents** for optimal performance
5. **Monitor OpenAI usage** to manage costs

## 🆘 Support

If you encounter issues:

1. Check both backend and frontend terminals for errors
2. Verify all environment variables are set correctly
3. Ensure MongoDB is running (if using authentication)
4. Check OpenAI API key is valid and has credits
5. Try restarting both servers

## 📝 License

This project is for educational purposes.

## 🙏 Credits

Built with:
- Flask & Python
- React
- OpenAI GPT-3.5 & Embeddings
- ChromaDB
- MongoDB
- Recharts

---

**Enjoy using SmartDocs AI! 🚀**