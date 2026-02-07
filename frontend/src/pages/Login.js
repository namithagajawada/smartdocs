import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import '../styles/Auth.css';

const Login = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    const result = await login(email, password);
    
    if (result.success) {
      navigate('/dashboard');
    } else {
      setError(result.error);
    }
    
    setLoading(false);
  };

  return (
    <div className="auth-container">
      <div className="auth-background">
        <div className="gradient-circle circle-1"></div>
        <div className="gradient-circle circle-2"></div>
        <div className="gradient-circle circle-3"></div>
      </div>
      
      <div className="auth-content">
        <div className="auth-card">
          <div className="auth-header">
            <div className="logo">
              <div className="logo-icon">
                <span className="logo-letter">S</span>
              </div>
              <h1 className="logo-text">SmartDocs AI</h1>
            </div>
            <p className="tagline">Transform Your Documents Into Intelligent Conversations</p>
          </div>

          <form onSubmit={handleSubmit} className="auth-form">
            <h2 className="form-title">Welcome Back</h2>
            
            {error && (
              <div className="error-message">
                <span>⚠️</span> {error}
              </div>
            )}

            <div className="form-group">
              <label htmlFor="email">Email Address</label>
              <input
                type="email"
                id="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="Enter your email"
                required
                disabled={loading}
              />
            </div>

            <div className="form-group">
              <label htmlFor="password">Password</label>
              <input
                type="password"
                id="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter your password"
                required
                disabled={loading}
              />
            </div>

            <button
              type="submit"
              className="submit-button"
              disabled={loading}
            >
              {loading ? (
                <span className="loading-spinner">⏳ Logging in...</span>
              ) : (
                'Sign In'
              )}
            </button>

            <div className="auth-footer">
                <p>
                    Don't have an account?{' '}
                    <Link to="/register" className="auth-link">
                    Sign up for free
                    </Link>
                </p>
                <p style={{marginTop: '12px'}}>
                    <Link to="/" className="auth-link">
                    ← Back to home
                    </Link>
                </p>
                </div>
          </form>
          <div className="features-preview">
            <div className="feature-item">
              <span className="feature-icon">🤖</span>
              <span>AI-Powered Analysis</span>
            </div>
            <div className="feature-item">
              <span className="feature-icon">🔍</span>
              <span>Multi-Document Search</span>
            </div>
            <div className="feature-item">
              <span className="feature-icon">📚</span>
              <span>Source Attribution</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Login;