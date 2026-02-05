# User Management Guide

## Security Overview

**Important:** Wollee does NOT allow self-registration. All users must be created by administrators through Django admin interface or command line.

## Creating the First Superuser

After deploying the application for the first time:

```bash
# Create superuser interactively
docker-compose exec backend python manage.py createsuperuser
```

You will be prompted for:
- **Username**: Choose a secure username (avoid 'admin', 'root', etc.)
- **Email**: Your admin email address
- **Password**: Strong password (min 8 characters, mix of letters/numbers/symbols)

### Example Session

```
Username: myusername
Email address: admin@dockforge.xyz
Password: **********
Password (again): **********
Superuser created successfully.
```

## Managing Users via Django Admin

### Access Django Admin

1. **Local LAN Access:**
   ```
   http://192.168.1.106:8888/admin/
   ```

2. **Cloudflare Tunnel Access:**
   ```
   https://wollee-api.dockforge.xyz/admin/
   ```

### Adding New Users

1. Login to Django admin with superuser credentials
2. Navigate to **Authentication and Authorization** → **Users**
3. Click **Add User** button
4. Enter username and password
5. Click **Save and continue editing**
6. Fill in additional details:
   - Email address
   - First name / Last name (optional)
   - **Staff status**: Check if user should access admin panel
   - **Superuser status**: Check for full admin privileges
   - **Active**: Must be checked for user to login
7. Click **Save**

### User Permissions

- **Active**: User can login to frontend
- **Staff status**: User can access Django admin interface
- **Superuser status**: User has all permissions (create users, devices, etc.)

## Deleting Unsafe Default Users

If you have an unsafe default admin user (like `admin/admin123`), delete it immediately:

```bash
# Delete specific user via Django shell
docker-compose exec backend python manage.py shell << 'EOF'
from django.contrib.auth import get_user_model
User = get_user_model()
User.objects.get(username='admin').delete()
print("Admin user deleted successfully")
EOF
```

Or via Django admin:
1. Go to Users list
2. Select the user
3. Click "Delete selected users"
4. Confirm deletion

## Password Management

### Reset User Password via Command Line

```bash
# Change password for specific user
docker-compose exec backend python manage.py changepassword <username>
```

### Reset Password via Django Admin

1. Go to Django admin → Users
2. Click on the user
3. Click **"this form"** link in the password field
4. Enter new password twice
5. Click **Save**

## Listing All Users

```bash
# List all users with their details
docker-compose exec backend python manage.py shell << 'EOF'
from django.contrib.auth import get_user_model
User = get_user_model()
for user in User.objects.all():
    print(f"Username: {user.username}, Email: {user.email}, Superuser: {user.is_superuser}, Active: {user.is_active}")
EOF
```

## Security Best Practices

### ✅ DO:
- Use strong, unique passwords (12+ characters)
- Use unique usernames (not 'admin', 'root', 'user')
- Enable 2FA if implementing it later
- Regularly audit user list
- Disable/delete unused accounts
- Set proper email addresses for password recovery

### ❌ DON'T:
- Use default credentials (admin/admin, admin/admin123, etc.)
- Share user accounts between people
- Use simple/common passwords
- Leave inactive accounts enabled
- Give superuser privileges unnecessarily

## Troubleshooting

### "CSRF verification failed" in Django Admin

**Solution:** Already configured in settings.py with `CSRF_TRUSTED_ORIGINS`

If still having issues, verify:
1. `.env` has correct `DJANGO_ALLOWED_HOSTS`
2. Settings include your Cloudflare domains
3. You're accessing via HTTPS for Cloudflare (not HTTP)

### User Can't Login to Frontend

Check:
1. User exists: `docker-compose exec backend python manage.py shell -c "from django.contrib.auth import get_user_model; print(get_user_model().objects.filter(username='USERNAME').exists())"`
2. User is active: Check in Django admin
3. Password is correct: Reset if needed
4. Backend is running: `docker-compose ps`
5. Check browser console for errors

### Forgot Superuser Password

Reset it via command line:

```bash
docker-compose exec backend python manage.py changepassword <superuser_username>
```

### Need to Create Superuser Non-Interactively

For automation/scripts:

```bash
docker-compose exec -T backend python manage.py shell << 'EOF'
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='mysuperuser').exists():
    User.objects.create_superuser(
        username='mysuperuser',
        email='admin@example.com',
        password='MySecurePassword123!'
    )
    print("Superuser created")
else:
    print("Superuser already exists")
EOF
```

**Warning:** Only use this for initial setup scripts. Never commit passwords to code!

## Frontend Access

Once a user is created:
1. Go to frontend: `https://wollee.dockforge.xyz` or `http://192.168.1.106:3333`
2. Login with username and password
3. User will see device dashboard
4. User can manage devices and send Wake-on-LAN packets

## Admin Dashboard Access

Only users with **Staff status** can access Django admin:
1. Go to: `https://wollee-api.dockforge.xyz/admin/`
2. Login with staff/superuser credentials
3. Manage users and devices

---

## Quick Reference Commands

```bash
# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Change password
docker-compose exec backend python manage.py changepassword <username>

# List users
docker-compose exec backend python manage.py shell -c "from django.contrib.auth import get_user_model; [print(u.username) for u in get_user_model().objects.all()]"

# Delete user
docker-compose exec backend python manage.py shell -c "from django.contrib.auth import get_user_model; get_user_model().objects.get(username='USERNAME').delete()"

# Check if user exists
docker-compose exec backend python manage.py shell -c "from django.contrib.auth import get_user_model; print(get_user_model().objects.filter(username='USERNAME').exists())"
```
