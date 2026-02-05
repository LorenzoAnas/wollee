import React, { useState } from 'react';
import { deviceAPI } from '../services/api';

const DeviceCard = ({ device, onDeviceUpdate, onDeviceDelete }) => {
  const [isWaking, setIsWaking] = useState(false);
  const [wakeStatus, setWakeStatus] = useState(null);

  const handleWake = async () => {
    setIsWaking(true);
    setWakeStatus(null);

    try {
      const response = await deviceAPI.wakeDevice(device.id);
      setWakeStatus({
        type: 'success',
        message: response.data.message || 'Wake-on-LAN packet sent successfully!',
      });
      
      // Update the device to refresh last_wol_sent timestamp
      if (onDeviceUpdate) {
        onDeviceUpdate();
      }

      // Clear success message after 5 seconds
      setTimeout(() => {
        setWakeStatus(null);
      }, 5000);
    } catch (error) {
      setWakeStatus({
        type: 'error',
        message: error.response?.data?.message || 'Failed to send Wake-on-LAN packet',
      });

      // Clear error message after 5 seconds
      setTimeout(() => {
        setWakeStatus(null);
      }, 5000);
    } finally {
      setIsWaking(false);
    }
  };

  const handleDelete = async () => {
    if (window.confirm(`Are you sure you want to delete "${device.name}"?`)) {
      try {
        await deviceAPI.deleteDevice(device.id);
        if (onDeviceDelete) {
          onDeviceDelete(device.id);
        }
      } catch (error) {
        alert('Failed to delete device: ' + (error.response?.data?.message || error.message));
      }
    }
  };

  const formatTimestamp = (timestamp) => {
    if (!timestamp) return 'Never';
    const date = new Date(timestamp);
    return date.toLocaleString();
  };

  return (
    <div className={`device-card ${!device.is_active ? 'inactive' : ''}`}>
      <div className="device-header">
        <h3 className="device-name">{device.name}</h3>
        <span className={`device-status ${device.is_active ? 'active' : 'inactive'}`}>
          {device.is_active ? '● Active' : '○ Inactive'}
        </span>
      </div>

      <div className="device-info">
        <div className="info-row">
          <span className="info-label">MAC Address:</span>
          <span className="info-value">{device.mac_address}</span>
        </div>
        <div className="info-row">
          <span className="info-label">IP Address:</span>
          <span className="info-value">{device.ip_address}</span>
        </div>
        <div className="info-row">
          <span className="info-label">Broadcast:</span>
          <span className="info-value">{device.broadcast_address || '255.255.255.255'}:{device.port || 9}</span>
        </div>
        {device.tcp_check_port && (
          <div className="info-row">
            <span className="info-label">Check Port:</span>
            <span className="info-value">{device.tcp_check_port}</span>
          </div>
        )}
        {device.description && (
          <div className="info-row">
            <span className="info-label">Description:</span>
            <span className="info-value">{device.description}</span>
          </div>
        )}
        <div className="info-row">
          <span className="info-label">Last WoL Sent:</span>
          <span className="info-value">{formatTimestamp(device.last_wol_sent)}</span>
        </div>
      </div>

      {wakeStatus && (
        <div className={`wake-status ${wakeStatus.type}`}>
          {wakeStatus.message}
        </div>
      )}

      <div className="device-actions">
        <button
          className="btn-wake"
          onClick={handleWake}
          disabled={isWaking || !device.is_active}
          title={!device.is_active ? 'Device is inactive' : 'Send Wake-on-LAN packet'}
        >
          {isWaking ? (
            <>
              <span className="spinner"></span> Waking...
            </>
          ) : (
            <>⚡ Wake Up</>
          )}
        </button>
        <button
          className="btn-edit"
          onClick={() => onDeviceUpdate && onDeviceUpdate(device)}
          title="Edit device"
        >
          ✏️ Edit
        </button>
        <button
          className="btn-delete"
          onClick={handleDelete}
          title="Delete device"
        >
          🗑️ Delete
        </button>
      </div>
    </div>
  );
};

export default DeviceCard;
