# Changelog

All notable changes to the Wollee project will be documented in this file.

## [v0.9] - 2026-02-05 🌐 Cloudflare Tunnel & Production Security

### 🔒 Security Hardening

**Removed Unsafe Auto-Created Admin User:**
- Removed automatic `ensure_superuser` command from docker-compose
- Deleted default `admin/admin123` user (major security improvement)
- Superuser must now be created manually via `docker-compose exec backend python manage.py createsuperuser`

**CSRF Protection for Cloudflare:**
- Added `CSRF_TRUSTED_ORIGINS` to Django settings
- Configured trusted origins for:
  - Local development (localhost, 127.0.0.1)
  - LAN access (HOST_IP)
  - Cloudflare domains (wollee.dockforge.xyz, wollee-api.dockforge.xyz)
- Django admin now works correctly via Cloudflare tunnel

**Production Configuration:**
- Set `DJANGO_DEBUG=False` in .env
- Added Cloudflare domains to `DJANGO_ALLOWED_HOSTS`
- Configured CORS for HTTPS Cloudflare access
- Generated strong `DJANGO_SECRET_KEY`
- Updated `POSTGRES_PASSWORD` to secure value

### 🌐 Cloudflare Tunnel Integration

**Frontend Access:**
- https://wollee.dockforge.xyz → React frontend (port 3333)

**Backend API Access:**
- https://wollee-api.dockforge.xyz → Django API (port 8888)

**Centralized Configuration:**
- All environment variables in single root `.env` file
- `REACT_APP_API_URL` set to Cloudflare backend URL for universal access
- Frontend `.env.example` added as reference (actual config in root `.env`)
- Support for both LAN and Cloudflare access simultaneously

**Configuration:**
- Backend settings with environment-based `CORS_ALLOWED_ORIGINS`
- Frontend receives `REACT_APP_API_URL` from docker-compose environment
- Single source of truth for all configuration values

### 📚 New Documentation

**[USER_MANAGEMENT.md](USER_MANAGEMENT.md):**
- Complete guide to user management
- Creating secure superusers
- Managing users via Django admin
- Password reset procedures
- Security best practices
- Troubleshooting authentication issues
- Quick reference commands

**[cloudflare-setup.md](cloudflare-setup.md):**
- Cloudflare tunnel configuration steps
- DNS setup for wollee domains
- config.yml ingress rules
- Testing Cloudflare access

**[DEPLOYMENT.md](DEPLOYMENT.md):**
- Production deployment checklist
- Security pre-deployment steps
- Superuser creation in step 3
- Post-deployment testing
- Troubleshooting guide
- Rollback procedures

### Changed

**docker-compose.yml:**
- Removed `python manage.py ensure_superuser` from backend command
- Backend now only runs: migrate, collectstatic, runserver

**backend/wollee_project/settings.py:**
- Reads `CORS_ALLOWED_ORIGINS` from environment variable
- Added `CSRF_TRUSTED_ORIGINS` configuration
- Dynamic CORS configuration based on environment

**.env:**
- `DJANGO_DEBUG=False` (production mode)
- Added `CLOUDFLARE_FRONTEND_URL` and `CLOUDFLARE_BACKEND_URL`
- Added `CORS_ALLOWED_ORIGINS` with Cloudflare domains
- Updated to secure credentials

### Security Notes

⚠️ **Breaking Change**: No default admin user is created automatically.
- **Action Required**: After deployment, run `docker-compose exec backend python manage.py createsuperuser`
- Choose a secure username (NOT 'admin') and strong password
- See [USER_MANAGEMENT.md](USER_MANAGEMENT.md) for complete guide

✅ **Benefits:**
- No default credentials to exploit
- Forced secure password selection
- Administrators choose unique usernames
- Audit trail of who created the superuser

## [v0.5] - 2026-02-05 🎉 VERIFIED WORKING!

### 🚀 Major Achievement: REAL DEVICE TEST PASSED!

**VERIFIED**: Physical devices successfully wake up via web frontend interface!

### Added - Device Management Frontend (v0.5)

**Components:**
- **Dashboard Component**: Full device management interface
  - Device grid with responsive layout (auto-fill, minmax 350px)
  - Filter buttons (All/Active/Inactive) with visual feedback
  - Empty state UI for new users
  - Loading states with spinner animation
  - Error handling with retry functionality
