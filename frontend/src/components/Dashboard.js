import React, { useState, useEffect, useCallback, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import { deviceAPI } from '../services/api';
import DeviceCard from './DeviceCard';
import DeviceForm from './DeviceForm';

// How often the dashboard re-checks which devices are online (while the tab is visible)
const STATUS_REFRESH_MS = 30000;

const Dashboard = () => {
  const { user, logout } = useAuth();
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [editingDevice, setEditingDevice] = useState(null);
  const [filter, setFilter] = useState('all'); // 'all', 'active', 'inactive'
  const [statuses, setStatuses] = useState({}); // device id -> latest status check
  const [checkingAll, setCheckingAll] = useState(false);
  const statusRequestInFlight = useRef(false);

  const fetchDevices = useCallback(async ({ silent = false } = {}) => {
    try {
      if (!silent) setLoading(true);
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

  const refreshStatuses = useCallback(async () => {
    if (statusRequestInFlight.current) return;
    statusRequestInFlight.current = true;
    setCheckingAll(true);
    try {
      const response = await deviceAPI.getAllDeviceStatuses({ active: true });
      setStatuses(prev => {
        const next = { ...prev };
        response.data.forEach(s => { next[s.id] = s; });
        return next;
      });
    } catch (err) {
      console.error('Error checking device status:', err);
    } finally {
      statusRequestInFlight.current = false;
      setCheckingAll(false);
    }
  }, []);

  // Check status on load and periodically, but only while the page is visible
  useEffect(() => {
    refreshStatuses();
    const timer = setInterval(() => {
      if (document.visibilityState === 'visible') refreshStatuses();
    }, STATUS_REFRESH_MS);
    const onVisible = () => {
      if (document.visibilityState === 'visible') refreshStatuses();
    };
    document.addEventListener('visibilitychange', onVisible);
    return () => {
      clearInterval(timer);
      document.removeEventListener('visibilitychange', onVisible);
    };
  }, [refreshStatuses]);

  const handleStatusChange = useCallback((deviceId, status) => {
    setStatuses(prev => ({ ...prev, [deviceId]: status }));
  }, []);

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
    fetchDevices({ silent: true });
    refreshStatuses();
  };

  const handleDeviceDelete = (deviceId) => {
    setDevices(prev => prev.filter(d => d.id !== deviceId));
  };

  const filteredDevices = devices;
  const activeDevices = devices.filter(d => d.is_active);
  const onlineCount = activeDevices.filter(d => statuses[d.id]?.online).length;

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
            <p className="subtitle">
              Manage your Wake-on-LAN devices
              {activeDevices.length > 0 && (
                <span className="online-summary">
                  {' · '}{onlineCount} of {activeDevices.length} online
                </span>
              )}
            </p>
          </div>
          <div className="dashboard-actions">
            <button
              className="btn-secondary"
              onClick={refreshStatuses}
              disabled={checkingAll}
              title="Check which devices are online"
            >
              {checkingAll ? 'Checking…' : '↻ Refresh status'}
            </button>
            <button className="btn-add-device" onClick={handleAddDevice}>
              + Add Device
            </button>
          </div>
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
            <button onClick={() => fetchDevices()} className="btn-retry">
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
                status={statuses[device.id]}
                checking={checkingAll}
                onStatusChange={handleStatusChange}
                onEdit={handleEditDevice}
                onDeviceChanged={() => fetchDevices({ silent: true })}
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
