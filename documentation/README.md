# Wollee - Wake on LAN Web Application 🚀

**FULLY FUNCTIONAL WAKE-ON-LAN SYSTEM! 🎉**

A Docker-based web application to manage and control devices on your network using Wake-on-LAN. **TESTED AND VERIFIED** - Successfully wakes up real physical devices!

## Features ✨

- 🔐 **Secure Authentication**: JWT-based login system
- 🐳 **Docker-Based**: Easy deployment with Docker Compose  
- 🎯 **Device Management**: Full CRUD operations for network devices ✅
- ⚡ **Wake on LAN**: Send WoL magic packets to devices **VERIFIED WORKING** ✅
- 🌐 **Network Configuration**: Broadcast address, UDP port, and TCP check port per device
- 🎨 **Modern UI**: Clean and responsive React interface with real-time feedback
- 👑 **Admin Interface**: Django admin for user management
- 🔄 **Auto-Setup**: Automatic migrations and database initialization
- 📱 **Responsive Design**: Works on desktop, tablet, and mobile

## Current Version: v0.5 Complete ✅

**REAL DEVICE TEST PASSED!** Physical devices successfully powered on via web interface!

**Completed Features**:
- ✅ v0.1: Docker infrastructure with centralized port management
- ✅ v0.2: Django REST API with JWT authentication
- ✅ v0.3: React frontend with login and protected routes
- ✅ v0.4: Device Management & Wake-on-LAN Backend
- ✅ v0.5: Device Management & Wake-on-LAN Frontend
- ✅ **VERIFIED**: Real devices wake up successfully!

**Coming Next**:
- ⏳ v0.6: Testing & Quality Assurance
- 📋 v0.7: Admin Interface customization
- 📋 v0.8: Security Hardening
- 📋 v0.9: Cloudflare Tunnel Setup
- 📋 v1.0: Production Release

## Quick Start

### Prerequisites

- Docker (20.10+)
- Docker Compose (2.0+)

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd wollee
   ```

2. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env file with your preferred settings
   ```

3. **Start the application**:
   ```bash
   docker-compose up --build
   ```

   ⚠️ **CRITICAL FOR WAKE-ON-LAN**: The backend service uses `network_mode: host` in docker-compose.yml. This is **REQUIRED** for WoL broadcast packets to reach your LAN devices. Docker's default bridge network would block these packets.

4. **Access the application**:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - Admin Interface: http://localhost:8000/admin

### Default Credentials

⚠️ **IMPORTANT**: Change these immediately after first login!
prova123`

## Usage 📖

### Managing Devices

1. **Log in** to the application
2. **Dashboard** shows all configured devices
3. **Add Device** button opens the device form:
   - Device Name
   - MAC Address (required for WoL)
   - IP Address (for online checking)
   - Broadcast Address (e.g., `192.168.1.255` for your subnet) ⚠️ IMPORTANT
   - UDP Port (typically 9 or 7)
   - TCP Check Port (optional - for verifying device is online)
4. **Wake Button** sends WoL magic packet to device
5. **Edit/Delete** buttons manage existing devices

### Wake-on-LAN Configuration ⚡

**VERIFIED WORKING Configuration**:
```json
{
  "name": "My Device",
  "mac_address": "D8:43:AE:6F:30:89",
  "ip_address": "192.168.1.xxx",
  "broadcast_address": "192.168.1.255",  // YOUR SUBNET - NOT 255.255.255.255!
  "port": 9,
  "tcp_check_port": 445  // Optional: SMB port to check if online
}
```

**Broadcast Address Guide**:
- For 192.168.1.x network → use `192.168.1.255`
- For 192.168.0.x network → use `192.168.0.255`
- For 10.0.0.x network → use `10.0.0.255`
- Global broadcast `255.255.255.255` works but subnet-specific is better

**Common TCP Check Ports**:
- 22: SSH
- 445: SMB/Windows File Sharing
- 3389: Remote Desktop (RDP)
- 80/443: HTTP/HTTPS

### Troubleshooting Wake-on-LAN 🔧

If your device doesn't wake up:

1. **✅ MOST IMPORTANT**: Verify `docker-compose.yml` has:
   ```yaml
   backend:
     network_mode: "host"
   ```
   This is **REQUIRED** for broadcast packets to work!

2. **Use network-specific broadcast**: `192.168.1.255` instead of `255.255.255.255`

3. **Device Configuration**:
   - Enable WoL in BIOS/UEFI settings
   - Enable WoL in network adapter settings (OS level)
   - Use wired Ethernet connection (WiFi often doesn't support WoL)

4. **Try different ports**: Some devices prefer port 7 instead of 9

5. **Check router**: Some routers block broadcast packets

### Admin Tasks 👑

1. Access the admin interface at http://localhost:8888/admin (or http://YOUR_IP:8888/admin)
2. Log in with admin credentials
3. Navigate to "Users" to create new users
4. Manage devices from the admin panel
5. Users can only be created by administrators

### Network Access 🌐

The application is now **fully configured for LAN access**! ✅

**From the Same Machine (Server)**:
- Frontend: http://localhost:3333
- Backend API: http://localhost:8888
- Admin Panel: http://localhost:8888/admin

**From Other Devices on Your LAN**:
Use your server's IP address (**192.168.1.106**):
- Frontend: http://192.168.1.106:3333
- Backend API: http://192.168.1.106:8888
- Admin Panel: http://192.168.1.106:8888/admin

**Configuration Details**:
- ✅ Django CORS configured to accept requests from `192.168.1.106:3333`
- ✅ Django ALLOWED_HOSTS includes your network IP
- ✅ React frontend configured to use `http://192.168.1.106:8888` for API calls
- ✅ All ports exposed on 0.0.0.0 (accessible from network)