- **DeviceCard Component**: Individual device display
  - Status badge (active/inactive) with color coding
  - Device information display (name, MAC, IP, broadcast:port)
  - Wake button with loading spinner and success/error feedback
  - Edit and Delete buttons with confirmation dialogs
  - Real-time feedback messages (auto-dismiss after 5s)
  - formatTimestamp for last_wol_sent display
- **DeviceForm Component**: Modal form for add/edit
  - All device fields including network configuration
  - Client-side validation (MAC address, IP address formats)
  - Two-column layout for port fields (port and tcp_check_port)
  - Help text for broadcast addresses and common TCP ports
  - Form validation and error display

**Frontend Services:**
- deviceAPI in api.js with methods:
  - getDevices(params): List devices with filtering
  - createDevice(data): Add new device
  - updateDevice(id, data): Full update
  - patchDevice(id, data): Partial update
  - deleteDevice(id): Remove device
  - wakeDevice(id): Send WoL magic packet

**Styling (App.css):**
- Modern gradient design (purple/green theme)
- Responsive grid layout with mobile breakpoints
- Device cards with hover effects (translateY, box-shadow)
- Smooth animations and transitions
- Modal overlay with fade-in animation
- Loading spinner animations
- Mobile-optimized (768px, 480px breakpoints)
- Professional color scheme and typography

### Added - Enhanced Wake-on-LAN Network Configuration (v0.4 enhancement)

**Critical Docker Configuration:**
- Backend service now uses `network_mode: "host"` - **REQUIRED for WoL!**
- Without host networking, broadcast packets cannot reach LAN devices
- Database connection updated to use `localhost` instead of service name
- This configuration is **VERIFIED WORKING** with real devices

**Device Model Enhancements:**
- `broadcast_address` field (default: 255.255.255.255)
  - Allows subnet-specific broadcast (e.g., 192.168.1.255)
  - Network-specific broadcast works better than global
- `port` field (default: 9)
  - Configurable UDP port (typically 7 or 9)
- `tcp_check_port` field (optional)
  - Verify device came online after WoL
  - Common ports: 22 (SSH), 445 (SMB), 3389 (RDP)

**Wake-on-LAN Implementation:**
- Custom Python socket-based magic packet sender
- `send_magic_packet()`: Creates and sends UDP broadcast with SO_BROADCAST flag
- `check_device_online()`: TCP port checking to verify device is awake
- Magic packet structure: 6 bytes 0xFF + 16 repetitions of MAC address
- Configurable broadcast address and port per device
- Optional online verification via TCP port check

**API Enhancements:**
- Wake endpoint supports `?check_online=true` query parameter
- Returns broadcast address and port used in response
- Returns device_online status if TCP check configured

### Fixed - Docker Networking for Broadcast Packets

**Problem**: Docker's default bridge networking isolates containers and blocks broadcast packets, preventing Wake-on-LAN from working.

**Solution**: 
- Changed backend service to use `network_mode: "host"` in docker-compose.yml
- Updated Django settings to connect to database via `localhost` instead of service name
- Backend container now shares host's network stack
- Broadcast packets can now reach physical LAN devices

**Impact**: This was the critical fix that enabled real device wake-up functionality!

### Documentation Updates

- Updated README.md with:
  - Current version status (v0.5 Complete ✅)
  - **VERIFIED WORKING** badge and success message
  - Complete Wake-on-LAN configuration guide
  - Docker networking critical configuration section
  - Comprehensive troubleshooting guide
  - API endpoints table including device management
  - Real working configuration example
  
- Updated v0.1-v0.2-complete.md with:
  - v0.5 verification checkmarks
  - Success announcement
  - Critical Docker networking configuration explanation
  - Verified working device configuration
  - Enhanced troubleshooting section

- Created CHANGELOG.md (this file)

### Tested & Verified ✅

- ✅ Device CRUD operations via API
- ✅ Device CRUD operations via frontend UI
- ✅ Wake-on-LAN API endpoint sends packets
- ✅ Frontend Wake button triggers WoL
- ✅ Real-time success/error feedback in UI
- ✅ Responsive design on desktop, tablet, mobile
- ✅ Filter functionality (All/Active/Inactive)
- ✅ Form validation (MAC address, IP address)
- ✅ **PHYSICAL DEVICE WAKES UP VIA FRONTEND!** 🚀

