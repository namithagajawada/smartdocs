import React, { useState, useEffect, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import '../styles/Dashboard.css';
import { useNavigate } from 'react-router-dom';
const Dashboard = () => {
  const { user, logout, API_URL } = useAuth();
  const [documents, setDocuments] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [question, setQuestion] = useState('');
  const [chatHistory, setChatHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState(null);
  const [activeTab, setActiveTab] = useState('upload');
  const [selectedFiles, setSelectedFiles] = useState([]);
  
  const fileInputRef = useRef(null);
  const chatEndRef = useRef(null);
  const navigate = useNavigate();
  useEffect(() => {
    fetchDocuments();
    fetchStats();
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [chatHistory]);

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const fetchDocuments = async () => {
  try {
    const response = await axios.get(`${API_URL}/api/documents/list`, {
      headers: {
        Authorization: `Bearer ${user?.access_token}`
      }
    });

    setDocuments(response.data.documents || []);
  } catch (error) {
    console.error('Error fetching documents:', error);
  }
};


  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/stats`);
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  // const handleFileSelect = (e) => {
  //   const files = Array.from(e.target.files);
  //   setSelectedFiles(files);
  // };

  const handleFileSelect = (e) => {
  const files = Array.from(e.target.files);

  setSelectedFiles(prevFiles => {
    const existingNames = prevFiles.map(f => f.name);
    const newFiles = files.filter(f => !existingNames.includes(f.name));
    return [...prevFiles, ...newFiles];
  });
};



    // const handleUpload = async () => {
    // if (selectedFiles.length === 0) {
    //     alert('Please select files to upload');
    //     return;
    // }

    // console.log(`Uploading ${selectedFiles.length} files...`); // Debug log

    // setUploading(true);
    // const formData = new FormData();
    
    // // Append each file with the SAME field name 'files'
    // selectedFiles.forEach((file, index) => {
    //     console.log(`Adding file ${index + 1}: ${file.name}`); // Debug log
    //     formData.append('files', file);
    // });

    // try {
    //     console.log('Sending to:', `${API_URL}/api/documents/upload`); // Debug log
        
    //     const response = await axios.post(
    //     `${API_URL}/api/documents/upload`, 
    //     formData,
    //     {
    //         headers: {
    //         'Content-Type': 'multipart/form-data'
    //         },
    //         timeout: 300000 // 5 minutes timeout for large files
    //     }
    //     );

    //     console.log('Upload response:', response.data); // Debug log

    //     const { results } = response.data;
        
    //     const totalChunks = data.file_results
    //       ?.filter(f => f.success)
    //       ?.reduce((sum, f) => sum + (f.chunks || 0), 0);

    //     alert(
    //       `Successfully processed ${data.successful} of ${data.total_files} documents!\n` +
    //       `Total chunks created: ${totalChunks}`
    //     );
        
    //     setSelectedFiles([]);
    //     if (fileInputRef.current) {
    //     fileInputRef.current.value = '';
    //     }
        
    //     fetchDocuments();
    //     fetchStats();
    //     setActiveTab('query');
        
    // } catch (error) {
    //     console.error('Upload error:', error); // Debug log
    //     console.error('Error response:', error.response); // Debug log
        
    //     let errorMessage = 'Upload failed: ';
        
    //     if (error.response) {
    //     errorMessage += error.response.data?.error || error.response.statusText;
    //     } else if (error.request) {
    //     errorMessage += 'Cannot connect to server. Is backend running on port 5000?';
    //     } else {
    //     errorMessage += error.message;
    //     }
        
    //     alert(errorMessage);
    // } finally {
    //     setUploading(false);
    // }
    // };

    //second

//      const handleUpload = async () => {
//   if (selectedFiles.length === 0) {
//     alert('Please select files to upload');
//     return;
//   }

//   setUploading(true);
//   const formData = new FormData();

//   selectedFiles.forEach(file => {
//     formData.append('files', file);
//   });

//   try {
//     const response = await axios.post(
//       `${API_URL}/api/documents/upload`,
//       formData,
//       {
//         headers: { 'Content-Type': 'multipart/form-data' },
//         timeout: 300000
//       }
//     );

//     console.log('Upload response:', response.data);

//     // ✅ ALWAYS define data first
//     const data = response.data || {};

//     // ✅ Support both backend formats safely
//     const results =
//       Array.isArray(data.results)
//         ? data.results
//         : Array.isArray(data.file_results)
//           ? data.file_results
//           : [];

//     if (results.length === 0) {
//       alert('Upload completed, but no files were processed.');
//       return;
//     }

//     const successfulFiles = results.filter(
//       r => r.status === 'success' || r.success === true
//     );

//     const totalChunks = successfulFiles.reduce(
//       (sum, r) => sum + (r.chunks_created || r.chunks || 0),
//       0
//     );

//     alert(
//       `Successfully processed ${successfulFiles.length} of ${results.length} documents!\n` +
//       `Total chunks created: ${totalChunks}`
//     );

//     setSelectedFiles([]);
//     if (fileInputRef.current) fileInputRef.current.value = '';

//     fetchDocuments();
//     fetchStats();
//     setActiveTab('query');

//   } catch (error) {
//     console.error('Upload error:', error);

//     let errorMessage = 'Upload failed: ';
//     if (error.response) {
//       errorMessage += error.response.data?.error || error.response.statusText;
//     } else if (error.request) {
//       errorMessage += 'Cannot connect to server. Is backend running on port 5000?';
//     } else {
//       errorMessage += error.message;
//     }

//     alert(errorMessage);
//   } finally {
//     setUploading(false);
//   }
// };

//ignored open  ai working
const handleUpload = async () => {
  if (selectedFiles.length === 0) {
    alert('Please select files to upload');
    return;
  }

  setUploading(true);
  const formData = new FormData();

  selectedFiles.forEach(file => {
    formData.append('files', file);
  });

  try {
    const response = await axios.post(
      `${API_URL}/api/documents/upload`,
      formData,
      {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 300000
      }
    );

    const data = response.data;
    const results = data.results || {};

    const total = results.total_files || 0;
    const success = results.successful || 0;
    const failed = results.failed || 0;

    let message = `Upload completed.\n\nSuccessful: ${success}\nFailed: ${failed}`;

    if (failed > 0) {
      message += `\n\n⚠️ Files were uploaded but processing failed (likely API quota issue).`;
    }

    alert(message);

    // Reset UI
    setSelectedFiles([]);
    if (fileInputRef.current) fileInputRef.current.value = '';

    // Refresh lists
    fetchDocuments();
    fetchStats();

    if (success > 0) {
      setActiveTab('documents');
    }

  } catch (error) {
    let errorMessage = 'Upload failed: ';
    if (error.response) {
      errorMessage += error.response.data?.error || error.response.statusText;
    } else if (error.request) {
      errorMessage += 'Cannot connect to server. Is backend running?';
    } else {
      errorMessage += error.message;
    }
    alert(errorMessage);
  } finally {
    setUploading(false);
  }
};



  const handleQuery = async (e) => {
    e.preventDefault();
    if (!question.trim()) return;

    const userQuestion = question;
    setQuestion('');
    setLoading(true);

    // Add user question to chat
    setChatHistory(prev => [...prev, {
      type: 'question',
      content: userQuestion,
      timestamp: new Date()
    }]);

    try {
      const response = await axios.post(`${API_URL}/api/query`, {
        question: userQuestion,
        top_k: 5
      });

      // Add answer to chat
      setChatHistory(prev => [...prev, {
        type: 'answer',
        content: response.data.answer,
        citations: response.data.citations,
        sources: response.data.sources,
        sourceDistribution: response.data.source_distribution,
        searchResults: response.data.search_results,
        timestamp: new Date()
      }]);
    } catch (error) {
      console.error('Error querying:', error);
      setChatHistory(prev => [...prev, {
        type: 'error',
        content: 'Failed to get answer: ' + (error.response?.data?.error || 'Unknown error'),
        timestamp: new Date()
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteDocument = async (filename) => {
    if (!window.confirm(`Delete ${filename}?`)) return;

    try {
      await axios.delete(`${API_URL}/api/documents/delete/${filename}`);
      alert('Document deleted successfully');
      fetchDocuments();
      fetchStats();
    } catch (error) {
      console.error('Error deleting document:', error);
      alert('Failed to delete document');
    }
  };

  const renderSourceDistribution = (sourceDistribution) => {
    if (!sourceDistribution) return null;

    const data = Object.entries(sourceDistribution).map(([source, stats]) => ({
      name: source.length > 20 ? source.substring(0, 20) + '...' : source,
      contribution: stats.percentage,
      relevance: (stats.avg_relevance * 100).toFixed(1)
    }));

    return (
      <div className="source-chart">
        <h4>📊 Source Contribution</h4>
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="contribution" fill="#6366f1" name="Contribution %" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    );
  };

  const renderChatMessage = (msg, index) => {
    if (msg.type === 'question') {
      return (
        <div key={index} className="chat-message user-message">
          <div className="message-avatar">👤</div>
          <div className="message-content">
            <div className="message-text">{msg.content}</div>
            <div className="message-time">
              {msg.timestamp.toLocaleTimeString()}
            </div>
          </div>
        </div>
      );
    }

    if (msg.type === 'answer') {
      return (
        <div key={index} className="chat-message ai-message">
          <div className="message-avatar">🤖</div>
          <div className="message-content">
            <div className="message-text">{msg.content}</div>
            
            {msg.citations && msg.citations.length > 0 && (
              <div className="citations">
                <h4>📚 Citations:</h4>
                <div className="citation-list">
                  {msg.citations.map((citation, i) => (
                    <div key={i} className="citation-badge">
                      <span className="citation-icon">📄</span>
                      <span>{citation.source} (Page {citation.page})</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {msg.sources && msg.sources.length > 0 && (
              <div className="sources-used">
                <h4>📑 Sources Used:</h4>
                <div className="source-tags">
                  {[...new Set(msg.sources)].map((source, i) => (
                    <span key={i} className="source-tag">{source}</span>
                  ))}
                </div>
              </div>
            )}

            {msg.sourceDistribution && renderSourceDistribution(msg.sourceDistribution)}

            <div className="message-time">
              {msg.timestamp.toLocaleTimeString()}
            </div>
          </div>
        </div>
      );
    }

    if (msg.type === 'error') {
      return (
        <div key={index} className="chat-message error-message">
          <div className="message-content">
            <div className="message-text">⚠️ {msg.content}</div>
          </div>
        </div>
      );
    }

    return null;
  };

  return (
    <div className="dashboard">
      {/* Header */}
      <header className="dashboard-header">
        <div className="header-left">
            <div className="logo">
            <div className="logo-icon-small">S</div>
            <span>SmartDocs AI</span>
            </div>
        </div>
        <div className="header-right">
            <div className="user-info" onClick={() => navigate('/profile')} style={{cursor: 'pointer'}}>
            <span className="user-avatar">{user?.name?.charAt(0) || 'U'}</span>
            <span className="user-name">{user?.name || user?.email}</span>
            </div>
            <button onClick={logout} className="logout-button">
            🚪 Logout
            </button>
        </div>
        </header>

      {/* Stats Bar */}
      {stats && (
        <div className="stats-bar">
          <div className="stat-card">
            <div className="stat-icon">📚</div>
            <div className="stat-info">
              <div className="stat-value">{documents.length}</div>
              <div className="stat-label">Total Chunks</div>
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-icon">📄</div>
            <div className="stat-info">
              <div className="stat-value">{stats.unique_sources}</div>
              <div className="stat-label">Documents</div>
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-icon">💬</div>
            <div className="stat-info">
              <div className="stat-value">{chatHistory.filter(m => m.type === 'question').length}</div>
              <div className="stat-label">Queries</div>
            </div>
          </div>
        </div>
      )}

      {/* Main Content */}
      <div className="dashboard-content">
        {/* Sidebar */}
        <aside className="sidebar">
          <div className="tab-buttons">
            <button
              className={`tab-button ${activeTab === 'upload' ? 'active' : ''}`}
              onClick={() => setActiveTab('upload')}
            >
              <span>📤</span>
              Upload Documents
            </button>
            <button
              className={`tab-button ${activeTab === 'query' ? 'active' : ''}`}
              onClick={() => setActiveTab('query')}
            >
              <span>💬</span>
              Ask Questions
            </button>
            <button
              className={`tab-button ${activeTab === 'documents' ? 'active' : ''}`}
              onClick={() => setActiveTab('documents')}
            >
              <span>📁</span>
              My Documents
            </button>
          </div>

          {activeTab === 'documents' && (
            <div className="documents-list">
              <h3>Uploaded Documents</h3>
              {documents.length === 0 ? (
                <p className="empty-state">No documents uploaded yet</p>
              ) : (
                <ul>
                  {documents.map((doc, index) => (
                    <li key={index} className="document-item">
                      <span>📄 {doc.filename}</span>
                      <span className="status">
                        {doc.status === 'processed' ? '✅ Processed' : '📤 Uploaded'}
                      </span>
                    </li>
                  ))}


                  {/* {documents.map((doc, index) => (
                    <li key={index} className="document-item">
                      <span className="doc-icon">📄</span>
                      <span className="doc-name" title={doc}>{doc}</span>
                      <button
                        className="delete-btn"
                        onClick={() => handleDeleteDocument(doc)}
                        title="Delete document"
                      >
                        🗑️
                      </button>
                    </li>
                  ))} */}
                </ul>
              )}
            </div>
          )}
        </aside>

        {/* Main Area */}
        <main className="main-area">
          {activeTab === 'upload' && (
            <div className="upload-section">
              <div className="upload-card">
                <div className="upload-header">
                  <h2>Upload PDF Documents</h2>
                  <p>Upload your PDF files to start asking questions</p>
                </div>

                <div className="file-upload-area">
                  <input
                    type="file"
                    ref={fileInputRef}
                    onChange={handleFileSelect}
                    accept=".pdf"
                    multiple
                    className="file-input"
                    id="file-input"
                  />
                  <label htmlFor="file-input" className="file-input-label">
                    <div className="upload-icon">📁</div>
                    <p className="upload-text">Click to select PDF files</p>
                    <p className="upload-hint">or drag and drop</p>
                  </label>
                </div>

                {selectedFiles.length > 0 && (
                  <div className="selected-files">
                    <h3>Selected Files ({selectedFiles.length})</h3>
                    <ul>
                      {selectedFiles.map((file, index) => (
                        <li key={index}>
                          <span>📄 {file.name}</span>
                          <span className="file-size">
                            {(file.size / 1024 / 1024).toFixed(2)} MB
                          </span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                <button
                  onClick={handleUpload}
                  disabled={uploading || selectedFiles.length === 0}
                  className="upload-button"
                >
                  {uploading ? '⏳ Processing...' : '🚀 Upload and Process'}
                </button>

                <div className="upload-info">
                  <div className="info-item">
                    <span className="info-icon">✓</span>
                    <span>Maximum file size: 10MB per file</span>
                  </div>
                  <div className="info-item">
                    <span className="info-icon">✓</span>
                    <span>Supports multiple PDF uploads</span>
                  </div>
                  <div className="info-item">
                    <span className="info-icon">✓</span>
                    <span>AI-powered text extraction</span>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'query' && (
            <div className="query-section">
              <div className="chat-container">
                <div className="chat-messages">
                  {chatHistory.length === 0 ? (
                    <div className="empty-chat">
                      <div className="empty-icon">💬</div>
                      <h3>Start a Conversation</h3>
                      <p>Ask questions about your uploaded documents</p>
                      <div className="example-questions">
                        <h4>Example questions:</h4>
                        <div className="example-q">What are the main topics discussed?</div>
                        <div className="example-q">Summarize the key findings</div>
                        <div className="example-q">What does the document say about...?</div>
                      </div>
                    </div>
                  ) : (
                    <>
                      {chatHistory.map((msg, index) => renderChatMessage(msg, index))}
                      {loading && (
                        <div className="chat-message ai-message loading">
                          <div className="message-avatar">🤖</div>
                          <div className="message-content">
                            <div className="typing-indicator">
                              <span></span>
                              <span></span>
                              <span></span>
                            </div>
                          </div>
                        </div>
                      )}
                      <div ref={chatEndRef} />
                    </>
                  )}
                </div>

                <form onSubmit={handleQuery} className="chat-input-form">
                  <input
                    type="text"
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    placeholder="Ask a question about your documents..."
                    disabled={loading || documents.length === 0}
                    className="chat-input"
                  />
                  <button
                    type="submit"
                    disabled={loading || !question.trim() || documents.length === 0}
                    className="send-button"
                  >
                    {loading ? '⏳' : '📤'}
                  </button>
                </form>

                {documents.length === 0 && (
                  <div className="no-documents-warning">
                    ⚠️ Please upload documents first to start asking questions
                  </div>
                )}
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
};

export default Dashboard;