# Changelog

All notable changes to the Wollee project.

## [Unreleased]

### Added
- Live online/offline status for every device, refreshed every 30 seconds while the dashboard is open
- After pressing Wake, the card waits (up to 3 minutes) and reports when the device is actually online, or why not
- Status probes: TCP connect to the check port, ARP (works even when a firewall blocks ping), ping as fallback
- Detection of devices whose IP changed (found by MAC in the ARP cache), with a "Use this IP" button
- "Last seen online" timestamp per device
- API: `GET /api/devices/{id}/status/` and `GET /api/devices/status/`
- Backend test suite for status checks (`python manage.py test devices`)

### Changed
- The wake endpoint no longer blocks for 2 seconds; the frontend polls status instead
- Backend image now includes `ping` and `arping`

### Fixed
- PostgreSQL is now published on 127.0.0.1 only instead of every interface, so it is no longer reachable from the LAN
- Clearing the TCP Check Port field no longer fails with "A valid integer is required"

### Known Issues
- Minor UI glitches in frontend input fields when entering new device data (data saves correctly)

## [v0.9] - Production Security & External Access

### Security Improvements
- Removed automatic admin user creation for security
- Superuser must now be created manually: `docker-compose exec backend python manage.py createsuperuser`
- Added CSRF protection configuration
- Added support for external access via reverse proxy/tunnel
- Dynamic CORS configuration from environment variables
- Secure defaults in `.env.example`

### Configuration
- All environment variables centralized in root `.env` file
- Frontend API URL configurable via `REACT_APP_API_URL`
- Support for both LAN and external access simultaneously
- Created `settings_example.py` for Django configuration template

### Documentation
- Complete deployment guide with security checklist
- User management guide
- External access configuration examples

### Changed
- Backend no longer auto-creates admin user on startup
- Django settings read CORS origins from environment
- Production defaults: DEBUG=False, strong passwords required

### Security Notes
**Breaking Change**: No default admin user created automatically.
- After first deployment, run: `docker-compose exec backend python manage.py createsuperuser`
- Choose secure username and strong password
- See DEPLOYMENT.md for security best practices

## [v0.5] - Device Management Frontend

### Added
**Working Wake-on-LAN**: Tested and verified with physical devices

**Dashboard Component:**
- Device grid with responsive layout
- Filter buttons (All/Active/Inactive)
- Loading and error states
- Empty state for new users

**Device Card Component:**
- Status badges
- Device information display
- Wake button with feedback
- Edit and Delete functionality
- Real-time success/error messages

**Device Form Component:**
- Modal form for add/edit operations
- All device fields including network configuration
- Client-side validation (MAC address, IP formats)
- Help text for broadcast addresses

**Frontend Services:**
- Complete deviceAPI with CRUD operations
- Wake-on-LAN trigger via API
- Error handling and retries

**Styling:**
- Modern responsive design
- Mobile breakpoints (768px, 480px)
- Loading animations
- Hover effects and transitions

## [v0.4] - Device Management Backend & Wake-on-LAN

### Added
**Device Model:**
- name, mac_address, ip_address
- broadcast_address, port (UDP), tcp_check_port
- active status and last_wol_sent timestamp
- Owner relationship (foreign key to User)

**Wake-on-LAN Implementation:**
- Custom magic packet generator
- UDP broadcast socket with proper permissions
- Network-specific broadcast addressing
- Optional TCP port checking

**API Endpoints:**
- Full CRUD: GET, POST, PUT, PATCH, DELETE for devices
- Special endpoint: POST `/api/devices/{id}/wake/` sends WoL packet
- Filtering by active status
- User-scoped queries (devices belong to users)

**Serializers:**
- DeviceSerializer with all fields
- User association handling
- Last wake timestamp tracking

**Admin Interface:**
- Device management in Django admin
- Inline device display on user pages
- Custom list display and filters

### Technical Details
- UDP socket binds to 0.0.0.0 with SO_BROADCAST
- Supports custom broadcast addresses per device
- Host networking required (configured in docker-compose)

## [v0.3] - React Frontend & Authentication

### Added
**Authentication Context:**
- Global auth state management
- Persistent login via localStorage
- Automatic token refresh on 401 errors
- Login/logout functionality

**Components:**
- Login page with form validation
- Dashboard (placeholder, filled in v0.5)
- ProtectedRoute wrapper
- Responsive design

**API Service:**
- Axios instance with JWT interceptors
- Automatic token inclusion in headers
- Token refresh logic
- Error handling

**Features:**
- JWT-based authentication
- Protected routes requiring login
- Persistent sessions
- Logout with cleanup

## [v0.2] - Django Backend & Authentication API

### Added
**Authentication App:**
- JWT-based authentication using simplejwt
- Custom serializers for login/register
- User profile endpoints

**API Endpoints:**
- POST `/api/auth/login/` - Login and get tokens
- POST `/api/auth/logout/` - Logout (optional cleanup)
- POST `/api/auth/refresh/` - Refresh access token
- GET `/api/auth/verify/` - Verify token validity
- GET `/api/auth/profile/` - Get user profile

**Security:**
- JWT token authentication
- Token expiration (configurable)
- Refresh token rotation
- Protected endpoints

**Admin:**
- Django admin panel enabled
- User management interface
- Custom admin configurations

### Configuration
- REST Framework with JWT authentication
- CORS headers for frontend communication
- Database migrations auto-run on startup
- Static files collection

## [v0.1] - Docker Infrastructure

### Added
**Database:**
- PostgreSQL 15 Alpine
- Persistent volume for data
- Health checks
- Auto-initialization

**Backend:**
- Django 4.2 with Python 3.11
- Auto-migration on startup
- Static files collection
- Development server on port 8000
- Host networking mode for Wake-on-LAN

**Frontend:**
- React 18 application
- Node 18 Alpine
- Development server on port 3000
- Hot reload support

**Configuration:**
- Centralized `.env` file for all configuration
- Port management via environment variables
- Network configuration (HOST_IP for LAN access)
- Database credentials
- JWT settings

**Docker Compose:**
- Three services: db, backend, frontend
- Dependent startup (db -> backend -> frontend)
- Volume mounts for development
- Health checks

### Technical Details
- Backend uses host networking (required for WoL)
- Frontend and database use bridge networking
- Environment variables passed to all services
- Automatic migrations and static collection

## Version History

- **v0.9**: Production security and external access support
- **v0.5**: Device management frontend (Wake-on-LAN working)
- **v0.4**: Device management backend and WoL implementation
- **v0.3**: React frontend with authentication
- **v0.2**: Django backend with JWT authentication
- **v0.1**: Docker infrastructure

## Upgrade Notes

### From any version to latest

1. Pull latest code
2. Copy your existing `.env` settings before updating
3. Compare `.env.example` for new variables
4. Update `backend/wollee_project/settings.py` if customized (or use `settings_example.py` as reference)
5. Rebuild containers: `docker-compose down && docker-compose build && docker-compose up -d`
6. Run migrations: `docker-compose exec backend python manage.py migrate`
7. If no admin user exists, create one: `docker-compose exec backend python manage.py createsuperuser`
