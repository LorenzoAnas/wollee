import React, { useState, useEffect, useRef } from 'react';
import { deviceAPI } from '../services/api';

// After a wake packet, poll the device until it answers or we give up.
const WAKE_POLL_INTERVAL_MS = 5000;
const WAKE_TIMEOUT_MS = 3 * 60 * 1000;

const formatElapsed = (ms) => {
  const total = Math.round(ms / 1000);
  return `${Math.floor(total / 60)}:${String(total % 60).padStart(2, '0')}`;
};

const formatTimestamp = (timestamp) => {
  if (!timestamp) return 'Never';
  return new Date(timestamp).toLocaleString();
};

const formatRelative = (timestamp) => {
  if (!timestamp) return 'Never';
  const seconds = Math.round((Date.now() - new Date(timestamp).getTime()) / 1000);
  if (seconds < 60) return 'Just now';
  if (seconds < 3600) return `${Math.floor(seconds / 60)} min ago`;
  if (seconds < 86400) return `${Math.floor(seconds / 3600)} h ago`;
  return formatTimestamp(timestamp);
};

const METHOD_LABELS = { tcp: 'TCP', arp: 'ARP', icmp: 'ping' };

/**
 * Is the device "fully up" for the purpose of a wake?
 * With a TCP check port configured we wait for that port: an ARP answer alone can come
 * from a NIC that replies while the PC is still asleep or booting.
 */
const isReady = (device, status) =>
  status?.online === true && (!device.tcp_check_port || status.method === 'tcp');

const PowerBadge = ({ device, status, checking }) => {
  if (!device.is_active) {
    return <span className="device-status disabled">○ Disabled</span>;
  }
  if (!status) {
    return <span className="device-status checking">{checking ? '… Checking' : '? Unknown'}</span>;
  }
  if (status.online === true) {
    const via = METHOD_LABELS[status.method] ? ` via ${METHOD_LABELS[status.method]}` : '';
    const latency = status.latency_ms != null ? ` (${status.latency_ms} ms)` : '';
    return (
      <span className="device-status online" title={`Responded${via}${latency}`}>
        ● Online
      </span>
    );
  }
  if (status.online === false) {
    return <span className="device-status offline">● Offline</span>;
  }
  return (
    <span className="device-status checking" title="No way to probe this device from the server">
      ? Unknown
    </span>
  );
};

