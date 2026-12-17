# Wollee User Guide

Complete guide for installing, configuring, and using Wollee.

## Table of Contents

- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Wake-on-LAN Setup](#wake-on-lan-setup)
- [API Reference](#api-reference)
- [Troubleshooting](#troubleshooting)

## Installation

### Prerequisites

- Docker 20.10 or newer
- Docker Compose 2.0 or newer
- Server with wired network connection (for Wake-on-LAN)

### Quick Setup

1. Clone the repository or download the source code

2. Create Django settings from template:
   ```bash
   cd backend/wollee_project
   cp settings_example.py settings.py
   cd ../..
   ```

3. Copy the environment template:
   ```bash
   cp .env.example .env
   ```

4. Edit `.env` and configure your network:
   ```bash
   # Set your server's IP address on your local network
   HOST_IP=192.168.1.10
   
   # Adjust ports if needed (defaults are fine for most users)
   BACKEND_PORT=8000
   FRONTEND_PORT=3000
   ```

5. Start the application:
   ```bash
   docker-compose up -d
   ```

6. Create an admin user:
   ```bash
   docker-compose exec backend python manage.py createsuperuser
   ```

6. Access the application:
   - Web Interface: `http://YOUR_SERVER_IP:3000`
   - Admin Panel: `http://YOUR_SERVER_IP:8000/admin`

## Configuration

### Environment Variables

The `.env` file controls all configuration. Key settings:

| Variable | Description | Example |
|----------|-------------|---------|
| `HOST_IP` | Your server's LAN IP address | `192.168.1.10` |
| `BACKEND_PORT` | Backend API port | `8000` |
| `FRONTEND_PORT` | Frontend web port | `3000` |
| `POSTGRES_PASSWORD` | Database password | `secure_password_here` |
| `DJANGO_SECRET_KEY` | Django secret key | Generated random string |
| `DJANGO_DEBUG` | Debug mode (False for production) | `True` or `False` |

### Network Access

**Local Access (same machine):**
- Frontend: `http://localhost:3000`
- API: `http://localhost:8000`

**LAN Access (from other devices):**
- Frontend: `http://YOUR_SERVER_IP:3000`
- API: `http://YOUR_SERVER_IP:8000`

Where `YOUR_SERVER_IP` is the IP address you set in `HOST_IP`.

## Usage

### Managing Devices

1. Log in to the web interface
2. Click "Add Device" to register a new device
3. Fill in device information:
   - **Name**: Friendly name for the device
   - **MAC Address**: Device's network adapter MAC address (required for WoL)
   - **IP Address**: Device's IP address (for status checking)
   - **Broadcast Address**: Network broadcast address (e.g., `192.168.1.255`)
   - **Port**: Wake-on-LAN port (typically `9` or `7`)
   - **TCP Check Port**: Optional port to verify device is online (e.g., `22` for SSH, `445` for SMB)
4. Click Save

### Waking Devices

1. Find the device in your device list
2. Click the "Wake" button
3. The system sends a Wake-on-LAN magic packet
4. The card shows "Waiting for it to come online…" with a timer, and tells you when the device is up
   (or, after 3 minutes, what probably went wrong)

### Device Status

Each card shows a status badge, refreshed every 30 seconds while the page is open
(or immediately with the ↻ button):

- **Online**: the device answered. Hover the badge to see how (TCP, ARP or ping) and the latency.
- **Offline**: nothing answered at its IP.
- **Disabled**: the device is marked inactive.

How it is checked, in order:

1. **TCP Check Port** (if set): the strongest signal, meaning the OS has booted.
2. **ARP**: every powered-on machine on your LAN answers ARP, even if its firewall blocks ping
   (Windows does by default). The reply's MAC address must match the device.
3. **Ping**: used for devices on another subnet.

If a device has a TCP Check Port but only answers ARP, the card says so: it may still be booting,
the port may be firewalled, or its network card may answer ARP while the PC sleeps.
When waking, Wollee waits for the TCP port before reporting the device as fully online.

**IP changed?** If the device doesn't answer at its configured IP but its MAC address is
found elsewhere on the network, the card shows "Found at <new IP>" with a **Use this IP**
button. To stop this from recurring, set a DHCP reservation for the device in your router.

### Managing Users

Only administrators can create new users:

1. Access the admin panel at `http://YOUR_SERVER_IP:8000/admin`
2. Log in with your admin credentials
3. Go to "Users" section
4. Click "Add User" and fill in details
5. Set permissions as needed

## Wake-on-LAN Setup

### Target Device Configuration

For devices to respond to Wake-on-LAN:

1. **BIOS/UEFI Settings:**
   - Enter BIOS/UEFI (usually pressing Del, F2, or F12 during boot)
   - Find power management or network settings
   - Enable "Wake on LAN", "PME", or similar option
   - Save and reboot

2. **Operating System Settings:**
   
   **Windows:**
   - Open Device Manager
   - Find your network adapter under "Network adapters"
   - Right-click > Properties > Power Management
   - Enable "Allow this device to wake the computer"
   - Advanced tab: Enable "Wake on Magic Packet"
   
   **Linux:**
   - Install ethtool: `sudo apt install ethtool`
   - Enable WoL: `sudo ethtool -s eth0 wol g` (replace eth0 with your interface)
   - Make permanent: Add to `/etc/network/interfaces` or systemd service

3. **Physical Connection:**
   - Device MUST be connected via Ethernet cable
   - WiFi Wake-on-LAN is unreliable and not recommended
   - Keep device plugged into power (not on power strip that's switched off)

### Network Configuration

**Broadcast Address:**
This is critical for Wake-on-LAN to work. Use your network's broadcast address:

- For network `192.168.1.x` use `192.168.1.255`
- For network `192.168.0.x` use `192.168.0.255`
- For network `10.0.0.x` use `10.0.0.255`
- For network `172.16.0.x` use `172.16.0.255`

The global broadcast `255.255.255.255` may work but is less reliable.

**UDP Port:**
Most devices use port `9`. If that doesn't work, try port `7`.

**TCP Check Port:**
Optional port used to confirm the device has fully booted. Pick a port that is actually open
on the device (Remote Desktop must be enabled for `3389` to answer):
- `22` - SSH (Linux/Mac/servers)
- `135` - Windows RPC (open on most Windows PCs on a private network)
- `445` - SMB file sharing (Windows)
- `3389` - Remote Desktop (Windows)
- `80` - HTTP web server

Without a check port, the device is checked with ARP and ping only.

### Docker Networking Requirement

The backend container uses `network_mode: host` (already configured in docker-compose.yml). This is **required** for Wake-on-LAN broadcast packets to reach your network. Standard Docker bridge networking would block these packets.

## API Reference

### Authentication

All API endpoints require authentication except login. Include JWT token in Authorization header:
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

**Login:**
```bash
POST /api/auth/login/
Content-Type: application/json

{
  "username": "your_username",
  "password": "your_password"
}
```

Response: `{ "access": "token", "refresh": "token" }`

**Refresh Token:**
```bash
POST /api/auth/refresh/
Content-Type: application/json

{
  "refresh": "your_refresh_token"
}
```

### Device Management

**List Devices:**
```bash
GET /api/devices/
```

**Get Device:**
```bash
GET /api/devices/{id}/
```

**Create Device:**
```bash
POST /api/devices/
Content-Type: application/json

{
  "name": "My Computer",
  "mac_address": "AA:BB:CC:DD:EE:FF",
  "ip_address": "192.168.1.100",
  "broadcast_address": "192.168.1.255",
  "port": 9,
  "tcp_check_port": 22,
  "active": true
}
```

**Update Device:**
```bash
PUT /api/devices/{id}/
PATCH /api/devices/{id}/  (partial update)
```

**Delete Device:**
```bash
DELETE /api/devices/{id}/
```

**Check Device Status:**
```bash
GET /api/devices/{id}/status/
GET /api/devices/status/          # all devices (supports ?active=true)
```

Response:
```json
{
  "id": 1,
  "online": true,
  "method": "tcp",
  "latency_ms": 1.1,
  "detected_ip": null,
  "checked_at": "2026-12-17T14:56:02Z",
  "last_seen_online": "2026-12-17T14:56:02Z"
}
```
`method` is `tcp`, `arp` or `icmp`. `detected_ip` is set when the device answered at an IP
other than its configured one. `online` is `null` only if no probe could run.

**Wake Device:**
```bash
POST /api/devices/{id}/wake/
```

Response: `{ "success": true, "message": "Wake-on-LAN packet sent" }`

## Troubleshooting

### Wake-on-LAN Not Working

1. **Verify host networking:**
   ```bash
   docker-compose config | grep network_mode
   ```
   Should show `host` for backend service.

2. **Check device WoL settings** in BIOS and OS (see setup section above)

3. **Verify MAC address** is correct (check with `ip addr` on Linux or `ipconfig /all` on Windows)

4. **Use correct broadcast address** for your network (see network configuration above)

5. **Try different ports** (9 or 7)

6. **Check device is wired** to Ethernet (not WiFi)

7. **Test from command line:**
   ```bash
   docker-compose exec backend python manage.py shell
   >>> from devices.models import Device
   >>> device = Device.objects.get(id=1)
   >>> device.send_wake_on_lan()
   ```

### Frontend Input Glitches

Minor UI issues may occur when entering device information. These are cosmetic only - data saves correctly. A fix is being implemented.

### Port Conflicts

If ports are in use, edit `.env` and change:
```bash
BACKEND_PORT=8001
FRONTEND_PORT=3001
POSTGRES_PORT=5433
```

Then restart:
```bash
docker-compose down
docker-compose up -d
```

### Database Connection Issues

Reset the database (WARNING: deletes all data):
```bash
docker-compose down -v
docker-compose up -d
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py createsuperuser
```

### Cannot Access from Other Devices

1. Check `HOST_IP` in `.env` matches your server's actual IP
2. Verify firewall isn't blocking ports (3000, 8000)
3. Ensure devices are on the same network
4. Restart containers after `.env` changes:
   ```bash
   docker-compose down
   docker-compose up -d
   ```

### Logs

View application logs:
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f db
```

## Known Issues

- **Frontend textbox glitches**: Minor visual issues when entering new device data (data saves correctly)

## Support

For more information:
- **Architecture Details**: See [ARCHITECTURE.md](ARCHITECTURE.md)
- **Deployment Guide**: See [DEPLOYMENT.md](DEPLOYMENT.md)
- **Version History**: See [CHANGELOG.md](CHANGELOG.md)
