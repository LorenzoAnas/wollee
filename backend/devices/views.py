from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
import socket
import logging

from .models import Device
from .serializers import DeviceSerializer, DeviceStatusSerializer, DeviceWakeSerializer
from .status import check_device, check_devices

logger = logging.getLogger(__name__)


def send_magic_packet(mac_address, broadcast_address='255.255.255.255', port=9):
    """
    Send Wake-on-LAN magic packet to a device.
    
    Args:
        mac_address: Target MAC address (e.g., 'AA:BB:CC:DD:EE:FF')
        broadcast_address: Broadcast IP address (e.g., '192.168.1.255' or '255.255.255.255')
        port: UDP port (typically 7 or 9)
    
    Returns:
        True if packet sent successfully
        
    Raises:
        Exception if sending fails
    """
    # Normalize MAC address - remove separators
    mac_clean = mac_address.replace(':', '').replace('-', '').upper()
    
    # Validate MAC address
    if len(mac_clean) != 12:
        raise ValueError(f"Invalid MAC address length: {mac_address}")
    
    # Convert MAC address to bytes
    try:
        mac_bytes = bytes.fromhex(mac_clean)
    except ValueError as e:
        raise ValueError(f"Invalid MAC address format: {mac_address}")
    
    # Create magic packet: 6 bytes of 0xFF + 16 repetitions of MAC address
    magic_packet = b'\xFF' * 6 + mac_bytes * 16
    
    # Create UDP socket and send packet
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    
    try:
        sock.sendto(magic_packet, (broadcast_address, port))
        logger.info(f"Magic packet sent to {mac_address} via {broadcast_address}:{port}")
        return True
    finally:
        sock.close()


def record_status(device, status_info, checked_at):
    """Persist last_seen_online and build the API payload for a status check."""
    if status_info['online']:
        device.last_seen_online = checked_at
        device.save(update_fields=['last_seen_online'])
    return {
        'id': device.id,
        **status_info,
        'checked_at': checked_at,
        'last_seen_online': device.last_seen_online,
    }


class DeviceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Device CRUD operations and Wake-on-LAN functionality.
    
    Provides:
    - list: GET /api/devices/
    - create: POST /api/devices/
    - retrieve: GET /api/devices/{id}/
    - update: PUT /api/devices/{id}/
    - partial_update: PATCH /api/devices/{id}/
    - destroy: DELETE /api/devices/{id}/
    - wake: POST /api/devices/{id}/wake/
    - status: GET /api/devices/{id}/status/
    - status_all: GET /api/devices/status/
    """
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        Optionally filter devices by is_active status.
        Query param: ?active=true/false
        """
        queryset = Device.objects.all()
        active = self.request.query_params.get('active')
        
        if active is not None:
            if active.lower() == 'true':
                queryset = queryset.filter(is_active=True)
            elif active.lower() == 'false':
                queryset = queryset.filter(is_active=False)
        
        return queryset
    
    def create(self, request, *args, **kwargs):
        """
        Create a new device.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        logger.info(f"Device created: {serializer.data['name']} by user {request.user.username}")
        
        headers = self.get_success_headers(serializer.data)
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )
    
    def update(self, request, *args, **kwargs):
        """
        Update a device (full update).
        """
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        logger.info(f"Device updated: {serializer.data['name']} by user {request.user.username}")
        
        return Response(serializer.data)
    
    def destroy(self, request, *args, **kwargs):
        """
        Delete a device.
        """
        instance = self.get_object()
        device_name = instance.name
        self.perform_destroy(instance)
        
        logger.info(f"Device deleted: {device_name} by user {request.user.username}")
        
        return Response(
            {"message": f"Device '{device_name}' deleted successfully."},
            status=status.HTTP_204_NO_CONTENT
        )
    
    @action(detail=True, methods=['post'], url_path='wake')
    def wake(self, request, pk=None):
        """
        Send Wake-on-LAN magic packet to the device.
        
        POST /api/devices/{id}/wake/
        
        Query params:
            - check_online: If 'true', will check if device comes online (default: false)
        
        Returns:
            - 200: WoL packet sent successfully
            - 400: Device not active or invalid
            - 404: Device not found
            - 500: Error sending WoL packet
        """
        device = self.get_object()
        
        # Check if device is active
        if not device.is_active:
            return Response(
                {
                    "success": False,
                    "message": "Device is not active. Please activate it before sending WoL packet.",
                    "device_name": device.name
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Normalize MAC address (remove hyphens, use colons)
            mac_address = device.normalize_mac_address()
            
            # Get broadcast address and port from device config
            broadcast_address = device.broadcast_address or '255.255.255.255'
            port = device.port or 9
            
            # Send the Wake-on-LAN magic packet with broadcast address
            send_magic_packet(
                mac_address=mac_address,
                broadcast_address=broadcast_address,
                port=port
            )
            
            # Update last_wol_sent timestamp
            device.last_wol_sent = timezone.now()
            device.save(update_fields=['last_wol_sent'])
            
            logger.info(
                f"WoL packet sent to {device.name} ({mac_address}) "
                f"via {broadcast_address}:{port} by user {request.user.username}"
            )
            
            # Optional quick reachability check (no waiting: the client polls
            # GET /api/devices/{id}/status/ to follow the boot)
            check_online = request.query_params.get('check_online', 'false').lower() == 'true'
            device_online = None
            if check_online:
                device_online = check_device(device)['online']
            
            # Prepare response
            response_data = {
                "success": True,
                "message": f"Wake-on-LAN packet sent successfully to {device.name}",
                "device_name": device.name,
                "mac_address": mac_address,
                "broadcast_address": broadcast_address,
                "port": port,
                "timestamp": device.last_wol_sent,
                "device_online": device_online
            }
            
            serializer = DeviceWakeSerializer(response_data)
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(
                f"Error sending WoL packet to {device.name} ({device.mac_address}): {str(e)}"
            )
            
            return Response(
                {
                    "success": False,
                    "message": f"Error sending Wake-on-LAN packet: {str(e)}",
                    "device_name": device.name,
                    "mac_address": device.mac_address,
                    "timestamp": timezone.now()
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['get'], url_path='status')
    def device_status(self, request, pk=None):
        """
        Check whether the device is currently reachable.
        
        GET /api/devices/{id}/status/
        
        Uses a TCP connect to tcp_check_port when configured, falling back to ping.
        """
        device = self.get_object()
        payload = record_status(device, check_device(device), timezone.now())
        return Response(DeviceStatusSerializer(payload).data)
    
    @action(detail=False, methods=['get'], url_path='status')
    def status_all(self, request):
        """
        Check reachability of all devices (respects ?active=true/false), concurrently.
        
        GET /api/devices/status/
        """
        checked_at = timezone.now()
        payload = [
            record_status(device, status_info, checked_at)
            for device, status_info in check_devices(self.get_queryset())
        ]
        return Response(DeviceStatusSerializer(payload, many=True).data)
