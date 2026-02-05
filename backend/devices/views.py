from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from wakeonlan import send_magic_packet
import logging

from .models import Device
from .serializers import DeviceSerializer, DeviceWakeSerializer

logger = logging.getLogger(__name__)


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
            
            # Send the Wake-on-LAN magic packet
            # The send_magic_packet can accept MAC address as string
            send_magic_packet(mac_address)
            
            # Update last_wol_sent timestamp
            device.last_wol_sent = timezone.now()
            device.save(update_fields=['last_wol_sent'])
            
            logger.info(
                f"WoL packet sent to {device.name} ({mac_address}) "
                f"by user {request.user.username}"
            )
            
            # Prepare response
            response_data = {
                "success": True,
                "message": f"Wake-on-LAN packet sent successfully to {device.name}",
                "device_name": device.name,
                "mac_address": mac_address,
                "timestamp": device.last_wol_sent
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
