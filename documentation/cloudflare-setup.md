# wollee - Wake-on-LAN Application  
# Add these entries to your Cloudflare tunnel config.yml

# Your existing config.yml should be updated with these entries:
# 
# tunnel: my-home-server
# credentials-file: /home/ububelo1/.cloudflared/8619c564-3f53-4f72-ae35-70339b0b2bf5.json
# 
# ingress:
#   - hostname: portainer.dockforge.xyz
#     service: http://127.0.0.1:9000
#   - hostname: funnel.dockforge.xyz
#     service: http://127.0.0.1:8000
#   - hostname: curriculum.dockforge.xyz
#     service: http://127.0.0.1:3001
#   
#   # wollee Frontend (React)
#   - hostname: wollee.dockforge.xyz
#     service: http://127.0.0.1:3333
#   
#   # wollee Backend API (Django)
#   - hostname: wollee-api.dockforge.xyz
#     service: http://127.0.0.1:8888
#   
#   - service: http_status:404


# STEPS TO DEPLOY:
# ================

# 1. Update your config.yml file (usually located at ~/.cloudflared/config.yml) with the entries above

# 2. Configure .env file in project root:
#    - Set REACT_APP_API_URL=https://wollee-api.dockforge.xyz
#    - Set CORS_ALLOWED_ORIGINS to include https://wollee.dockforge.xyz
#    - Add Cloudflare domains to DJANGO_ALLOWED_HOSTS
#    
#    All configuration is centralized in /home/ububelo1/wollee/.env
#    Frontend configuration is passed via docker-compose environment variables

# 3. Generate a strong Django secret key:
#    python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
#    
#    Then update DJANGO_SECRET_KEY in /home/ububelo1/wollee/.env

# 4. Update PostgreSQL password in /home/ububelo1/wollee/.env:
#    POSTGRES_PASSWORD=<strong_random_password>

# 4. Restart Cloudflare tunnel:
#    sudo systemctl restart cloudflared
#    # OR if running in docker:
#    # docker restart cloudflared

# 5. Launch the application:
#    cd /home/ububelo1/wollee
#    docker-compose down
#    docker-compose up -d

# 6. Check logs:
#    docker-compose logs -f

# 7. Test access:
#    Frontend: https://wollee.dockforge.xyz
#    Backend API: https://wollee-api.dockforge.xyz/api/auth/verify

# IMPORTANT NOTES:
# ================
# - Backend uses host networking (network_mode: host) which is REQUIRED for Wake-on-LAN
# - Frontend communicates with backend via Cloudflare tunnel
# - CORS is configured to allow https://wollee.dockforge.xyz
# - JWT tokens work across Cloudflare domains
# - Local LAN access still works via http://192.168.1.106:3333

# DNS CONFIGURATION:
# ==================
# Cloudflare should automatically handle DNS for:
# - wollee.dockforge.xyz → CNAME to your tunnel
# - wollee-api.dockforge.xyz → CNAME to your tunnel
#
# Verify with: dig wollee.dockforge.xyz
