# wollee
A docker web application to turn on configured devices with wake on lan.

1. ALL THE DOCUMENTATION SHOULD GO INSIDE THE /documentation FOLDER. DO NOT MIX IT UP AND KEEP IT UPDATED WITHOUT CREATING A LOT OF NEW FILES EVERY TIME
2. Have a functioning web login logic with JWT with postgresql, django and react. Login should be accessible from devices on the same network, later I will configure cloudflare tunnel for external connectivity.
3. Port management for docker containers is vital. To avoid conflict we should have a centralized and reliable way to set ports for the services in the docker-compose file. 
4. We should be having separate folders at the same level for /backend /frontend and /documentation. 
5. All the installation, migrations should happen inside the dockerfile when relaunched with docker-compose up, not explicitly with docker exec. Also npm install should be created the first time inside the container.
6. The frontend should be pretty simple. Login, Dashboard with already configured devices with buttons to wol and a way to register new devices.
7. Users cannot register on their own, they need to be added via django admin interface. Superuser can use the application via frontend as a regular user.

versioning idea:

I'll help you create a versioning plan for your Wake-on-LAN application. Let me first explore the current state of your workspace to understand what exists.  

Read [](file:///c%3A/Users/loren/OneDrive/Documenti/GitHub/wollee)

Searched codebase for "docker compose dockerfile backend frontend configuration", 1 result

Now I can see this is a fresh project. Let me create a structured versioning plan for building your Wake-on-LAN application from the ground up. 

Asked 3 questions (Version 1.0, Priorities, Testing)

Perfect! Now I'll create a comprehensive versioning plan for your application.

## Plan: Wake-on-LAN Application Versioning Roadmap

Building a production-ready Wake-on-LAN web application with Docker, Django, React, and PostgreSQL. The roadmap progresses from foundational infrastructure through core functionality to production features including Cloudflare tunnel, monitoring, and backups. Testing is integrated throughout.

**Versions**

### v0.1 - Project Foundation & Docker Infrastructure
- Create folder structure: /backend, /frontend, /documentation
- Setup docker-compose.yml with centralized port management (use environment variables or `.env` file)
- Create backend/Dockerfile with Django, auto-migrations, and dependency installation
- Create frontend/Dockerfile with React, auto npm install
- Setup PostgreSQL service in docker-compose
- Create documentation/architecture.md documenting port assignments and service structure
- **Verification**: `docker-compose up` successfully starts all services, database initialized

### v0.2 - Backend Authentication Core
- Django project initialization with PostgreSQL connection
- User model and JWT authentication setup (djangorestframework-simplejwt)
- API endpoints: `/api/auth/login`, `/api/auth/refresh`, `/api/auth/verify`
- Django admin interface configured
- Superuser creation automation in Dockerfile entrypoint
- Database migrations auto-run on container start
- **Verification**: Login via API returns JWT token, Django admin accessible

### v0.3 - Frontend Authentication
- React app initialization with routing (React Router)
- Login page component with form validation
- JWT token storage (localStorage/sessionStorage)
- Protected route wrapper component
- Axios/Fetch configuration with JWT interceptors
- Basic navigation structure
- **Verification**: Login from browser works, JWT stored, protected routes accessible only when authenticated

### v0.4 - Device Management & WoL Backend
- Device model (name, MAC address, IP, status metadata)
- CRUD API endpoints: `/api/devices/` (list, create, retrieve, update, delete)
- Wake-on-LAN Python logic implementation (wakeonlan library or socket-based)
- WoL endpoint: `POST /api/devices/{id}/wake`
- Permissions: only authenticated users can manage devices
- Network discovery helper (optional: scan local network for devices)
- **Verification**: Devices can be created via API, WoL packet sent successfully to test device

### v0.5 - Device Management & WoL Frontend
- Dashboard component displaying device list
- Device card component with status indicators
- Wake button with loading states and feedback
- Device registration form (add new device)
- Device edit/delete functionality
- Real-time feedback for WoL actions (success/error messages)
- Responsive design for tablets/mobile
- **Verification**: Full CRUD operations work from UI, clicking wake button turns on physical device

### v0.6 - Testing & Quality Assurance
- Backend unit tests (Django TestCase): models, serializers, views
- Backend integration tests: authentication flow, device CRUD, WoL execution
- Frontend unit tests (Jest/React Testing Library): components, forms
- Frontend integration tests (Cypress or Playwright): login flow, device management
- Test documentation in documentation/testing.md
- CI/CD pipeline setup (GitHub Actions) - run tests on commit
- **Verification**: All tests pass, coverage report generated, CI pipeline green

### v0.7 - Admin Interface & User Management
- Django admin customization for User and Device models
- User creation workflow documentation for admins
- Superuser can access frontend as regular user
- User list view in admin with filtering/search
- Bulk operations for device management
- Audit logging for critical actions
- **Verification**: Admin can create users via Django admin, new user logs in successfully

### v0.8 - Security Hardening & Documentation
- HTTPS setup (self-signed cert for local, preparation for production)
- CORS configuration for network access
- Rate limiting on authentication endpoints
- Input validation hardening
- Environment variable security audit (.env.example template)
- documentation/deployment.md: local network setup guide
- documentation/user-guide.md: end-user documentation
- documentation/admin-guide.md: admin tasks and troubleshooting
- **Verification**: Security scan passes, documentation complete and accurate

### v0.9 - Cloudflare Tunnel Setup
- Cloudflare Tunnel configuration in docker-compose
- External access documentation in documentation/cloudflare-setup.md
- Domain configuration and DNS setup
- Authentication flow testing from external network
- Network security considerations documented
- **Verification**: Application accessible via Cloudflare URL, login works externally

### v1.0 - Production Release
- Monitoring setup (Prometheus + Grafana or similar)
- Container health checks in docker-compose
- Automated backup strategy for PostgreSQL (daily backups)
- Backup restoration documentation
- Log aggregation and rotation
- Performance optimization (database indexes, query optimization)
- Final security review
- documentation/changelog.md with release notes
- documentation/maintenance.md for ongoing operations
- **Verification**: All features working, backups tested, monitoring alerts configured, full documentation audit passed

**Key Decisions**
- **Semantic versioning**: v0.x for pre-production, v1.0 for production-ready
- **Combined device management + WoL**: Reduces version fragmentation, delivers value faster
- **Testing integrated early**: v0.6 ensures quality before production features
- **Documentation as a deliverable**: Each version updates relevant docs, consolidated in /documentation
- **Auto-installation philosophy**: Everything runs via `docker-compose up`, no manual exec commands needed

**Potential Adjustments**
- If v0.4-v0.5 becomes too large, split into v0.4 (backend), v0.5 (frontend), v0.6 (WoL integration)
- v0.6 testing could be distributed across earlier versions if preferred (TDD approach)
- v0.9 could be moved after v1.0 if you want to release local-network-only first
