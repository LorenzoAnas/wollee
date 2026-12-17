from rest_framework import serializers
from .models import Device


class DeviceSerializer(serializers.ModelSerializer):
    """
    Serializer for Device model.
    Handles serialization/deserialization of device data.
    """
    
    class Meta:
        model = Device
        fields = [
            'id',
            'name',
            'mac_address',
            'ip_address',
            'broadcast_address',
            'port',
            'tcp_check_port',
            'description',
            'is_active',
            'last_wol_sent',
            'last_seen_online',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'last_wol_sent', 'last_seen_online', 'created_at', 'updated_at']
    
    def validate_mac_address(self, value):
        """
        Validate and normalize MAC address format.
        Accepts both colon and hyphen separators.
        """
        # Normalize to uppercase and replace hyphens with colons
        normalized = value.replace('-', ':').upper()
        return normalized
    
    def validate_ip_address(self, value):
        """
        Additional validation for IP address.
        Ensures each octet is in valid range (0-255).
        """
        octets = value.split('.')
        if len(octets) != 4:
            raise serializers.ValidationError("IP address must have 4 octets.")
        
        for octet in octets:
            try:
                num = int(octet)
                if num < 0 or num > 255:
                    raise serializers.ValidationError(
                        f"Each octet must be between 0 and 255. Got: {num}"
                    )
            except ValueError:
                raise serializers.ValidationError(f"Invalid octet: {octet}")
        
        return value

    def to_internal_value(self, data):
        """
        Treat an empty tcp_check_port (e.g. a cleared form field) as "not set"
        instead of rejecting it as an invalid integer.
        """
        if hasattr(data, 'get') and data.get('tcp_check_port') == '':
            data = data.copy()
            data['tcp_check_port'] = None
        return super().to_internal_value(data)


class DeviceStatusSerializer(serializers.Serializer):
    """
    Serializer for a device reachability check.
    """
    id = serializers.IntegerField()
    online = serializers.BooleanField(allow_null=True)
    method = serializers.CharField(allow_null=True)
    latency_ms = serializers.FloatField(allow_null=True)
    detected_ip = serializers.CharField(allow_null=True)
    checked_at = serializers.DateTimeField()
    last_seen_online = serializers.DateTimeField(allow_null=True)


class DeviceWakeSerializer(serializers.Serializer):
    """
    Serializer for Wake-on-LAN action response.
    """
    success = serializers.BooleanField()
    message = serializers.CharField()
    device_name = serializers.CharField()
    mac_address = serializers.CharField()
    broadcast_address = serializers.CharField(required=False)
    port = serializers.IntegerField(required=False)
    timestamp = serializers.DateTimeField()
    device_online = serializers.BooleanField(required=False, allow_null=True)
