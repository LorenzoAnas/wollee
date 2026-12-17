from django.db import models
from django.core.validators import RegexValidator


class Device(models.Model):
    """
    Device model for Wake-on-LAN functionality.
    Stores device information including name, MAC address, IP, and metadata.
    """
    # MAC address validator
    mac_validator = RegexValidator(
        regex=r'^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$',
        message='Enter a valid MAC address (e.g., AA:BB:CC:DD:EE:FF or AA-BB-CC-DD-EE-FF)'
    )
    
    # IP address validator (simple pattern)
    ip_validator = RegexValidator(
        regex=r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$',
        message='Enter a valid IP address (e.g., 192.168.1.100)'
    )
    
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text='Friendly name for the device'
    )
    
    mac_address = models.CharField(
        max_length=17,
        unique=True,
        validators=[mac_validator],
        help_text='MAC address of the device (e.g., AA:BB:CC:DD:EE:FF)'
    )
    
    ip_address = models.CharField(
        max_length=15,
        validators=[ip_validator],
        help_text='IP address of the device (e.g., 192.168.1.100)'
    )
    
    broadcast_address = models.CharField(
        max_length=15,
        default='255.255.255.255',
        validators=[ip_validator],
        help_text='Broadcast address for WoL packet (e.g., 192.168.1.255 or 255.255.255.255)'
    )
    
    port = models.IntegerField(
        default=9,
        help_text='UDP port for WoL magic packet (typically 7 or 9)'
    )
    
    tcp_check_port = models.IntegerField(
        null=True,
        blank=True,
        help_text='TCP port to check if device came online (e.g., 22 for SSH, 3389 for RDP, 445 for SMB)'
    )
    
    description = models.TextField(
        blank=True,
        null=True,
        help_text='Optional description of the device'
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text='Whether the device is active and should be displayed'
    )
    
    last_wol_sent = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Timestamp of the last Wake-on-LAN packet sent'
    )
    
    last_seen_online = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Last time a status check found the device online'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = 'Device'
        verbose_name_plural = 'Devices'
    
    def __str__(self):
        return f"{self.name} ({self.mac_address})"
    
    def normalize_mac_address(self):
        """
        Normalize MAC address to colon-separated format.
        Converts AA-BB-CC-DD-EE-FF to AA:BB:CC:DD:EE:FF
        """
        return self.mac_address.replace('-', ':').upper()
