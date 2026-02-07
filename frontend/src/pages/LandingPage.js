import React from 'react';
import { useNavigate } from 'react-router-dom';
import '../styles/Landing.css';

const LandingPage = () => {
  const navigate = useNavigate();

  return (
    <div className="landing-page">
      {/* Navigation Header */}
      <header className="landing-header">
        <div className="logo-section">
          <div className="logo-icon">
            <span>S</span>
          </div>
          <span className="logo-text">SmartDocs AI</span>
        </div>
        <nav className="nav-links">
          <a href="#features">Features</a>
          <a href="#how-it-works">How It Works</a>
          <button onClick={() => navigate('/login')} className="nav-btn-login">
            Login
          </button>
          <button onClick={() => navigate('/register')} className="nav-btn-signup">
            Get Started →
          </button>
        </nav>
      </header>

      {/* Hero Section */}
      <section className="hero-section">
        <div className="hero-badge">🚀 AI-Powered Document Intelligence</div>
        <h1 className="hero-title">
          Transform Your Documents Into
          <br />
          <span className="gradient-text">Intelligent Conversations</span>
        </h1>
        <p className="hero-subtitle">
          Upload your PDFs and ask questions in natural language. SmartDocs AI
          <br />
          uses advanced AI to extract insights, provide accurate answers, and cite
          <br />
          sources instantly.
        </p>
        <div className="hero-buttons">
          <button onClick={() => navigate('/register')} className="btn-primary">
            Start Free Trial →
          </button>
          <button className="btn-secondary">Watch Demo</button>
        </div>

        {/* Stats */}
        <div className="hero-stats">
          <div className="stat-item">
            <div className="stat-number">99%</div>
            <div className="stat-label">Accuracy Rate</div>
          </div>
          <div className="stat-item">
            <div className="stat-number">&lt;2s</div>
            <div className="stat-label">Response Time</div>
          </div>
          <div className="stat-item">
            <div className="stat-number">10,000+</div>
            <div className="stat-label">Active Users</div>
          </div>
        </div>
      </section>

      {/* Trust Bar */}
      <section className="trust-bar">
        <div className="trust-item">
          <span className="trust-icon">👥</span>
          <span>10,000+ Active Users</span>
        </div>
        <div className="trust-item">
          <span className="trust-icon">⭐</span>
          <span>4.9/5 Rating</span>
        </div>
        <div className="trust-item">
          <span className="trust-icon">📊</span>
          <span>98% Customer Satisfaction</span>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="features-section">
        <div className="section-header">
          <span className="section-badge">Features</span>
          <h2 className="section-title">Everything You Need For Document Intelligence</h2>
          <p className="section-subtitle">
            Powerful features designed to help you extract maximum value from your documents
          </p>
        </div>

        <div className="features-grid">
          <div className="feature-card">
            <div className="feature-icon">🤖</div>
            <h3>AI-Powered Analysis</h3>
            <p>Advanced natural language processing to understand and extract insights from your documents</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">🔍</div>
            <h3>Multi-Document Search</h3>
            <p>Search across all your documents simultaneously with intelligent context retrieval</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">📚</div>
            <h3>Source Attribution</h3>
            <p>Every answer includes citations with document names and page numbers for verification</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">💬</div>
            <h3>Conversation Memory</h3>
            <p>Maintains context across multiple questions for more natural interactions</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">🔒</div>
            <h3>Secure & Private</h3>
            <p>Your documents are processed securely with enterprise-grade encryption</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">📤</div>
            <h3>Export & Share</h3>
            <p>Export conversations and insights in multiple formats for easy sharing</p>
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section id="how-it-works" className="how-it-works">
        <div className="section-header">
          <span className="section-badge">Process</span>
          <h2 className="section-title">How SmartDocs AI Works</h2>
        </div>

        <div className="steps-container">
          <div className="step-card">
            <div className="step-number">1</div>
            <h3>Upload Documents</h3>
            <p>Upload your PDF documents - as many as you need</p>
          </div>

          <div className="step-connector">→</div>

          <div className="step-card">
            <div className="step-number">2</div>
            <h3>AI Processing</h3>
            <p>Our AI extracts and analyzes the content</p>
          </div>

          <div className="step-connector">→</div>

          <div className="step-card">
            <div className="step-number">3</div>
            <h3>Ask Questions</h3>
            <p>Get instant answers with citations and sources</p>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="cta-section">
        <h2>Ready to Transform Your Documents?</h2>
        <p>Join thousands of teams using SmartDocs AI to unlock insights from their documents</p>
        <button onClick={() => navigate('/register')} className="cta-button">
          Get Started Now →
        </button>
        <div className="cta-features">
          <span>✓ No credit card required</span>
          <span>✓ Free trial included</span>
          <span>✓ Cancel anytime</span>
        </div>
      </section>

      {/* Footer */}
      <footer className="landing-footer">
        <div className="footer-content">
          <div className="footer-section">
            <div className="footer-logo">
              <div className="logo-icon">
                <span>S</span>
              </div>
              <span>SmartDocs AI</span>
            </div>
            <p>Transforming documents into intelligent conversations with the power of AI.</p>
          </div>

          <div className="footer-section">
            <h4>Product</h4>
            <a href="#features">Features</a>
            <a href="#pricing">Pricing</a>
            <a href="#api">API</a>
          </div>

          <div className="footer-section">
            <h4>Company</h4>
            <a href="#about">About</a>
            <a href="#blog">Blog</a>
            <a href="#contact">Contact</a>
          </div>

          <div className="footer-section">
            <h4>Legal</h4>
            <a href="#privacy">Privacy</a>
            <a href="#terms">Terms</a>
            <a href="#security">Security</a>
          </div>
        </div>

        <div className="footer-bottom">
          <p>© 2025 SmartDocs AI. All rights reserved.</p>
          <div className="footer-badge">Made with Emergent</div>
        </div>
      </footer>
    </div>
  );
};

export default LandingPage;