**To Change Your Server IP** (if your network IP changes):
1. Edit `.env` file and update `HOST_IP=192.168.1.106` to your new IP
2. Restart containers: `docker-compose down && docker-compose up -d`

## Project Structure

```
wollee/
├── backend/           # Django REST API
├── frontend/          # React application
├── documentation/     # Project documentation
├── docker-compose.yml # Container orchestration
└── .env              # Environment configuration
```

## Documentation 📚

Comprehensive documentation available:

- **[v0.1-v0.2-complete.md](v0.1-v0.2-complete.md)** - Complete guide for v0.1-v0.5 with:
  - Detailed API documentation with curl examples
  - Wake-on-LAN configuration guide ⚡
  - Docker networking explanation (CRITICAL for WoL)
  - Frontend features and components
  - Troubleshooting guide
  - **VERIFIED WORKING configurations** with real devices
- **[architecture.md](architecture.md)** - System architecture details
- **[versioning_initial_idea.md](versioning_initial_idea.md)** - Development roadmap

## API Endpoints 🔌

### Authentication

| Endpoint              | Method | Description              |
|----------------------|--------|--------------------------|
| `/api/auth/login/`   | POST   | Login and get JWT tokens |
| `/api/auth/logout/`  | POST   | Logout                   |
| `/api/auth/refresh/` | POST   | Refresh access token     |
| `/api/auth/verify/`  | GET    | Verify token validity    |
| `/api/auth/profile/` | GET    | Get user profile         |

### Device Management (v0.4+)

| Endpoint                    | Method | Description                    |
|----------------------------|--------|--------------------------------|
| `/api/devices/`            | GET    | List all devices               |
| `/api/devices/`            | POST   | Create new device              |
| `/api/devices/{id}/`       | GET    | Get device details             |
| `/api/devices/{id}/`       | PUT    | Update device                  |
| `/api/devices/{id}/`       | PATCH  | Partial update device          |
| `/api/devices/{id}/`       | DELETE | Delete device                  |
| `/api/devices/{id}/wake/`  | POST   | **Send WoL packet** ⚡ WORKING |

See [v0.1-v0.2-complete.md](v0.1-v0.2-complete.md) for detailed API documentation with examples.

## Development

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f db
```

### Stopping the Application

```bash
# Stop containers
docker-compose down

# Stop and remove volumes (⚠️ deletes database data)
docker-compose down -v
```

### Rebuilding After Changes

```bash
# Rebuild and restart
docker-compose up --build

# Rebuild specific service
docker-compose up --build backend
```

### Running Django Commands

```bash
# Create superuser
docker exec -it wollee_backend python manage.py createsuperuser

