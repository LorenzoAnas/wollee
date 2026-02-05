from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from .models import Device


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    """
    Admin interface for Device model.
    """
    list_display = [
        'name',
        'mac_address',
        'ip_address',
        'broadcast_address',
        'port',
        'is_active_badge',
        'last_wol_sent',
        'created_at'
    ]
    
    list_filter = ['is_active', 'created_at', 'last_wol_sent']
    
    search_fields = ['name', 'mac_address', 'ip_address', 'description']
    
    readonly_fields = ['created_at', 'updated_at', 'last_wol_sent']
    
    fieldsets = (
        ('Device Information', {
            'fields': ('name', 'mac_address', 'ip_address', 'description')
        }),
        ('Wake-on-LAN Configuration', {
            'fields': ('broadcast_address', 'port', 'tcp_check_port'),
            'description': 'Configure WoL broadcast address, UDP port, and TCP port for online checking'
        }),
        ('Status', {
            'fields': ('is_active', 'last_wol_sent')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def is_active_badge(self, obj):
        """
        Display a colored badge for active status.
        """
        if obj.is_active:
            return format_html(
                '<span style="background-color: #28a745; color: white; '
                'padding: 3px 10px; border-radius: 3px;">Active</span>'
            )
        return format_html(
            '<span style="background-color: #dc3545; color: white; '
            'padding: 3px 10px; border-radius: 3px;">Inactive</span>'
        )
    
    is_active_badge.short_description = 'Status'
    
    def save_model(self, request, obj, form, change):
        """
        Custom save to normalize MAC address.
        """
        # Normalize MAC address before saving
        obj.mac_address = obj.mac_address.replace('-', ':').upper()
        super().save_model(request, obj, form, change)
