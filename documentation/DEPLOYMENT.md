# Production Deployment Guide

This guide covers deploying Wollee to a production environment with security hardening and optional external access configuration.

## Pre-Deployment Security

### 1. Generate Strong Django Secret Key

```bash
python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Update `.env`:
```bash
DJANGO_SECRET_KEY=<generated-key-here>
```

### 2. Update Database Password

Choose a strong, random password and update `.env`:
```bash
POSTGRES_PASSWORD=<strong-random-password>
```

### 3. Configure Production Settings

Edit `.env` file:
```bash
# Disable debug mode
DJANGO_DEBUG=False

# Set allowed hosts (add your domain if using external access)
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,backend,YOUR_SERVER_IP

# Configure CORS (add your frontend URL)
CORS_ALLOWED_ORIGINS=http://YOUR_SERVER_IP:3000

# Set your server's LAN IP
HOST_IP=YOUR_SERVER_IP
```

### 4. Copy and Configure Django Settings

```bash
cd backend/wollee_project
cp settings_example.py settings.py
```

Edit `settings.py` and add any custom domains to `CSRF_TRUSTED_ORIGINS` if using external access.

### 5. Configuration Checklist

Verify `.env` file has:
- [ ] `DJANGO_DEBUG=False`
- [ ] Strong `DJANGO_SECRET_KEY` (generated, not default)
- [ ] Strong `POSTGRES_PASSWORD` (not default)
- [ ] Correct `HOST_IP` for your network
- [ ] All domains in `DJANGO_ALLOWED_HOSTS`
- [ ] Frontend URLs in `CORS_ALLOWED_ORIGINS`

## Application Deployment

### 1. Clone or Update Repository

```bash
# Clone (first time)
git clone <repository-url>
cd wollee

# Or pull updates (existing installation)
git pull
```

### 2. Build and Start Containers

```bash
# Build containers
docker-compose build

# Start in detached mode
docker-compose up -d
```

### 3. Create Admin User

This must be done after first deployment:

```bash
docker-compose exec backend python manage.py createsuperuser
```

Follow the prompts:
- Username: Choose a secure username (NOT 'admin')
- Email: Your email address
- Password: Choose a strong password

**Security Note:** Never use obvious usernames like 'admin' or weak passwords.

### 4. Verify Services

```bash
# Check all containers are running
docker-compose ps

# Check logs for errors
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f db
```

### 5. Test Database Connection

```bash
docker-compose exec backend python manage.py showmigrations
```

Should show all migrations applied with [X].

## Post-Deployment Testing

### Local Access Test

```bash
# Frontend (should return 200)
curl -I http://YOUR_SERVER_IP:3000

# Backend API (should return 401 Unauthorized - correct, needs auth)
curl http://YOUR_SERVER_IP:8000/api/auth/verify/
```

### Browser Testing

1. Open `http://YOUR_SERVER_IP:3000` in browser
2. Login with admin credentials
3. Verify device list loads
4. Add a test device
5. Test Wake-on-LAN functionality
6. Check browser console for errors

## Optional: External Access Setup

This section is optional and only needed if you want to access Wollee from outside your local network.

### Option 1: Cloudflare Tunnel

Cloudflare Tunnel provides secure external access without opening firewall ports.

