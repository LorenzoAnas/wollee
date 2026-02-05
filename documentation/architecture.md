# Wollee - Architecture Documentation

## Project Structure

```
wollee/
├── backend/                    # Django backend
│   ├── wollee_project/        # Main Django project
│   │   ├── settings.py        # Project settings
│   │   ├── urls.py            # Main URL routing
│   │   ├── wsgi.py            # WSGI configuration
│   │   └── asgi.py            # ASGI configuration
│   ├── authentication/        # Authentication app
│   │   ├── management/        # Custom management commands
│   │   │   └── commands/
│   │   │       └── ensure_superuser.py
│   │   ├── serializers.py     # DRF serializers
│   │   ├── views.py           # API views
│   │   ├── urls.py            # App URL routing
│   │   └── admin.py           # Django admin customization
│   ├── requirements.txt       # Python dependencies
│   ├── Dockerfile            # Backend container definition
│   └── manage.py             # Django management script
├── frontend/                  # React frontend
│   ├── public/               # Static files
│   │   └── index.html
│   ├── src/
│   │   ├── components/       # React components
│   │   │   ├── Login.js
│   │   │   ├── Dashboard.js
│   │   │   └── ProtectedRoute.js
│   │   ├── context/          # React context
│   │   │   └── AuthContext.js
│   │   ├── services/         # API services
│   │   │   └── api.js
│   │   ├── App.js
│   │   ├── App.css
│   │   ├── index.js
│   │   └── index.css
│   ├── package.json          # Node dependencies
│   └── Dockerfile           # Frontend container definition
├── documentation/            # Project documentation
│   ├── README.md
│   ├── architecture.md       # This file
│   └── versioning_initial_idea.md
├── docker-compose.yml        # Container orchestration
├── .env                      # Environment variables (not in git)
└── .env.example             # Environment template

```

## Port Assignments

All ports are centrally managed through the `.env` file:

| Service      | Internal Port | External Port | Environment Variable |
|-------------|---------------|---------------|---------------------|
| PostgreSQL   | 5432         | 5432          | POSTGRES_PORT       |
| Backend      | 8000         | 8000          | BACKEND_PORT        |
| Frontend     | 3000         | 3000          | FRONTEND_PORT       |

### Port Configuration

Ports are defined in `.env`:
```bash
BACKEND_PORT=8000
FRONTEND_PORT=3000
POSTGRES_PORT=5432
```

To change ports, simply update the `.env` file and restart containers with:
```bash
docker-compose down
docker-compose up --build
```

## Service Architecture

### Database Service (PostgreSQL)
- **Container**: `wollee_db`
- **Image**: `postgres:15-alpine`
- **Volume**: `postgres_data` (persistent storage)
- **Health Check**: Verifies database readiness before dependent services start

### Backend Service (Django)
- **Container**: `wollee_backend`
- **Dependencies**: Waits for database health check
- **Auto-initialization**:
  1. Runs database migrations (`python manage.py migrate`)
  2. Collects static files (`python manage.py collectstatic`)
  3. Creates superuser if none exists (`python manage.py ensure_superuser`)
  4. Starts development server on 0.0.0.0:8000
- **Volume Mount**: `./backend:/app` for hot-reload during development

### Frontend Service (React)
- **Container**: `wollee_frontend`
- **Dependencies**: Waits for backend service
- **Auto-initialization**:
  1. npm packages are installed during container build
  2. Development server starts automatically
- **Volume Mount**: `./frontend:/app` with `node_modules` preserved in container
- **Environment**: API URL configured via `REACT_APP_API_URL`

## Authentication Flow

### JWT Token-Based Authentication

1. **Login Process**:
   ```
   POST /api/auth/login/
   Body: { username, password }
   Response: { access, refresh, user }
   ```
   - Access token (valid for 60 minutes)
   - Refresh token (valid for 24 hours)
   - User data included in response

2. **Token Storage**:
   - Access token stored in localStorage
   - Refresh token stored in localStorage
   - User data cached in localStorage

3. **Token Refresh**:
   ```
   POST /api/auth/refresh/
   Body: { refresh }
   Response: { access }
   ```
   - Automatic refresh on 401 errors
   - Handled by axios interceptor

4. **Token Verification**:
   ```
   GET /api/auth/verify/
   Header: Authorization: Bearer <access_token>
   Response: { user_data }
   ```

5. **Logout**:
   ```
   POST /api/auth/logout/
   Body: { refresh }
   ```
   - Blacklists refresh token
   - Clears localStorage

## API Endpoints

### Authentication API (`/api/auth/`)

| Endpoint              | Method | Auth Required | Description                |
|----------------------|--------|---------------|----------------------------|
| `/api/auth/login/`   | POST   | No            | Login and get JWT tokens   |
| `/api/auth/logout/`  | POST   | Yes           | Logout and blacklist token |
| `/api/auth/refresh/` | POST   | No            | Refresh access token       |
| `/api/auth/verify/`  | GET    | Yes           | Verify token validity      |
| `/api/auth/profile/` | GET    | Yes           | Get current user profile   |

