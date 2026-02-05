"""
Wake-on-LAN packet sender implementation.

This module provides pure Python implementation for sending Wake-on-LAN
magic packets without external dependencies.
"""

import socket
import struct
import re
import logging
import time
import subprocess
import platform
from typing import Optional, Tuple, Dict, Any

logger = logging.getLogger(__name__)


class WakeOnLANError(Exception):
    """Exception raised for Wake-on-LAN related errors."""
    pass


class WakeOnLANSender:
    """
    Pure Python Wake-on-LAN packet sender.
    
    Sends magic packets to wake devices on the local network.
    """
    
    @staticmethod
    def normalize_mac_address(mac: str) -> str:
        """
        Normalize MAC address to XX:XX:XX:XX:XX:XX format.
        
        Args:
            mac: MAC address in various formats
            
        Returns:
            Normalized MAC address
            
        Raises:
            WakeOnLANError: If MAC address format is invalid
        """
        # Remove all separators and convert to uppercase
        mac_clean = re.sub(r'[:\-\s.]', '', mac.upper())
        
        # Validate length
        if len(mac_clean) != 12:
            raise WakeOnLANError(f"Invalid MAC address length: {mac}")
        
        # Validate hex characters
        if not re.match(r'^[0-9A-F]{12}$', mac_clean):
            raise WakeOnLANError(f"Invalid MAC address format: {mac}")
        
        # Format as XX:XX:XX:XX:XX:XX
        return ':'.join([mac_clean[i:i+2] for i in range(0, 12, 2)])
    
    @staticmethod
    def create_magic_packet(mac_address: str) -> bytes:
        """
        Create a Wake-on-LAN magic packet.
        
        Magic packet format:
        - 6 bytes of 0xFF
        - 16 repetitions of the target MAC address
        
        Args:
            mac_address: Target device MAC address
            
        Returns:
            Magic packet bytes
            
        Raises:
            WakeOnLANError: If MAC address is invalid
        """
        try:
            # Normalize MAC address
            mac_normalized = WakeOnLANSender.normalize_mac_address(mac_address)
            
            # Convert MAC to bytes
            mac_bytes = bytes.fromhex(mac_normalized.replace(':', ''))
            
            # Create magic packet
            # 6 bytes of 0xFF followed by 16 repetitions of MAC address
            magic_packet = b'\xFF' * 6 + mac_bytes * 16
            
            logger.debug(f"Created magic packet for {mac_normalized}: {len(magic_packet)} bytes")
            return magic_packet
            
        except ValueError as e:
            raise WakeOnLANError(f"Failed to create magic packet: {e}")
    
    @classmethod
    def send_wake_packet(
        cls,
        mac_address: str,
        broadcast_address: str = "255.255.255.255",
        port: int = 9
    ) -> bool:
        """
        Send Wake-on-LAN magic packet to a device.
        
        Args:
            mac_address: Target device MAC address
            broadcast_address: Network broadcast address
            port: UDP port (typically 7 or 9)
            
        Returns:
            True if packet was sent successfully
            
        Raises:
            WakeOnLANError: If sending fails
        """
        try:
            # Create magic packet
            magic_packet = cls.create_magic_packet(mac_address)
            
            # Create UDP socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            
            try:
                # Send magic packet
                sock.sendto(magic_packet, (broadcast_address, port))
                logger.info(f"Wake packet sent to {mac_address} via {broadcast_address}:{port}")
                return True
                
            finally:
                sock.close()
                
        except Exception as e:
            error_msg = f"Failed to send wake packet to {mac_address}: {e}"
            logger.error(error_msg)
            raise WakeOnLANError(error_msg)