const DeviceCard = ({ device, status, checking, onStatusChange, onEdit, onDeviceChanged, onDeviceDelete }) => {
  const [isWaking, setIsWaking] = useState(false);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [wakeStatus, setWakeStatus] = useState(null);
  const [waitStartedAt, setWaitStartedAt] = useState(null);
  const [now, setNow] = useState(Date.now());

  const pollTimer = useRef(null);
  const tickTimer = useRef(null);
  const clearMessageTimer = useRef(null);

  const stopWaiting = () => {
    clearTimeout(pollTimer.current);
    clearInterval(tickTimer.current);
    pollTimer.current = null;
    setWaitStartedAt(null);
  };

  // Stop all timers when the card goes away
  useEffect(() => () => {
    clearTimeout(pollTimer.current);
    clearInterval(tickTimer.current);
    clearTimeout(clearMessageTimer.current);
  }, []);

  const showMessage = (type, message, autoHideMs = null) => {
    clearTimeout(clearMessageTimer.current);
    setWakeStatus({ type, message });
    if (autoHideMs) {
      clearMessageTimer.current = setTimeout(() => setWakeStatus(null), autoHideMs);
    }
  };

  const fetchStatus = async () => {
    const response = await deviceAPI.getDeviceStatus(device.id);
    onStatusChange?.(device.id, response.data);
    return response.data;
  };

  const waitForBoot = (startedAt) => {
    let sawNetwork = false;

    const poll = async () => {
      let result = null;
      try {
        result = await fetchStatus();
      } catch (error) {
        // A transient API error should not abort the wait; try again next round
      }
      if (!pollTimer.current) return; // cancelled while the request was in flight

      const elapsed = Date.now() - startedAt;
      if (isReady(device, result)) {
        stopWaiting();
        showMessage('success', `${device.name} is online (after ${formatElapsed(elapsed)}).`, 15000);
        return;
      }
      if (result?.online) {
        sawNetwork = true;
      }
      if (elapsed >= WAKE_TIMEOUT_MS) {
        stopWaiting();
        if (sawNetwork) {
          showMessage(
            'warning',
            `${device.name} answers on the network, but port ${device.tcp_check_port} never opened. ` +
              'It may still be booting, or a firewall is blocking that port.'
          );
        } else {
          showMessage(
            'error',
            `${device.name} did not come online within ${formatElapsed(WAKE_TIMEOUT_MS)}. ` +
              'Check that Wake-on-LAN is enabled in its BIOS and network adapter settings.'
          );
        }
        return;
      }
      pollTimer.current = setTimeout(poll, WAKE_POLL_INTERVAL_MS);
    };

    pollTimer.current = setTimeout(poll, WAKE_POLL_INTERVAL_MS);
  };

  const handleWake = async () => {
    stopWaiting();
    setIsWaking(true);
    setWakeStatus(null);

    try {
      await deviceAPI.wakeDevice(device.id);
      onDeviceChanged?.(); // refresh last_wol_sent

      const startedAt = Date.now();
      setWaitStartedAt(startedAt);
      setNow(startedAt);
      tickTimer.current = setInterval(() => setNow(Date.now()), 1000);
      waitForBoot(startedAt);
    } catch (error) {
      showMessage('error', error.response?.data?.message || 'Failed to send Wake-on-LAN packet', 8000);
    } finally {
      setIsWaking(false);
    }
  };

  const handleCancelWait = () => {
    stopWaiting();
    showMessage('info', 'Stopped waiting. The wake packet was sent; status will keep refreshing.', 6000);
  };

  const handleRefresh = async () => {
    setIsRefreshing(true);
    try {
      await fetchStatus();
    } catch (error) {
      showMessage('error', 'Status check failed', 5000);
    } finally {
      setIsRefreshing(false);
    }
  };

  const handleUseDetectedIp = async () => {
    const newIp = status?.detected_ip;
    if (!newIp) return;
    if (!window.confirm(`Change ${device.name}'s IP from ${device.ip_address} to ${newIp}?`)) return;
    try {
      await deviceAPI.patchDevice(device.id, { ip_address: newIp });
      onStatusChange?.(device.id, { ...status, detected_ip: null });
      onDeviceChanged?.();
      showMessage('success', `IP updated to ${newIp}. A DHCP reservation on your router will keep it fixed.`, 10000);
    } catch (error) {
      showMessage('error', 'Failed to update IP address', 5000);
    }
  };

  const handleDelete = async () => {
    if (window.confirm(`Are you sure you want to delete "${device.name}"?`)) {
      try {
        await deviceAPI.deleteDevice(device.id);
        onDeviceDelete?.(device.id);
      } catch (error) {
        alert('Failed to delete device: ' + (error.response?.data?.message || error.message));
      }
    }
  };

  const isWaiting = waitStartedAt !== null;
  const arpOnly = status?.online && status.method === 'arp' && device.tcp_check_port;
  const lastSeen = status?.last_seen_online ?? device.last_seen_online;

  return (
    <div className={`device-card ${!device.is_active ? 'inactive' : ''}`}>
      <div className="device-header">
        <h3 className="device-name">{device.name}</h3>
        <PowerBadge device={device} status={status} checking={checking || isRefreshing} />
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
          <span className="info-label">Last Seen Online:</span>
          <span className="info-value" title={formatTimestamp(lastSeen)}>
            {status?.online ? 'Now' : formatRelative(lastSeen)}
          </span>
        </div>
        <div className="info-row">
          <span className="info-label">Last WoL Sent:</span>
          <span className="info-value">{formatTimestamp(device.last_wol_sent)}</span>
        </div>
      </div>

      {status?.detected_ip && status.detected_ip !== device.ip_address && (
        <div className="wake-status warning">
          Found at <strong>{status.detected_ip}</strong> instead of {device.ip_address} (its IP changed).
          <button className="btn-inline" onClick={handleUseDetectedIp}>Use this IP</button>
        </div>
      )}

      {arpOnly && !isWaiting && (
        <div className="status-hint">
          Responds on the network, but port {device.tcp_check_port} is not answering. It may be
          booting, asleep with ARP offload, or the port is firewalled.
        </div>
      )}

      {isWaiting && (
        <div className="wake-status info waiting">
          <span className="spinner dark"></span>
          <span>
            Packet sent. {status?.online ? 'On the network, waiting for it to finish booting' : 'Waiting for it to come online'}
            … {formatElapsed(now - waitStartedAt)}
          </span>
          <button className="btn-inline" onClick={handleCancelWait}>Stop</button>
        </div>
      )}

      {wakeStatus && !isWaiting && (
        <div className={`wake-status ${wakeStatus.type}`}>
          {wakeStatus.message}
        </div>
      )}

      <div className="device-actions">
        <button
          className="btn-wake"
          onClick={handleWake}
          disabled={isWaking || isWaiting || !device.is_active}
          title={!device.is_active ? 'Device is disabled' : 'Send Wake-on-LAN packet'}
        >
          {isWaking ? (
            <>
              <span className="spinner"></span> Sending...
            </>
          ) : isWaiting ? (
            <>
              <span className="spinner"></span> Waking...
            </>
          ) : (
            <>⚡ Wake Up</>
          )}
        </button>
        <button
          className="btn-refresh"
          onClick={handleRefresh}
          disabled={isRefreshing || !device.is_active}
          title="Check if the device is online now"
          aria-label="Check status"
        >
          {isRefreshing ? <span className="spinner dark"></span> : '↻'}
        </button>
        <button
          className="btn-edit"
          onClick={() => onEdit?.(device)}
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
