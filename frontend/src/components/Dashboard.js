import React, { useState, useEffect, useCallback } from 'react';
import { useAuth } from '../context/AuthContext';
import { deviceAPI } from '../services/api';
import DeviceCard from './DeviceCard';
import DeviceForm from './DeviceForm';

const Dashboard = () => {
  const { user, logout } = useAuth();
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [editingDevice, setEditingDevice] = useState(null);
  const [filter, setFilter] = useState('all'); // 'all', 'active', 'inactive'

  const fetchDevices = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const params = filter !== 'all' ? { active: filter === 'active' } : {};
      const response = await deviceAPI.getDevices(params);
      setDevices(response.data);
    } catch (err) {
      setError('Failed to load devices. Please try again.');
      console.error('Error fetching devices:', err);
    } finally {
      setLoading(false);
    }
  }, [filter]);

  useEffect(() => {
    fetchDevices();
  }, [fetchDevices]);

  const handleLogout = async () => {
    await logout();
    window.location.href = '/login';
  };

  const handleAddDevice = () => {
    setEditingDevice(null);
    setShowForm(true);
  };

  const handleEditDevice = (device) => {
    setEditingDevice(device);
    setShowForm(true);
  };

  const handleCloseForm = () => {
    setShowForm(false);
    setEditingDevice(null);
  };

  const handleFormSuccess = () => {
    fetchDevices();
  };

  const handleDeviceDelete = (deviceId) => {
    setDevices(prev => prev.filter(d => d.id !== deviceId));
  };

  const filteredDevices = devices;

  return (
    <div className="dashboard">
      <nav className="navbar">
        <div className="navbar-content">
          <div className="navbar-brand">
            <img src="/logo_wollee.png" alt="Wollee" className="navbar-logo" />
            <h1>Wollee</h1>
          </div>
          <div className="user-info">
            <span>Welcome, {user?.username || 'User'}</span>
            <button onClick={handleLogout} className="btn-logout">
              Logout
            </button>
          </div>
        </div>
      </nav>

      <div className="container">
        <div className="dashboard-header">
          <div>
            <h2>My Devices</h2>
            <p className="subtitle">Manage your Wake-on-LAN devices</p>
          </div>
          <button className="btn-add-device" onClick={handleAddDevice}>
            + Add Device
          </button>
        </div>

        <div className="filter-bar">
          <button
            className={`filter-btn ${filter === 'all' ? 'active' : ''}`}
            onClick={() => setFilter('all')}
          >
            All Devices
          </button>
          <button
            className={`filter-btn ${filter === 'active' ? 'active' : ''}`}
            onClick={() => setFilter('active')}
          >
            Active
          </button>
          <button
            className={`filter-btn ${filter === 'inactive' ? 'active' : ''}`}
            onClick={() => setFilter('inactive')}
          >
            Inactive
          </button>
        </div>

        {loading && (
          <div className="loading-container">
            <div className="spinner-large"></div>
            <p>Loading devices...</p>
          </div>
        )}

        {error && (
          <div className="error-message">
            {error}
            <button onClick={fetchDevices} className="btn-retry">
              Retry
            </button>
          </div>
        )}

        {!loading && !error && filteredDevices.length === 0 && (
          <div className="empty-state">
            <div className="empty-icon">📱</div>
            <h3>No devices yet</h3>
            <p>Add your first device to start managing Wake-on-LAN</p>
            <button className="btn-primary" onClick={handleAddDevice}>
              Add Your First Device
            </button>
          </div>
        )}

        {!loading && !error && filteredDevices.length > 0 && (
          <div className="devices-grid">
            {filteredDevices.map(device => (
              <DeviceCard
                key={device.id}
                device={device}
                onDeviceUpdate={(updatedDevice) => {
                  if (updatedDevice) {
                    handleEditDevice(updatedDevice);
                  } else {
                    fetchDevices();
                  }
                }}
                onDeviceDelete={handleDeviceDelete}
              />
            ))}
          </div>
        )}
      </div>

      {showForm && (
        <DeviceForm
          device={editingDevice}
          onClose={handleCloseForm}
          onSuccess={handleFormSuccess}
        />
      )}
    </div>
  );
};

export default Dashboard;
