# Wollee - Architecture Documentation

Technical architecture and system design documentation.

## Project Structure

```
wollee/
├── backend/                           # Django REST API
│   ├── wollee_project/               # Main Django project
│   │   ├── settings.py                # Project settings (copy from settings_example.py)
│   │   ├── settings_example.py        # Settings template
│   │   ├── urls.py                    # Main URL routing
│   │   ├── wsgi.py                    # WSGI configuration
│   │   └── asgi.py                    # ASGI configuration
│   ├── authentication/               # Authentication app
│   │   ├── serializers.py            # DRF serializers
│   │   ├── views.py                  # API views
│   │   └── urls.py                   # App URL routing
│   ├── devices/                      # Device management app
│   │   ├── models.py                 # Device model
│   │   ├── serializers.py            # Device serializers
│   │   ├── views.py                  # Device API views
│   │   └── urls.py                   # Device routing
│   ├── requirements.txt              # Python dependencies
│   ├── Dockerfile                    # Backend container
│   └── manage.py                     # Django management
├── frontend/                         # React application
│   ├── src/
│   │   ├── components/              # React components
│   │   │   ├── Login.js             # Login page
│   │   │   ├── Dashboard.js         # Device management dashboard
│   │   │   ├── DeviceCard.js        # Individual device display
│   │   │   ├── DeviceForm.js        # Add/edit device form
│   │   │   └── ProtectedRoute.js    # Auth protection wrapper
│   │   ├── context/
│   │   │   └── AuthContext.js       # Global auth state
│   │   ├── services/
│   │   │   └── api.js               # API client with interceptors
│   │   ├── App.js                   # Main app component
│   │   └── index.js                 # Entry point
│   ├── package.json                 # Node dependencies
│   └── Dockerfile                   # Frontend container
├── documentation/                   # Documentation
│   ├── README.md                    # Documentation index
│   ├── USER_GUIDE.md                # User guide
│   ├── DEPLOYMENT.md                 # Deployment guide
│   ├── ARCHITECTURE.md              # This file
│   └── CHANGELOG.md                 # Version history
├── docker-compose.yml               # Container orchestration
├── .env                             # Environment config (not in git)
├── .env.example                     # Environment template
└── .gitignore                       # Git ignore rules
```

## System Architecture

### Services

**Database (PostgreSQL 15)**
- Persistent data storage
- Automatic health checks
- Named volume for data persistence

**Backend (Django/Python)**
- REST API with Django REST Framework
- JWT authentication
- Wake-on-LAN packet generation
- Host networking mode (required for WoL)
- Auto-migration on startup

**Frontend (React/Node)**
- Modern single-page application
- JWT token management
- Responsive design
- API communication via axios

### Port Configuration

Configured via `.env` file:

| Service    | Default Port | Environment Variable |
|-----------|--------------|---------------------|
| Frontend  | 3000         | FRONTEND_PORT       |
| Backend   | 8000         | BACKEND_PORT        |
| PostgreSQL| 5432         | POSTGRES_PORT       |

Change ports by editing `.env` and restarting containers.

## Network Architecture

### Docker Networking

**Backend**: Uses `network_mode: host`
- Required for Wake-on-LAN broadcast packets
- Directly accesses host network stack
- Required for Wake-on-LAN broadcast packets
- Directly accesses host network stack
- Allows UDP broadcast to reach LAN devices

**Frontend & Database**: Bridge network
- Standard Docker networking
- Services communicate via container names

### CORS Configuration

Backend configured to accept requests from:
- localhost (development)
- Configured HOST_IP (LAN access)
- Additional origins via `CORS_ALLOWED_ORIGINS` environment variable

Configured in `settings.py` with environment variable support for flexibility.

## Authentication System

### JWT Token Flow

1. **Login**: POST to `/api/auth/login/`
   - Validates credentials
   - Returns access token (60 min) and refresh token (24 hours)
   - Frontend stores tokens in localStorage

2. **Authenticated Requests**:
   - Access token sent in Authorization header: `Bearer <token>`
   - axios interceptor automatically adds token
   - Backend validates token on each request

3. **Token Refresh**:
   - When access token expires (401 error)
   - axios interceptor automatically calls `/api/auth/refresh/`
   - New access token obtained and request retried

4. **Logout**:
   - POST to `/api/auth/logout/` with refresh token
   - Tokens cleared from localStorage
   - User redirected to login

