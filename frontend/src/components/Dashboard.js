import React from 'react';
import { useAuth } from '../context/AuthContext';

const Dashboard = () => {
  const { user, logout } = useAuth();

  const handleLogout = async () => {
    await logout();
    window.location.href = '/login';
  };

  return (
    <div className="dashboard">
      <nav className="navbar">
        <div className="navbar-content">
          <h1>Wollee</h1>
          <div className="user-info">
            <span>Welcome, {user?.username || 'User'}</span>
            <button onClick={handleLogout} className="btn-logout">
              Logout
            </button>
          </div>
        </div>
      </nav>

      <div className="container">
        <div className="welcome-message">
          <h2>Welcome to Wollee!</h2>
          <p>Your Wake-on-LAN management dashboard</p>
          <p style={{ marginTop: '20px', color: '#999' }}>
            Device management features coming in v0.4-v0.5
          </p>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
