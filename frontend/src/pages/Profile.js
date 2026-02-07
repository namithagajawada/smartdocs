import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import '../styles/Profile.css';

const Profile = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="profile-page">
      {/* Header */}
      <header className="profile-header">
        <div className="header-left">
          <div className="logo" onClick={() => navigate('/dashboard')}>
            <div className="logo-icon-small">S</div>
            <span>SmartDocs AI</span>
          </div>
        </div>
        <div className="header-right">
          <button onClick={() => navigate('/dashboard')} className="back-button">
            ← Back to Dashboard
          </button>
        </div>
      </header>

      {/* Profile Content */}
      <div className="profile-content">
        <div className="profile-card">
          <div className="profile-header-section">
            <div className="profile-avatar-large">
              {user?.name?.charAt(0) || user?.email?.charAt(0) || 'U'}
            </div>
            <h2 className="profile-name">{user?.name || 'User'}</h2>
            <p className="profile-email">{user?.email}</p>
          </div>

          <div className="profile-stats">
            <div className="stat-box">
              <div className="stat-icon">📄</div>
              <div className="stat-info">
                <div className="stat-value">{user?.document_count || 0}</div>
                <div className="stat-label">Documents Uploaded</div>
              </div>
            </div>
            <div className="stat-box">
              <div className="stat-icon">💬</div>
              <div className="stat-info">
                <div className="stat-value">{user?.query_count || 0}</div>
                <div className="stat-label">Questions Asked</div>
              </div>
            </div>
          </div>

          <div className="profile-info-section">
            <h3>Account Information</h3>
            
            <div className="info-row">
              <label>Full Name</label>
              <div className="info-value">{user?.name || 'Not set'}</div>
            </div>

            <div className="info-row">
              <label>Email Address</label>
              <div className="info-value">{user?.email}</div>
            </div>

            <div className="info-row">
              <label>Account Type</label>
              <div className="info-value">
                {user?.is_guest ? (
                  <span className="badge badge-guest">Guest</span>
                ) : (
                  <span className="badge badge-user">Registered User</span>
                )}
              </div>
            </div>

            <div className="info-row">
              <label>Member Since</label>
              <div className="info-value">
                {user?.created_at 
                  ? new Date(user.created_at).toLocaleDateString('en-US', {
                      year: 'numeric',
                      month: 'long',
                      day: 'numeric'
                    })
                  : 'N/A'}
              </div>
            </div>

            {user?.last_login && (
              <div className="info-row">
                <label>Last Login</label>
                <div className="info-value">
                  {new Date(user.last_login).toLocaleString('en-US', {
                    year: 'numeric',
                    month: 'long',
                    day: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit'
                  })}
                </div>
              </div>
            )}
          </div>

          <div className="profile-actions">
            <button onClick={handleLogout} className="logout-btn-profile">
              🚪 Logout
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Profile;