### Security Features

- Password hashing (Django defaults)
- JWT token expiration
- Refresh token rotation support
- Protected API endpoints (DRF permissions)
- CSRF protection for admin interface

## Database Schema

### User Model (Django built-in)
- id (primary key)
- username (unique)
- email
- password (hashed)
- is_staff (admin access)
- is_active (account status)
- date_joined

### Device Model
- id (primary key)
- name (device identifier)
- mac_address (6-byte MAC for WoL, stored as string)
- ip_address (optional, for status checking)
- broadcast_address (network broadcast, e.g., 192.168.1.255)
- port (UDP port for WoL, typically 9 or 7)
- tcp_check_port (optional port to verify device is online)
- active (boolean status flag)
- last_wol_sent (timestamp of last wake)
- owner (foreign key to User)
- created_at (timestamp)
- updated_at (timestamp)

### Relationships
- One User can have many Devices
- Each Device belongs to one User
- Users can only see their own devices

## API Endpoints

### Authentication (`/api/auth/`)

| Endpoint   | Method | Auth | Description |
|-----------|--------|------|-------------|
| `/login/` | POST   | No   | Login and get tokens |
| `/logout/` | POST   | Yes  | Logout |
| `/refresh/` | POST   | No   | Refresh access token |
| `/verify/` | GET    | Yes  | Verify token |
| `/profile/` | GET   | Yes  | Get user profile |

### Devices (`/api/devices/`)

| Endpoint | Method | Auth | Description |
|---------|--------|------|-------------|
| `/` | GET | Yes | List user's devices |
| `/` | POST | Yes | Create device |
| `/{id}/` | GET | Yes | Get device details |
| `/{id}/` | PUT | Yes | Update device |
| `/{id}/` | PATCH | Yes | Partial update |
| `/{id}/` | DELETE | Yes | Delete device |
| `/{id}/wake/` | POST | Yes | Send WoL packet |

Query parameters for listing:
- `?active=true` - Filter active devices only
- `?active=false` - Filter inactive devices only

## Wake-on-LAN Implementation

### Magic Packet Structure
- 6 bytes of 0xFF (synchronization stream)
- Target MAC address repeated 16 times
- Total: 102 bytes

### Implementation Details
```python
def send_wake_on_lan(self):
    # Construct magic packet
    mac_bytes = bytes.fromhex(self.mac_address.replace(':', ''))
    magic_packet = b'\xFF' * 6 + mac_bytes * 16
    
    # Create UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    
    # Send to broadcast address
    sock.sendto(magic_packet, (self.broadcast_address, self.port))
```

### Requirements
- Backend must use host networking (`network_mode: host`)
- Broadcast address must match network (e.g., 192.168.1.255)
- Target device must have WoL enabled in BIOS
- Target device must be on wired Ethernet

### Status Checks
Implemented in `backend/devices/status.py`, exposed at `GET /api/devices/{id}/status/` and
`GET /api/devices/status/` (devices probed concurrently). Probe order per device:

1. **TCP** connect to `tcp_check_port`. A completed handshake or a refusal (RST) both mean the host is up.
2. **ARP** via `arping`. This can't be blocked by host firewalls, and the reply MAC is compared with the device MAC.
   It needs host networking (already required for WoL).
3. **ICMP** ping, for targets off the local subnet or when `arping` is unavailable.

If the configured IP doesn't answer, `/proc/net/arp` is searched for the device's MAC. A match that
answers is reported with `detected_ip` (DHCP drift). An online result updates `last_seen_online`.

The wake endpoint returns immediately. The frontend polls the status endpoint every 5 s for up to
3 minutes, and treats the device as "ready" only once its TCP check port answers (if one is set),
because some NICs answer ARP while the PC is asleep.

## Docker Configuration

### Container Lifecycle

**Startup Order**:
1. Database starts and performs health check
2. Backend waits for database, then:
   - Runs migrations
   - Collects static files
   - Starts server
3. Frontend starts (depends on backend)

**Restart Policy**: `unless-stopped`
- Containers restart on failure
- Containers restart on system reboot
- Manual stop is respected

### Volume Management

**postgres_data** (named volume):
- Persistent database storage
- Survives container removal
- Only deleted with `docker-compose down -v`

