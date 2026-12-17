# Wollee - Wake on LAN Web Application

A self-hosted web application that allows you to remotely power on computers and devices on your local network using Wake-on-LAN technology.

<img width="445" height="691" alt="image" src="https://github.com/user-attachments/assets/52aa7045-2f67-4dc6-a996-02742a71fcb3" />


## What is Wollee?

Wollee provides a simple web interface to manage and remotely wake up devices on your network. Instead of physically pressing the power button or using command-line tools, you can wake your computers from any web browser.

**In simple terms**: This is like a remote power button for your computers. Most modern computers support this feature (called Wake-on-LAN), and you'll need a small always-on device like a Raspberry Pi to run the application.

**External Access**: While designed for local network use, you can access Wollee from outside your home using:
- **Cloudflare Tunnel** (recommended) - Secure, no port forwarding needed
- **VPN** (e.g., WireGuard, Tailscale) - Connect to your home network remotely
- **Avoid directly opening router ports** unless you are experienced with network security and understand the risks

## Why is this useful?

- **Energy Savings**: Keep computers powered off when not in use, wake them only when needed
- **Convenience**: Power on your desktop from your phone or laptop without walking to it
- **Remote Access**: Wake up your home computer before connecting via remote desktop
- **Home Lab Management**: Easily manage multiple servers or computers from one interface
- **Automation Ready**: API-based design allows integration with other tools and scripts

## Requirements

### Hardware
- **Always-on server**: A device that runs 24/7 to host the application, such as:
  - Raspberry Pi (3B+ or newer recommended)
  - Intel NUC or similar mini PC
  - Any Linux/Windows/Mac machine that can run Docker
  - Existing home server or NAS with Docker support
  - **Minimum**: 512MB RAM, 1GB storage, wired network connection

- **Target devices**: Computers you want to wake must:
  - Have Wake-on-LAN enabled in BIOS/UEFI
  - Be connected via Ethernet (wireless Wake-on-LAN is unreliable)
  - Be on the same local network as the server

### Software
- Docker 20.10 or newer
- Docker Compose 2.0 or newer

## Quick Start

1. **Configure Django settings**
   ```bash
   cd backend/wollee_project
   cp settings_example.py settings.py
   cd ../..
   ```

2. **Configure environment**
   ```bash
   cp .env.example .env
   nano .env  # Edit and set your HOST_IP to your server's LAN IP address
   ```

3. **Start the application**
   ```bash
   docker-compose up -d
   ```

4. **Create admin user**
   ```bash
   docker-compose exec backend python manage.py createsuperuser
   ```

5. **Access the application**
   - Web Interface: `http://YOUR_SERVER_IP:3000`
   - Admin Panel: `http://YOUR_SERVER_IP:8000/admin`

## Known Issues

- **Frontend input fields**: Minor UI glitches may occur when entering data for new devices (data saves correctly despite visual issues)

## Documentation

Complete documentation available in the [documentation](documentation/) folder:

- **[USER_GUIDE.md](documentation/USER_GUIDE.md)** - Installation, configuration, and usage guide
- **[DEPLOYMENT.md](documentation/DEPLOYMENT.md)** - Production deployment and external access setup
- **[ARCHITECTURE.md](documentation/ARCHITECTURE.md)** - Technical architecture details
- **[CHANGELOG.md](documentation/CHANGELOG.md)** - Version history

## Features

- **Device Management**: Add, edit, and organize network devices
- **Wake-on-LAN**: Send magic packets to power on devices
- **Live Status**: See which devices are online; after a wake, Wollee waits and tells you when the machine is actually up
- **IP Change Detection**: Finds a device by its MAC address if DHCP gave it a new IP, and offers a one-click fix
- **User Authentication**: Secure JWT-based login system
- **Responsive Design**: Works on desktop, tablet, and mobile browsers
- **REST API**: Programmatic access for automation
- **Docker-based**: Easy deployment and updates

## Security Note

After first setup, immediately create a secure admin account using the `createsuperuser` command shown above. Choose a strong password and keep your installation updated.

## License

This project is open source. See LICENSE file for details.

## Important Technical Note

This application requires `network_mode: host` for the backend container (already configured in docker-compose.yml). This is essential for Wake-on-LAN broadcast packets to reach devices on your network. Standard Docker networking would block these packets.