---

## [v0.4] - 2026-02-04

### Added - Device Management & Wake-on-LAN Backend

**Device Model:**
- Device model with fields: name, mac_address, ip_address, description, is_active
- MAC address validation (RegexValidator)
- IP address validation (RegexValidator)
- normalize_mac_address() method
- Timestamps (created_at, updated_at)
- last_wol_sent tracking

**API Endpoints:**
- `/api/devices/` - List devices (GET), Create device (POST)
- `/api/devices/{id}/` - Retrieve (GET), Update (PUT/PATCH), Delete (DELETE)
- `/api/devices/{id}/wake/` - Send Wake-on-LAN packet (POST)

**Serializers:**
- DeviceSerializer for CRUD operations
- DeviceWakeSerializer for WoL responses

**Django Admin:**
- Device admin interface
- Custom list display
- Search and filter capabilities

**Migrations:**
- 0001_initial.py: Initial Device model

### Dependencies
- wakeonlan==3.1.0 added to requirements.txt

---

## [v0.3] - 2026-02-04

### Completed as part of v0.2
Frontend authentication was implemented together with v0.2 backend authentication.

---

## [v0.2] - 2026-02-04

### Added - Backend & Frontend Authentication

**Backend (Django):**
- Django REST Framework setup
- JWT authentication (djangorestframework-simplejwt)
- User model and authentication endpoints:
  - `/api/auth/login/` - Login with JWT tokens
  - `/api/auth/refresh/` - Refresh access token
  - `/api/auth/verify/` - Verify token
  - `/api/auth/logout/` - Logout
  - `/api/auth/profile/` - User profile
- Superuser auto-creation via management command (ensure_superuser)
- Django admin interface
- CORS configuration for frontend access
- Database migrations auto-run on container start

**Frontend (React):**
- React app initialization with routing (React Router v6)
- Login component with form validation
- JWT token storage in localStorage
- Protected route wrapper (ProtectedRoute component)
- AuthContext for authentication state management
- Axios interceptors for JWT token injection
- Navigation structure
- Page layouts (Login, Dashboard)

**Authentication Flow:**
- User logs in → receives access + refresh tokens
- Tokens stored in localStorage
- Protected routes check authentication
- Automatic token refresh on 401 responses
- Logout clears tokens and redirects to login

### Configuration
- LAN access configured:
  - Backend: 0.0.0.0:8888
  - Frontend: 0.0.0.0:3333
  - PostgreSQL: 5435:5432
- CORS configured for network access
- Default admin credentials: admin/prova123

### Documentation
- v0.1-v0.2-complete.md created with full implementation details
- lan-access-fixed.md with network configuration guide

---

## [v0.1] - 2026-02-04

### Added - Project Foundation & Docker Infrastructure

**Project Structure:**
- Created folder structure: `/backend`, `/frontend`, `/documentation`
- Centralized port management via .env file
- Git repository initialization

**Docker Setup:**
- docker-compose.yml with three services:
  - PostgreSQL database (port 5435)
  - Django backend (port 8888)
  - React frontend (port 3333)
- Backend Dockerfile with Django auto-setup
- Frontend Dockerfile with React development server
- Database health checks
- Volume mounts for development
- Auto-migrations on container start
- Auto npm install on container start

**Environment Configuration:**
- .env file for centralized configuration:
  - Port assignments
  - Database credentials
  - Django secret key
  - Host IP for network access

**Documentation:**
- architecture.md documenting system design
- versioning_initial_idea.md with roadmap (v0.1 to v1.0)
- README.md with quick start guide

### Verified
- ✅ All containers start successfully
- ✅ Database initializes and accepts connections
- ✅ Auto-migrations work
- ✅ Ports accessible on local network

---

## Development Guidelines

### Versioning Strategy
- v0.x: Pre-production development versions
- v1.0: First production-ready release
- Semantic versioning after v1.0

### Changelog Format
Following [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) principles:
- **Added**: New features
- **Changed**: Changes to existing functionality  
- **Deprecated**: Soon-to-be removed features
- **Removed**: Removed features
- **Fixed**: Bug fixes
- **Security**: Security fixes

---

**Next Milestone**: v0.6 - Testing & Quality Assurance