# Run migrations
docker exec -it wollee_backend python manage.py migrate

# Access Django shell
docker exec -it wollee_backend python manage.py shell
```

## Troubleshooting

### Port Conflicts

If ports 3333, 8888, or 5435 are already in use:

1. Edit `.env` file and change port numbers:
   ```
   BACKEND_PORT=8889
   FRONTEND_PORT=3334
   POSTGRES_PORT=5436
   ```

2. Restart containers:
   ```bash
   docker-compose down
   docker-compose up -d
   ```

**Note**: Backend port is exposed via host networking, so make sure chosen port is available on host.

### Database Connection Issues

```bash
# Check database health
docker-compose ps

# View database logs
docker-compose logs db

# Restart database
docker-compose restart db
```

### Frontend Can't Connect to Backend

1. Check `REACT_APP_API_URL` in `.env` file - should point to `http://YOUR_IP:8888`
2. Verify CORS settings in backend settings include your frontend URL
3. Check backend logs: `docker-compose logs backend`
4. Verify backend is using host networking: `network_mode: host` in docker-compose.yml

### Wake-on-LAN Not Working

**First check**: Does your `docker-compose.yml` have `network_mode: "host"` for backend service?
- Without this, broadcast packets CANNOT reach your LAN → WoL will fail
- See [v0.1-v0.2-complete.md](v0.1-v0.2-complete.md) for detailed troubleshooting

## Next Steps 🚀

Now that v0.5 is complete and **VERIFIED WORKING**, you can:

1. **Use the Application**: Start managing and waking your devices!
2. **Proceed to v0.6**: Add comprehensive testing suite
3. **Enhance Admin Interface** (v0.7): Customize Django admin for better device management  
4. **Security Hardening** (v0.8): Prepare for production deployment
5. **External Access** (v0.9): Setup Cloudflare Tunnel for remote access

## Roadmap ✅

- ✅ **v0.1**: Docker infrastructure  
- ✅ **v0.2**: Backend authentication
- ✅ **v0.3**: Frontend authentication
- ✅ **v0.4**: Device management & WoL backend
- ✅ **v0.5**: Device management & WoL frontend **← CURRENT (VERIFIED WORKING!)**
- ⏳ **v0.6**: Testing & Quality Assurance
- 📋 **v0.7**: Admin interface customization
- 📋 **v0.8**: Security hardening
- 📋 **v0.9**: Cloudflare tunnel for external access
- 📋 **v1.0**: Production release with monitoring & backups

## Security Notes 🔒

### For Development (Current Setup)

- Default admin credentials provided for quick setup
- CORS configured for local network access
- Debug mode enabled for development
- Host networking used for WoL functionality

### For Production (Before v1.0)

⚠️ Before deploying to production:

- [ ] Change all default passwords
- [ ] Generate secure Django SECRET_KEY (use `python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'`)
- [ ] Set `DEBUG=False`
- [ ] Configure proper ALLOWED_HOSTS
- [ ] Setup HTTPS/SSL certificates
- [ ] Update CORS origins to specific domains
- [ ] Implement rate limiting on API endpoints
- [ ] Setup automated database backups
- [ ] Review host networking security implications
- [ ] Setup monitoring and alerting

See [architecture.md](architecture.md) and upcoming v0.8 documentation for detailed security checklist.

## Contributing

This project follows a structured versioning plan. See [versioning_initial_idea.md](versioning_initial_idea.md) for the complete development roadmap.

## Support

For detailed documentation:
- **Getting Started & Features**: This README
- **Complete Implementation Guide**: [v0.1-v0.2-complete.md](v0.1-v0.2-complete.md)
- **Architecture Details**: [architecture.md](architecture.md)
- **Development Roadmap**: [versioning_initial_idea.md](versioning_initial_idea.md)

---

**Current Version**: v0.5 Complete ✅  
**Status**: FULLY FUNCTIONAL - **REAL DEVICES WAKE UP SUCCESSFULLY!** 🎉  
**Last Updated**: February 5, 2026

---

**🌟 Achievement Unlocked: Working Wake-on-LAN System! 🌟**