### Admin Interface

- **URL**: `http://localhost:8000/admin/`
- **Default Credentials**:
  - Username: `admin`
  - Password: `admin123`
  - ⚠️ **IMPORTANT**: Change default password immediately!

## Network Configuration

### Local Network Access

The application is accessible from devices on the same network using:
- **Frontend**: `http://<host-ip>:3000`
- **Backend**: `http://<host-ip>:8000`
- **Admin**: `http://<host-ip>:8000/admin`

### CORS Configuration

Backend allows requests from:
- `http://localhost:3000`
- `http://127.0.0.1:3000`

For network access, add host machine's IP to `CORS_ALLOWED_ORIGINS` in `backend/wollee_project/settings.py`:
```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://192.168.1.100:3000",  # Add your network IP
]
```

## Database Schema

### Current Models (v0.2)

#### User (Django built-in)
- `id`: Primary key
- `username`: Unique username
- `email`: Email address
- `password`: Hashed password
- `first_name`: User's first name
- `last_name`: User's last name
- `is_staff`: Admin access flag
- `is_active`: Account active status
- `date_joined`: Account creation date

### Future Models (v0.4+)

#### Device (Coming in v0.4)
- `id`: Primary key
- `name`: Device name
- `mac_address`: MAC address for WoL
- `ip_address`: IP address (optional)
- `description`: Device description
- `created_by`: Foreign key to User
- `created_at`: Timestamp
- `updated_at`: Timestamp

## Docker Configuration

### Container Restart Policies

All containers use `restart: unless-stopped` to ensure:
- Automatic restart on failure
- Restart on system reboot
- Manual stop is respected

### Volume Management

- **postgres_data**: Named volume for database persistence
- **Backend mount**: Bind mount for development hot-reload
- **Frontend mount**: Bind mount with node_modules exclusion

### Health Checks

- **Database**: `pg_isready` command checks PostgreSQL availability
- **Interval**: 10 seconds
- **Timeout**: 5 seconds
- **Retries**: 5 attempts before marking unhealthy

## Development Workflow

### Starting the Application

```bash
# First time or after dependency changes
docker-compose up --build

# Subsequent starts
docker-compose up
```

### Stopping the Application

```bash
# Stop containers
docker-compose down

# Stop and remove volumes (⚠️ deletes database)
docker-compose down -v
```

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f db
```

### Accessing Containers

```bash
# Backend shell
docker exec -it wollee_backend sh

# Database shell
docker exec -it wollee_db psql -U wollee_user -d wollee_db

# Frontend shell
docker exec -it wollee_frontend sh
```

## Security Considerations

### Environment Variables

- Never commit `.env` file to version control
- Use `.env.example` as a template
- Change default passwords in production

### Default Credentials

⚠️ **CRITICAL**: Change these immediately after first deployment:
- Database password: `POSTGRES_PASSWORD` in `.env`
- Django secret key: `DJANGO_SECRET_KEY` in `.env`
- Admin password: Use Django admin interface

### Production Readiness Checklist (v0.8+)

- [ ] Change all default passwords
- [ ] Generate secure Django SECRET_KEY
- [ ] Set `DEBUG=False` in production
- [ ] Configure proper ALLOWED_HOSTS
- [ ] Setup HTTPS/SSL certificates
- [ ] Configure proper CORS origins
- [ ] Implement rate limiting
- [ ] Setup database backups
- [ ] Configure log rotation
- [ ] Setup monitoring and alerts

## Troubleshooting

### Common Issues

1. **Port already in use**:
   - Change ports in `.env` file
   - Or stop conflicting services

2. **Database connection refused**:
   - Wait for database health check to pass
   - Check logs: `docker-compose logs db`

3. **Frontend can't reach backend**:
   - Verify `REACT_APP_API_URL` in frontend environment
   - Check CORS settings in Django

4. **Migrations not applied**:
   - Container runs migrations automatically
   - Manual run: `docker exec -it wollee_backend python manage.py migrate`

5. **Static files not loading**:
   - Run: `docker exec -it wollee_backend python manage.py collectstatic`

## Version Status

**Current Version**: v0.2

**Implemented Features**:
- ✅ Docker infrastructure with centralized port management
- ✅ PostgreSQL database with persistence
- ✅ Django project with JWT authentication
- ✅ REST API endpoints for authentication
- ✅ React frontend with login and protected routes
- ✅ Automatic migrations and superuser creation
- ✅ Django admin interface

**Next Version** (v0.3):
- Frontend authentication integration
- Login page with JWT token management
- Protected dashboard route
- Token refresh logic

**Future Versions**:
- v0.4: Device management backend & WoL functionality
- v0.5: Device management frontend UI
- v0.6: Comprehensive testing suite
- v0.7: Admin interface enhancements
- v0.8: Security hardening
- v0.9: Cloudflare tunnel setup
- v1.0: Production release with monitoring

---

*Last Updated: v0.2 - February 5, 2026*
