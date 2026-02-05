# Production Deployment Checklist

## Pre-Deployment Security

### 1. Generate Strong Django Secret Key
```bash
python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```
Update `.env`:
```
DJANGO_SECRET_KEY=<generated-key-here>
```

### 2. Update Database Password
Update `.env`:
```
POSTGRES_PASSWORD=<strong-random-password>
```

### 3. Verify Configuration
Check `.env` file has:
- [x] `DJANGO_DEBUG=False`
- [x] Cloudflare domains in `DJANGO_ALLOWED_HOSTS`
- [x] Cloudflare URLs in `CORS_ALLOWED_ORIGINS`
- [x] Strong `DJANGO_SECRET_KEY`
- [x] Strong `POSTGRES_PASSWORD`

## Cloudflare Tunnel Configuration

### Update Your config.yml

Add these entries to `/home/ububelo1/.cloudflared/config.yml`:

```yaml
ingress:
  # ... your existing entries ...
  
  # wollee Frontend
  - hostname: wollee.dockforge.xyz
    service: http://127.0.0.1:3333
  
  # wollee Backend API
  - hostname: wollee-api.dockforge.xyz
    service: http://127.0.0.1:8888
  
  - service: http_status:404
```

### Restart Cloudflare Tunnel
```bash
# If running as systemd service:
sudo systemctl restart cloudflared

# If running in Docker:
docker restart cloudflared

# Verify tunnel status:
cloudflared tunnel info my-home-server
```

## Application Deployment

### 1. Stop Running Containers
```bash
cd /home/ububelo1/wollee
docker-compose down
```

### 2. Rebuild and Start
```bash
# Pull latest changes (if from git)
git pull

# Rebuild containers
docker-compose build

# Start in detached mode
docker-compose up -d
```

### 3. Create Superuser (IMPORTANT - First Time Setup)
```bash
# Create a secure superuser account
docker-compose exec backend python manage.py createsuperuser

# Follow the prompts to set:
# - Username: (choose a secure username, NOT 'admin')
# - Email: your-email@example.com
# - Password: (choose a strong password)
```

**Security Note:** Never use default credentials like `admin/admin123`. Choose a unique username and strong password.

### 4. Verify Services
```bash
# Check all containers are running
docker-compose ps

# Check logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

### 5. Test Database Connection
```bash
docker-compose exec backend python manage.py showmigrations
```

## Post-Deployment Testing

### 1. Local Access Test
```bash
# Frontend
curl -I http://192.168.1.106:3333

# Backend API
curl http://192.168.1.106:8888/api/auth/verify
```

### 2. Cloudflare Access Test
```bash
# Frontend
curl -I https://wollee.dockforge.xyz

# Backend API
curl https://wollee-api.dockforge.xyz/api/auth/verify
```

### 3. Browser Testing
1. Open https://wollee.dockforge.xyz
2. Login with admin credentials
3. Test device list loads
4. Test Wake-on-LAN button
5. Check browser console for errors
6. Verify CORS is working (no CORS errors)

### 4. Network Testing
From external network (mobile data):
1. Access https://wollee.dockforge.xyz
2. Login successfully
3. Verify all features work

## Monitoring

### Check Logs
```bash
# Real-time logs
docker-compose logs -f

# Last 100 lines
docker-compose logs --tail=100

# Specific service
docker-compose logs -f backend
```

### Container Health
```bash
# Check resource usage
docker stats

# Check restart count
docker-compose ps
```

## Rollback Plan

If something goes wrong:

```bash
# Stop containers
docker-compose down

# Restore .env backup
cp .env.backup .env

# Restart with previous configuration
docker-compose up -d
```

## Troubleshooting

### CORS Errors
- Verify `CORS_ALLOWED_ORIGINS` in `.env` includes `https://wollee.dockforge.xyz`
- Check backend logs: `docker-compose logs backend | grep CORS`
- Verify Cloudflare tunnel is routing correctly

### 502 Bad Gateway
- Check backend is running: `docker-compose ps backend`
- Check backend logs: `docker-compose logs backend`
- Verify port 8888 is accessible: `curl http://127.0.0.1:8888`

### Authentication Errors
- Verify `DJANGO_ALLOWED_HOSTS` includes Cloudflare domains
- Check JWT tokens are being sent in requests (browser dev tools)
- Verify SECRET_KEY hasn't changed (would invalidate all tokens)

### Wake-on-LAN Not Working
- Backend MUST use `network_mode: host` (already configured)
- Verify device is on same LAN as server
- Check device has Wake-on-LAN enabled in BIOS
- Test broadcast address is correct for your network

## Security Recommendations

1. **Cloudflare Access Policies** (Optional)
   - Add Cloudflare Access to require authentication
   - Limit access by country/IP
   - Enable bot protection

2. **Rate Limiting**
   - Consider adding Cloudflare rate limiting rules
   - Protect authentication endpoints

3. **Regular Updates**
   ```bash
   # Update containers monthly
   docker-compose pull
   docker-compose down
   docker-compose up -d
   ```

4. **Database Backups**
   ```bash
   # Backup database
   docker-compose exec db pg_dump -U wollee_user wollee_db > backup_$(date +%Y%m%d).sql
   
   # Restore database
   cat backup_YYYYMMDD.sql | docker-compose exec -T db psql -U wollee_user wollee_db
   ```

## Success Criteria

- [ ] Application accessible via https://wollee.dockforge.xyz
- [ ] Login works from external network
- [ ] Device list displays correctly
- [ ] Wake-on-LAN successfully wakes devices
- [ ] No CORS errors in browser console
- [ ] No errors in docker-compose logs
- [ ] All containers running healthy
- [ ] DEBUG=False confirmed (no Django error pages with stack traces)
