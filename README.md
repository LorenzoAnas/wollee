# Wollee - Wake on LAN Web Application

A Docker-based web application to manage and control devices on your network using Wake-on-LAN.

## Quick Start

```bash
# 1. Configure environment
cp .env.example .env

# 2. Start the application
docker-compose up --build

# 3. Access the application
# Frontend: http://localhost:3333
# Backend API: http://localhost:8888
# Admin: http://localhost:8888/admin
# Default credentials: admin / admin123
```

## Documentation

📚 **Full documentation is available in the [documentation](documentation/) folder:**

- [README](documentation/README.md) - Comprehensive guide
- [Architecture](documentation/architecture.md) - System architecture and technical details
- [Versioning Plan](documentation/versioning_initial_idea.md) - Development roadmap

## Current Status

**Version**: v0.2  
**Status**: Authentication and infrastructure complete ✅  
**Containers**: All running successfully ✅

### Implemented Features
- ✅ Docker infrastructure with PostgreSQL
- ✅ Django REST API with JWT authentication  
- ✅ React frontend with login system
- ✅ Automatic database migrations
- ✅ Django admin interface
- ✅ Protected routes and JWT token refresh

### Service URLs
- Frontend: http://localhost:3333
- Backend API: http://localhost:8888
- Admin Panel: http://localhost:8888/admin

**Note**: Ports have been adjusted (3333, 8888, 5435) to avoid conflicts with existing services on your system.

### Coming Next (v0.3-v0.5)
- Device management backend
- Wake-on-LAN functionality
- Device management UI

## Requirements

- Docker 20.10+
- Docker Compose 2.0+

## Support

See [documentation/README.md](documentation/README.md) for detailed setup instructions, troubleshooting, and API documentation.

---

**⚠️ Security Note**: This version uses default credentials. Change the admin password immediately after first login!
