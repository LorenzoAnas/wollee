# Django Settings Configuration

## Setup Instructions

The `settings.py` file is not included in the repository for security reasons. You need to create it from the template:

```bash
cd backend/wollee_project
cp settings_example.py settings.py
```

Then edit `settings.py` to customize for your environment.

## What to Configure

1. **Custom Domains** (if using external access):
   - Add your domains to `CSRF_TRUSTED_ORIGINS` list
   - Example: `'https://wollee.yourdomain.com'`

2. **Environment Variables**:
   Most configuration is handled via the `.env` file in the project root, so you typically don't need to modify settings.py unless you have advanced requirements.

## Important Notes

- **Never commit settings.py** - It's in .gitignore for security
- Use `settings_example.py` as reference for updates
- All sensitive values should be in `.env` file, not settings.py
- The application will use environment variables from `.env` automatically

## For Docker Deployment

The Docker container will automatically use the settings.py file when building. Make sure to create it before running `docker-compose up --build`.