**Backend/Frontend** (bind mounts):
- Development: Local code mounted for hot-reload
- Production: Code copied during build

### Health Checks

**Database**:
- Command: `pg_isready -U wollee_user`
- Interval: 10 seconds
- Timeout: 5 seconds
- Retries: 5

## Environment Configuration

All configuration via `.env` file:

**Required Variables**:
- `HOST_IP` - Server LAN IP address
- `POSTGRES_PASSWORD` - Database password
- `DJANGO_SECRET_KEY` - Django secret key

**Optional Variables**:
- `BACKEND_PORT` - Backend port (default: 8000)
- `FRONTEND_PORT` - Frontend port (default: 3000)
- `POSTGRES_PORT` - Database port (default: 5432), published on 127.0.0.1 only
- `DJANGO_DEBUG` - Debug mode (default: True)
- `DJANGO_ALLOWED_HOSTS` - Comma-separated hosts
- `CORS_ALLOWED_ORIGINS` - Comma-separated origins
- `REACT_APP_API_URL` - API URL for frontend
- `JWT_ACCESS_TOKEN_LIFETIME` - Minutes (default: 60)
- `JWT_REFRESH_TOKEN_LIFETIME` - Minutes (default: 1440)

## Development Workflow

### First Time Setup
```bash
cp .env.example .env
# Edit .env with your settings
docker-compose up --build
docker-compose exec backend python manage.py createsuperuser
```

### Daily Development
```bash
# Start
docker-compose up

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Making Changes

**Backend Changes**:
- Code changes auto-reload (bind mount)
- Model changes require: `docker-compose exec backend python manage.py makemigrations`
- Then: `docker-compose exec backend python manage.py migrate`

**Frontend Changes**:
- Auto-reload via webpack dev server
- Dependency changes require rebuild

**Environment Changes**:
- Edit `.env` file
- Restart: `docker-compose down && docker-compose up -d`

### Accessing Containers

```bash
# Django shell
docker-compose exec backend python manage.py shell

# Database shell
docker-compose exec db psql -U wollee_user wollee_db

# Backend bash
docker-compose exec backend sh

# Frontend bash
docker-compose exec frontend sh
```

## Security Considerations

### Production Checklist
- [ ] Change `POSTGRES_PASSWORD` from default
- [ ] Generate secure `DJANGO_SECRET_KEY`
- [ ] Set `DJANGO_DEBUG=False`
- [ ] Configure specific `DJANGO_ALLOWED_HOSTS`
- [ ] Use HTTPS/TLS (reverse proxy with SSL)
- [ ] Restrict `CORS_ALLOWED_ORIGINS` to known origins
- [ ] Regular database backups
- [ ] Update dependencies regularly
- [ ] Monitor logs for suspicious activity

### Django Settings Security
Copy `settings_example.py` to `settings.py` and customize:
- Add specific domains to `CSRF_TRUSTED_ORIGINS`
- Review `ALLOWED_HOSTS` for your deployment
- Consider additional middleware for production

## Troubleshooting

### Common Issues

**Wake-on-LAN doesn't work**:
- Verify `network_mode: host` in docker-compose.yml
- Check broadcast address matches network
- Ensure device has WoL enabled in BIOS
- Use Ethernet, not WiFi

**CORS errors in browser**:
- Check `CORS_ALLOWED_ORIGINS` includes frontend URL
- Verify frontend `REACT_APP_API_URL` is correct
- Restart backend after changes

**Database connection errors**:
- Wait for health check (10-30 seconds on first start)
- Check logs: `docker-compose logs db`
- Verify `POSTGRES_PASSWORD` matches in all services

**Port conflicts**:
- Edit `.env` to change ports
- Restart: `docker-compose down && docker-compose up`

## Performance Considerations

### Development vs Production

**Current (Development)**:
- Django runserver (single-threaded)
- React dev server with hot reload
- Debug mode enabled
- Verbose logging

**Production Recommendations**:
- Use gunicorn/uvicorn for Django
- Serve React build via nginx
- Enable production optimizations
- Set up logging aggregation
- Use connection pooling for database

### Scaling Considerations

Current architecture suitable for:
- Small to medium deployments (< 100 devices)
- Single server deployment
- Local network usage

For larger deployments consider:
- Separate database server
- Redis for caching
- Load balancer for multiple backends
- CDN for static assets