class DeviceOnlineChecker:
    """
    Utility class to check if a device came online after wake.
    
    Provides multiple methods: ICMP ping and TCP port check.
    """
    
    @staticmethod
    def ping_device(
        ip_address: str,
        timeout: int = 3,
        count: int = 1
    ) -> bool:
        """
        Ping a device to check if it's online.
        
        Args:
            ip_address: Target IP address
            timeout: Ping timeout in seconds
            count: Number of ping attempts
            
        Returns:
            True if device responds to ping
        """
        try:
            # Determine ping command based on platform
            if platform.system().lower() == "windows":
                cmd = ["ping", "-n", str(count), "-w", str(timeout * 1000), ip_address]
            else:
                cmd = ["ping", "-c", str(count), "-W", str(timeout), ip_address]
            
            # Execute ping command
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout + 5
            )
            
            success = result.returncode == 0
            logger.debug(f"Ping {ip_address}: {'success' if success else 'failed'}")
            return success
            
        except subprocess.TimeoutExpired:
            logger.debug(f"Ping {ip_address}: timeout")
            return False
        except Exception as e:
            logger.error(f"Ping {ip_address} error: {e}")
            return False
    
    @staticmethod
    def check_tcp_port(
        ip_address: str,
        port: int,
        timeout: int = 5
    ) -> bool:
        """
        Check if a TCP port is open on a device.
        
        Args:
            ip_address: Target IP address
            port: TCP port to check
            timeout: Connection timeout in seconds
            
        Returns:
            True if port is open
        """
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            
            try:
                result = sock.connect_ex((ip_address, port))
                success = result == 0
                logger.debug(f"TCP check {ip_address}:{port}: {'open' if success else 'closed'}")
                return success
                
            finally:
                sock.close()
                
        except Exception as e:
            logger.error(f"TCP check {ip_address}:{port} error: {e}")
            return False
    
    @classmethod
    def wait_for_device_online(
        cls,
        ip_address: str,
        tcp_port: Optional[int] = None,
        max_wait_time: int = 30,
        check_interval: int = 2
    ) -> Tuple[bool, float]:
        """
        Wait for a device to come online after wake.
        
        Uses a progressive checking strategy:
        1. Quick initial checks (1-2 seconds apart)
        2. Then slower checks for remaining time
        
        Args:
            ip_address: Target IP address
            tcp_port: Optional TCP port to check (if None, uses ping)
            max_wait_time: Maximum time to wait in seconds
            check_interval: Interval between checks in seconds
            
        Returns:
            Tuple of (came_online, time_taken)
        """
        start_time = time.time()
        attempts = 0
        
        # Progressive checking: fast initial checks, then slower
        while time.time() - start_time < max_wait_time:
            attempts += 1
            
            # Check if device is online
            if tcp_port:
                online = cls.check_tcp_port(ip_address, tcp_port, timeout=3)
            else:
                online = cls.ping_device(ip_address, timeout=2, count=1)
            
            if online:
                elapsed = time.time() - start_time
                logger.info(f"Device {ip_address} came online after {elapsed:.1f}s (attempt {attempts})")
                return True, elapsed
            
            # Progressive wait times: quick checks first, then slower
            if attempts <= 3:
                wait_time = 1  # Quick checks for first 3 attempts
            elif attempts <= 6:
                wait_time = 2  # Medium speed
            else:
                wait_time = check_interval  # Normal interval
            
            time.sleep(wait_time)
        
        elapsed = time.time() - start_time
        logger.info(f"Device {ip_address} did not come online within {max_wait_time}s ({attempts} attempts)")
        return False, elapsed
    
    @classmethod
    def smart_device_check(
        cls,
        device_name: str,
        mac_address: str,
        ip_address: Optional[str] = None,
        tcp_port: Optional[int] = None,
        max_wait_time: int = 30
    ) -> Tuple[bool, float, str]:
        """
        Smart device online detection with multiple strategies.
        
        Strategy:
        1. If IP + TCP port provided: check TCP connection
        2. If only IP provided: use ping
        3. If no IP provided: skip check but return helpful message
        
        Args:
            device_name: Friendly device name for logging
            mac_address: Device MAC address
            ip_address: Device IP (optional)
            tcp_port: TCP port to check (optional)
            max_wait_time: Maximum wait time
            
        Returns:
            Tuple of (came_online, time_taken, check_method)
        """
        if not ip_address:
            logger.info(f"Device {device_name}: No IP address provided, skipping online check")
            return None, 0.0, "skipped_no_ip"
        
        try:
            # Validate IP address format
            socket.inet_aton(ip_address)
        except socket.error:
            logger.warning(f"Device {device_name}: Invalid IP address '{ip_address}', skipping online check")
            return None, 0.0, "invalid_ip"
        
        logger.info(f"Device {device_name}: Starting online check for {ip_address}")
        
        if tcp_port:
            logger.info(f"Device {device_name}: Using TCP port check ({tcp_port})")
            came_online, duration = cls.wait_for_device_online(
                ip_address, tcp_port, max_wait_time, 2
            )
            return came_online, duration, f"tcp_port_{tcp_port}"
        else:
            logger.info(f"Device {device_name}: Using ping check")
            came_online, duration = cls.wait_for_device_online(
                ip_address, None, max_wait_time, 2
            )
            return came_online, duration, "ping"


def send_wake_on_lan(
    mac_address: str,
    broadcast_address: str = "255.255.255.255",
    port: int = 9,
    check_online: bool = False,
    ping_address: Optional[str] = None,
    tcp_port: Optional[int] = None,
    max_wait_time: int = 30,
    device_name: str = "Unknown Device"
) -> Dict[str, Any]:
    """
    High-level function to send Wake-on-LAN packet and optionally check if device comes online.
    
    Args:
        mac_address: Target device MAC address
        broadcast_address: Network broadcast address
        port: UDP port for magic packet
        check_online: Whether to check if device comes online
        ping_address: IP address to ping (if checking online)
        tcp_port: TCP port to check (if checking online)
        max_wait_time: Maximum time to wait for device to come online
        device_name: Friendly device name for logging
        
    Returns:
        Dictionary with operation results
    """
    result = {
        'success': False,
        'error': None,
        'came_online': None,
        'online_check_duration': None,
        'check_method': None
    }
    
    try:
        # Send wake packet
        WakeOnLANSender.send_wake_packet(mac_address, broadcast_address, port)
        result['success'] = True
        logger.info(f"Wake packet sent successfully to {device_name} ({mac_address})")
        
        # Check if device comes online (if requested and IP provided)
        if check_online:
            came_online, duration, method = DeviceOnlineChecker.smart_device_check(
                device_name=device_name,
                mac_address=mac_address,
                ip_address=ping_address,
                tcp_port=tcp_port,
                max_wait_time=max_wait_time
            )
            result['came_online'] = came_online
            result['online_check_duration'] = duration
            result['check_method'] = method
        
    except WakeOnLANError as e:
        result['error'] = str(e)
        logger.error(f"Wake-on-LAN failed for {device_name}: {e}")
    
    return result