1. **Install Cloudflare Tunnel:**
   Follow [Cloudflare's tunnel documentation](https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/tunnel-guide/)

2. **Configure Tunnel:**
   Add to your Cloudflare config file (typically `~/.cloudflared/config.yml`):

   ```yaml
   ingress:
     # Wollee Frontend
     - hostname: wollee.your-domain.com
       service: http://127.0.0.1:3000
     
     # Wollee Backend API
     - hostname: wollee-api.your-domain.com
       service: http://127.0.0.1:8000
     
     # Catch-all rule (required)
     - service: http_status:404
   ```

3. **Update Wollee Configuration:**
   Edit `.env`:
   ```bash
   DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,backend,YOUR_SERVER_IP,wollee.your-domain.com,wollee-api.your-domain.com
   CORS_ALLOWED_ORIGINS=http://YOUR_SERVER_IP:3000,https://wollee.your-domain.com
   REACT_APP_API_URL=https://wollee-api.your-domain.com
   ```

   Edit `backend/wollee_project/settings.py` and add your domains to `CSRF_TRUSTED_ORIGINS`:
   ```python
   CSRF_TRUSTED_ORIGINS = [
       'http://localhost:3000',
       'http://127.0.0.1:3000',
       f"http://localhost:{os.getenv('FRONTEND_PORT', '3000')}",
       f"http://127.0.0.1:{os.getenv('FRONTEND_PORT', '3000')}",
       'https://wollee.your-domain.com',
       'https://wollee-api.your-domain.com',
   ]
   ```

4. **Restart Services:**
   ```bash
   docker-compose down
   docker-compose up -d
   
   # Restart Cloudflare tunnel
   sudo systemctl restart cloudflared  # if using systemd
   # or
   docker restart cloudflared  # if running in Docker
   ```

### Option 2: VPN Access

A secure alternative that doesn't require exposing services to the internet:

1. **Setup a VPN server** on your network:
   - WireGuard (recommended for simplicity)
   - Tailscale (easiest, zero-config)
   - OpenVPN (traditional option)

2. **Connect via VPN** to access Wollee as if on local network

3. **No configuration changes needed** - Wollee works as local network access

### Option 3: Direct Port Forwarding

**WARNING: Not recommended unless you are experienced with network security.**

Exposing services directly to the internet without proper security measures can lead to:
- Unauthorized access attempts
- DDoS attacks
- Security vulnerabilities

If you must use port forwarding:

1. **Use HTTPS only** - Setup SSL certificates (Let's Encrypt recommended)
2. **Configure firewall rules** - Restrict access to specific IPs if possible
3. **Use strong passwords** - Enable fail2ban or similar
4. **Setup reverse proxy** - nginx or Caddy with security headers
5. **Regular updates** - Keep all components updated
6. **Monitor logs** - Watch for suspicious activity

Configuration steps:
1. Configure your router to forward ports 80 and 443 to your server
2. Setup SSL certificates
3. Configure reverse proxy (nginx or Caddy)
4. Update `DJANGO_ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS` with your domain
5. Set up rate limiting and security middleware

**Recommended: Use Cloudflare Tunnel or VPN instead** - They provide better security without opening ports.

## Monitoring and Maintenance

### Check Application Logs

```bash
# Real-time logs (all services)
docker-compose logs -f

# Last 100 lines
docker-compose logs --tail=100

# Specific service
docker-compose logs -f backend
```

### Monitor Container Health

```bash
# Resource usage
docker stats

# Container status
docker-compose ps
```

### Database Backups

Create regular backups of your database:

```bash
# Create backup
docker-compose exec db pg_dump -U wollee_user wollee_db > backup_$(date +%Y%m%d).sql

# Restore from backup
cat backup_YYYYMMDD.sql | docker-compose exec -T db psql -U wollee_user wollee_db
```

### Update Application

```bash
# Pull latest changes
git pull

# Rebuild and restart
docker-compose down
docker-compose build
docker-compose up -d

# Run any new migrations
docker-compose exec backend python manage.py migrate
```

## Troubleshooting

### CORS Errors in Browser

- Verify `CORS_ALLOWED_ORIGINS` in `.env` includes your frontend URL
- Check frontend is using correct API URL (`REACT_APP_API_URL`)
- View backend logs: `docker-compose logs backend | grep CORS`
- Restart containers after changes: `docker-compose restart`

### Cannot Login or 401 Errors

- Verify superuser was created: `docker-compose exec backend python manage.py shell -c "from django.contrib.auth.models import User; print(User.objects.filter(is_superuser=True))"`
- Check `DJANGO_ALLOWED_HOSTS` includes the domain you're accessing from
- Verify `DJANGO_SECRET_KEY` hasn't changed (invalidates all tokens)
- Clear browser cache and try again

### Wake-on-LAN Not Working

- Backend MUST use `network_mode: host` in docker-compose.yml (already configured)
- Verify target device has WoL enabled in BIOS
- Check broadcast address matches your network
- Ensure device is connected via Ethernet (not WiFi)
- See USER_GUIDE.md troubleshooting section

### Database Connection Errors

```bash
# Check database is running
docker-compose ps db

# Check database logs
docker-compose logs db

# Restart database
docker-compose restart db
```

### Port Already in Use

Edit `.env` and change conflicting ports:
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

## Security Best Practices

### Regular Maintenance

1. **Update containers monthly:**
   ```bash
   docker-compose pull
   docker-compose down
   docker-compose up -d
   ```

2. **Monitor logs for suspicious activity:**
   ```bash
   docker-compose logs backend | grep -i "error\|fail\|403\|401"
   ```

3. **Backup database weekly:**
   ```bash
   docker-compose exec db pg_dump -U wollee_user wollee_db > backup_$(date +%Y%m%d).sql
   ```

### Additional Security

- Enable HTTPS/SSL for production (required for external access)
- Use strong, unique passwords for all accounts
- Limit user access - only create accounts for users who need them
- Consider adding Cloudflare Access policies if using Cloudflare Tunnel
- Keep Docker and system packages updated
- Monitor failed login attempts

## Rollback Procedure

If deployment fails or issues occur:

```bash
# Stop containers
docker-compose down

# Restore previous .env if you made backup
cp .env.backup .env

# Restore previous code version (if using git)
git checkout <previous-commit>

# Restore database backup if needed
cat backup_YYYYMMDD.sql | docker-compose exec -T db psql -U wollee_user wollee_db

# Start with previous configuration
docker-compose up -d
```

## Deployment Success Checklist

Production deployment is successful when:

- [ ] Application accessible at configured URL
- [ ] Login works with admin credentials
- [ ] Device list displays correctly
- [ ] Wake-on-LAN successfully wakes devices
- [ ] No errors in browser console
- [ ] No errors in docker-compose logs
- [ ] All containers running and healthy
- [ ] DEBUG=False confirmed (no Django debug pages on errors)
- [ ] Database backups configured
- [ ] External access working (if configured)
