# Wollee - Wake on LAN Web Application

A Docker-based web application to manage and control devices on your network using Wake-on-LAN (WoL).

## Features

- 🔐 **Secure Authentication**: JWT-based login system
- 🐳 **Docker-Based**: Easy deployment with Docker Compose
- 🎯 **Device Management**: Register and manage network devices (Coming in v0.4)
- ⚡ **Wake on LAN**: Send WoL packets to devices (Coming in v0.4)
- 🎨 **Modern UI**: Clean and responsive React interface
- 👑 **Admin Interface**: Django admin for user management
- 🔄 **Auto-Setup**: Automatic migrations and database initialization

## Current Version: v0.2

**Completed Features**:
- ✅ Docker infrastructure with centralized port management
- ✅ PostgreSQL database
- ✅ Django REST API with JWT authentication
- ✅ React frontend with login and protected routes
- ✅ Automatic database migrations
- ✅ Django admin interface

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

4. **Access the application**:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - Admin Interface: http://localhost:8000/admin

### Default Credentials

⚠️ **IMPORTANT**: Change these immediately after first login!

- **Admin Username**: `admin`
- **Admin Password**: `admin123`

## Usage

### Logging In

1. Navigate to http://localhost:3000
2. Enter your username and password
3. Click "Login"

### Admin Tasks

1. Access the admin interface at http://localhost:8000/admin
2. Log in with admin credentials
3. Navigate to "Users" to create new users
4. Users can only be created by administrators

### Network Access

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

## Documentation

- [Architecture Documentation](architecture.md) - Detailed system architecture
- [Versioning Plan](versioning_initial_idea.md) - Development roadmap

## API Endpoints

### Authentication

| Endpoint              | Method | Description              |
|----------------------|--------|--------------------------|
| `/api/auth/login/`   | POST   | Login and get JWT tokens |
| `/api/auth/logout/`  | POST   | Logout                   |
| `/api/auth/refresh/` | POST   | Refresh access token     |
| `/api/auth/verify/`  | GET    | Verify token validity    |
| `/api/auth/profile/` | GET    | Get user profile         |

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

If ports 3000, 8000, or 5432 are already in use:

1. Edit `.env` file and change port numbers:
   ```
   BACKEND_PORT=8001
   FRONTEND_PORT=3001
   POSTGRES_PORT=5433
   ```

2. Restart containers:
   ```bash
   docker-compose down
   docker-compose up
   ```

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

1. Check `REACT_APP_API_URL` in frontend environment
2. Verify CORS settings in `backend/wollee_project/settings.py`
3. Check backend logs: `docker-compose logs backend`

## Roadmap

- **v0.3**: Enhanced frontend authentication
- **v0.4**: Device management backend & WoL functionality
- **v0.5**: Device management frontend UI
- **v0.6**: Testing suite
- **v0.7**: Admin interface enhancements
- **v0.8**: Security hardening
- **v0.9**: Cloudflare tunnel for external access
- **v1.0**: Production release with monitoring

## Security Notes

### For Development

- Default passwords are provided for quick setup
- CORS is configured for localhost only
- Debug mode is enabled

### For Production

⚠️ Before deploying to production:

- [ ] Change all default passwords
- [ ] Generate secure Django SECRET_KEY
- [ ] Set `DEBUG=False`
- [ ] Configure proper ALLOWED_HOSTS
- [ ] Setup HTTPS/SSL
- [ ] Update CORS origins
- [ ] Implement rate limiting
- [ ] Setup database backups

See [architecture.md](architecture.md) for detailed security checklist.

## Contributing

This is a personal project following a structured versioning plan. See [versioning_initial_idea.md](versioning_initial_idea.md) for the development roadmap.

## License

[Add your license here]

## Support

For issues, questions, or contributions, please refer to the documentation in the `/documentation` folder.

---

**Current Version**: v0.2  
**Last Updated**: February 5, 2026

