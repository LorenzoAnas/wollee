# Wollee Documentation

## Overview

Wollee is a self-hosted Wake-on-LAN web application built with Django and React. It allows you to remotely power on devices on your local network through a web interface.

## Documentation Structure

- **[USER_GUIDE.md](USER_GUIDE.md)** - Complete installation and usage guide
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Production deployment instructions
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Technical architecture details
- **[CHANGELOG.md](CHANGELOG.md)** - Version history and changes

## Quick Links

**Getting Started:**
1. See [USER_GUIDE.md](USER_GUIDE.md) for installation instructions
2. Follow the Quick Setup section
3. Configure Wake-on-LAN on your target devices

**Deploying to Production:**
1. See [DEPLOYMENT.md](DEPLOYMENT.md) for security hardening
2. Generate secure credentials
3. Configure external access if needed

**Technical Details:**
- Architecture overview: [ARCHITECTURE.md](ARCHITECTURE.md)
- API documentation: [USER_GUIDE.md - API Reference](USER_GUIDE.md#api-reference)
- Troubleshooting: [USER_GUIDE.md - Troubleshooting](USER_GUIDE.md#troubleshooting)

## Features

- Web-based device management
- Send Wake-on-LAN magic packets
- JWT authentication
- User management via Django admin
- REST API for automation
- Responsive web interface
- Docker-based deployment

## System Requirements

- Docker 20.10+
- Docker Compose 2.0+
- Always-on server (Raspberry Pi, NUC, or any Docker-capable machine)
- Devices must support Wake-on-LAN and use wired Ethernet

## Known Issues

- Live device status checking is being implemented
- Minor UI glitches in frontend input fields (data saves correctly)

See [USER_GUIDE.md - Known Issues](USER_GUIDE.md#known-issues) for details.

## Support
