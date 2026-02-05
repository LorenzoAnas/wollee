# Wollee - Wake on LAN Web Application 🚀

**🎉 FULLY FUNCTIONAL - REAL DEVICES WAKE UP SUCCESSFULLY! 🎉**

A Docker-based web application to manage and control devices on your network using Wake-on-LAN. **TESTED AND VERIFIED** with real physical devices!

## Quick Start

```bash
# 1. Configure environment
cp .env.example .env
# Edit .env and set your HOST_IP to your server's LAN IP

# 2. Start the application
docker-compose up --build

# 3. Access the application
# Frontend: http://localhost:3333 or http://YOUR_IP:3333
# Backend API: http://localhost:8888 or http://YOUR_IP:8888
# Admin: http://localhost:8888/admin
# Default credentials: admin / prova123
```

## ⚠️ CRITICAL: Wake-on-LAN Requires Host Networking

The backend service **MUST** use `network_mode: "host"` in docker-compose.yml (already configured). This is **REQUIRED** for Wake-on-LAN broadcast packets to reach your LAN devices. Without this, WoL will not work.

See [documentation/README.md](documentation/README.md) for detailed explanation.

## Documentation 📚

📚 **Full documentation is available in the [documentation](documentation/) folder:**

- **[README.md](documentation/README.md)** - Comprehensive usage guide with WoL configuration
- **[v0.1-v0.2-complete.md](documentation/v0.1-v0.2-complete.md)** - Complete implementation details (v0.1-v0.5)
- **[CHANGELOG.md](documentation/CHANGELOG.md)** - Version history and changes
- **[Architecture](documentation/architecture.md)** - System architecture details
- **[Versioning Plan](documentation/versioning_initial_idea.md)** - Development roadmap

## Current Status 🎯

**Version**: v0.5 Complete ✅  
**Status**: FULLY FUNCTIONAL - **REAL DEVICES WAKE UP!** 🚀  
**Containers**: All running with host networking for backend ✅

### Implemented Features ✅
- ✅ Docker infrastructure with PostgreSQL
- ✅ Django REST API with JWT authentication  
- ✅ React frontend with login and device management
- ✅ Wake-on-LAN backend with custom magic packet sender
- ✅ Wake-on-LAN frontend with real-time feedback
- ✅ Device CRUD operations (Create, Read, Update, Delete)
- ✅ Network configuration (broadcast address, port, TCP check)
- ✅ Responsive design for desktop/tablet/mobile
- ✅ Django admin interface for device and user management
- ✅ **VERIFIED**: Physical devices wake up via web interface!

### Service URLs 🌐
- Frontend: http://localhost:3333 or http://YOUR_IP:3333
- Backend API: http://localhost:8888 or http://YOUR_IP:8888  
- Admin Panel: http://localhost:8888/admin

**Note**: Custom ports (3333, 8888, 5435) configured to avoid conflicts. Backend uses host networking for WoL functionality.

### Coming Next (v0.6+)
- ⏳ v0.6: Testing & Quality Assurance
- 📋 v0.7: Admin interface customization  
- 📋 v0.8: Security hardening for production
- 📋 v0.9: Cloudflare Tunnel for external access
- 📋 v1.0: Production release with monitoring

## Features Highlight 🌟

**Wake-on-LAN**:
- Send magic packets to wake devices on your network
- Configure broadcast address per device (e.g., 192.168.1.255)
- Configurable UDP port (typically 7 or 9)
- Optional TCP port checking to verify device came online
- **WORKS WITH REAL DEVICES** - tested and verified!

**Device Management**:
- Add, edit, delete devices via web interface
- Store MAC address, IP, broadcast address, ports
- Active/Inactive status filtering
- Real-time success/error feedback
- Mobile-responsive design

**Security**:
- JWT-based authentication
- Admin-only user management via Django admin
- Protected API endpoints
- CORS configuration for LAN access

## Troubleshooting 🔧

**WoL not working?**
1. Verify `docker-compose.yml` has `network_mode: "host"` for backend (already configured)
2. Use network-specific broadcast address (e.g., 192.168.1.255)
3. Enable WoL in device BIOS/UEFI and network adapter settings
4. Use wired Ethernet connection (WiFi often doesn't support WoL)

See [documentation/README.md](documentation/README.md) for comprehensive troubleshooting guide.

---

**Version**: v0.5 Complete ✅ | **Last Updated**: February 5, 2026 | **Status**: FULLY FUNCTIONAL 🚀
- Device management UI

## Requirements

- Docker 20.10+
- Docker Compose 2.0+

## Support

See [documentation/README.md](documentation/README.md) for detailed setup instructions, troubleshooting, and API documentation.

---

**⚠️ Security Note**: This version uses default credentials. Change the admin password immediately after first login!
