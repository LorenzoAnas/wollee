import React, { useState, useEffect } from 'react';
import { deviceAPI } from '../services/api';

const DeviceForm = ({ device, onClose, onSuccess }) => {
  const [formData, setFormData] = useState({
    name: '',
    mac_address: '',
    ip_address: '',
    description: '',
    is_active: true,
  });
  const [errors, setErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (device) {
      setFormData({
        name: device.name || '',
        mac_address: device.mac_address || '',
        ip_address: device.ip_address || '',
        description: device.description || '',
        is_active: device.is_active !== undefined ? device.is_active : true,
      });
    }
  }, [device]);

  const validateForm = () => {
    const newErrors = {};

    // Name validation
    if (!formData.name.trim()) {
      newErrors.name = 'Device name is required';
    }

    // MAC address validation
    const macRegex = /^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$/;
    if (!formData.mac_address.trim()) {
      newErrors.mac_address = 'MAC address is required';
    } else if (!macRegex.test(formData.mac_address)) {
      newErrors.mac_address = 'Invalid MAC address format (e.g., AA:BB:CC:DD:EE:FF)';
    }

    // IP address validation
    const ipRegex = /^(\d{1,3}\.){3}\d{1,3}$/;
    if (!formData.ip_address.trim()) {
      newErrors.ip_address = 'IP address is required';
    } else if (!ipRegex.test(formData.ip_address)) {
      newErrors.ip_address = 'Invalid IP address format (e.g., 192.168.1.100)';
    } else {
      // Check each octet is 0-255
      const octets = formData.ip_address.split('.');
      if (octets.some(octet => parseInt(octet) > 255 || parseInt(octet) < 0)) {
        newErrors.ip_address = 'Each IP octet must be between 0 and 255';
      }
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }));
    // Clear error for this field
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: '' }));
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!validateForm()) {
      return;
    }

    setIsSubmitting(true);

    try {
      if (device) {
        // Update existing device
        await deviceAPI.updateDevice(device.id, formData);
      } else {
        // Create new device
        await deviceAPI.createDevice(formData);
      }

      if (onSuccess) {
        onSuccess();
      }
      onClose();
    } catch (error) {
      const serverErrors = error.response?.data;
      if (typeof serverErrors === 'object') {
        setErrors(serverErrors);
      } else {
        setErrors({ 
          general: error.response?.data?.message || 'Failed to save device. Please try again.' 
        });
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleOverlayClick = (e) => {
    if (e.target.className === 'modal-overlay') {
      onClose();
    }
  };

  return (
    <div className="modal-overlay" onClick={handleOverlayClick}>
      <div className="modal-content">
        <div className="modal-header">
          <h2>{device ? 'Edit Device' : 'Add New Device'}</h2>
          <button className="btn-close" onClick={onClose} aria-label="Close">
            ×
          </button>
        </div>

        <form onSubmit={handleSubmit} className="device-form">
          {errors.general && (
            <div className="error-message">{errors.general}</div>
          )}

          <div className="form-group">
            <label htmlFor="name">Device Name *</label>
            <input
              type="text"
              id="name"
              name="name"
              value={formData.name}
              onChange={handleChange}
              placeholder="e.g., Main Desktop PC"
              className={errors.name ? 'error' : ''}
            />
            {errors.name && <span className="field-error">{errors.name}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="mac_address">MAC Address *</label>
            <input
              type="text"
              id="mac_address"
              name="mac_address"
              value={formData.mac_address}
              onChange={handleChange}
              placeholder="e.g., AA:BB:CC:DD:EE:FF or AA-BB-CC-DD-EE-FF"
              className={errors.mac_address ? 'error' : ''}
            />
            {errors.mac_address && <span className="field-error">{errors.mac_address}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="ip_address">IP Address *</label>
            <input
              type="text"
              id="ip_address"
              name="ip_address"
              value={formData.ip_address}
              onChange={handleChange}
              placeholder="e.g., 192.168.1.100"
              className={errors.ip_address ? 'error' : ''}
            />
            {errors.ip_address && <span className="field-error">{errors.ip_address}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="description">Description (Optional)</label>
            <textarea
              id="description"
              name="description"
              value={formData.description}
              onChange={handleChange}
              placeholder="e.g., Main desktop computer in office"
              rows="3"
            />
          </div>

          <div className="form-group checkbox-group">
            <label>
              <input
                type="checkbox"
                name="is_active"
                checked={formData.is_active}
                onChange={handleChange}
              />
              <span>Device is active (can receive WoL packets)</span>
            </label>
          </div>

          <div className="form-actions">
            <button
              type="button"
              className="btn-secondary"
              onClick={onClose}
              disabled={isSubmitting}
            >
              Cancel
            </button>
            <button
              type="submit"
              className="btn-primary"
              disabled={isSubmitting}
            >
              {isSubmitting ? 'Saving...' : (device ? 'Update Device' : 'Add Device')}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default DeviceForm;
