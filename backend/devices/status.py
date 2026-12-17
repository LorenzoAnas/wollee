"""
Reachability checks used to tell whether a device is powered on.

Probes, in the order they are tried:

* TCP: try to open a connection to the device's ``tcp_check_port``.
  A completed handshake *or* an immediate refusal (RST) both prove the
  host is up - only the OS of a running machine answers with a refusal.
  This is the strongest signal: the OS has booted and its network stack runs.
* ARP: ask "who has <ip>?" on the LAN (needs ``arping`` and host networking).
  Firewalls cannot block ARP, so this catches Windows machines that drop ping
  and closed ports. The reply's MAC is checked against the device's MAC.
  Caveat: some NICs answer ARP while the PC sleeps (ARP offload), so an
  ARP-only result is reported with ``method="arp"`` for the UI to qualify.
* ICMP: a single ``ping``, for targets ARP cannot reach (another subnet) or
  when ``arping`` is not installed.

If the device does not answer at its configured IP, the kernel ARP cache is
searched for its MAC address: when DHCP handed it a new IP, the device is
reported online with ``detected_ip`` set to where it was found.
"""
import errno
import logging
import re
import shutil
import socket
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 1.5  # seconds per probe

# errno values that mean "something answered at that IP"
_HOST_ANSWERED = {errno.ECONNREFUSED}

_PING_BIN = shutil.which('ping')
_ARPING_BIN = shutil.which('arping')
_PING_TIME_RE = re.compile(r'time[=<]([\d.]+)\s*ms')
_ARPING_REPLY_RE = re.compile(r'reply from \S+ \[([0-9A-Fa-f:]{17})\]\s+([\d.]+)ms')
_ARP_TABLE = '/proc/net/arp'
_ARP_FLAG_COMPLETE = 0x2


def tcp_probe(ip_address, port, timeout=DEFAULT_TIMEOUT):
    """Return (online, latency_ms) for a TCP connection attempt."""
    start = time.monotonic()
    try:
        with socket.create_connection((ip_address, port), timeout=timeout):
            pass
        return True, _elapsed_ms(start)
    except OSError as exc:
        if exc.errno in _HOST_ANSWERED:
            return True, _elapsed_ms(start)
        logger.debug("TCP probe %s:%s failed: %s", ip_address, port, exc)
        return False, None


def icmp_probe(ip_address, timeout=DEFAULT_TIMEOUT):
    """Return (online, latency_ms) for a single ping, or (None, None) if ping is unavailable."""
    if not _PING_BIN:
        return None, None
    wait = max(1, int(round(timeout)))
    try:
        result = subprocess.run(
            [_PING_BIN, '-c', '1', '-W', str(wait), '-n', ip_address],
            capture_output=True, text=True, timeout=wait + 2,
        )
    except (subprocess.SubprocessError, OSError) as exc:
        logger.debug("Ping %s failed: %s", ip_address, exc)
        return None, None
    if result.returncode != 0:
        return False, None
    match = _PING_TIME_RE.search(result.stdout)
    return True, (round(float(match.group(1)), 1) if match else None)


def arp_probe(ip_address, timeout=DEFAULT_TIMEOUT):
    """
    Return (online, latency_ms, mac) for a single ARP request.
    ``online`` is None when ARP cannot be used (no arping, or target not on a local subnet).
    """
    if not _ARPING_BIN:
        return None, None, None
    wait = max(1, int(round(timeout)))
    try:
        result = subprocess.run(
            [_ARPING_BIN, '-c', '1', '-w', str(wait), ip_address],
            capture_output=True, text=True, timeout=wait + 2,
        )
    except (subprocess.SubprocessError, OSError) as exc:
        logger.debug("arping %s failed: %s", ip_address, exc)
        return None, None, None
    match = _ARPING_REPLY_RE.search(result.stdout)
    if match:
        return True, round(float(match.group(2)), 1), match.group(1).upper()
    if result.returncode == 1:  # request sent, nobody answered
        return False, None, None
    return None, None, None  # e.g. no interface can reach that IP


def ips_for_mac(mac_address, arp_table=_ARP_TABLE):
    """Return the IPs the kernel ARP cache currently resolves to this MAC."""
    try:
        with open(arp_table) as table:
            rows = table.read().splitlines()[1:]
    except OSError:
        return []
    ips = []
    for row in rows:
        fields = row.split()
        if len(fields) < 4:
            continue
        ip, flags, mac = fields[0], fields[2], fields[3]
        if mac.upper() == mac_address and int(flags, 16) & _ARP_FLAG_COMPLETE:
            ips.append(ip)
    return ips


def probe_ip(ip_address, mac_address, tcp_port=None, timeout=DEFAULT_TIMEOUT):
    """Probe one IP for the device with ``mac_address`` (colon-separated, upper case)."""
    if tcp_port:
        online, latency = tcp_probe(ip_address, tcp_port, timeout)
        if online:
            return _result(True, 'tcp', latency)

    online, latency, mac = arp_probe(ip_address, timeout)
    if online and mac == mac_address:
        return _result(True, 'arp', latency)
    if online is not None:
        # ARP gave a definite answer: nobody there, or another machine holds this IP.
        # Ping cannot do better on the local network, so don't spend time on it.
        return _result(False, 'arp')

    online, latency = icmp_probe(ip_address, timeout)
    if online is not None:
        return _result(online, 'icmp', latency)

    if tcp_port:
        return _result(False, 'tcp')
    return _result(None, None)


def check_device(device, timeout=DEFAULT_TIMEOUT):
    """
    Probe a device and return a status dict::

        {"online": bool|None, "method": "tcp"|"arp"|"icmp"|None,
         "latency_ms": float|None, "detected_ip": str|None}

    ``online`` is None only when no probe could be run at all.
    ``detected_ip`` is set when the device was found at an IP other than its configured one.
    """
    mac = device.normalize_mac_address()
    status = probe_ip(device.ip_address, mac, device.tcp_check_port, timeout)
    if status['online']:
        return status

    for ip in ips_for_mac(mac):
        if ip == device.ip_address:
            continue
        found = probe_ip(ip, mac, device.tcp_check_port, timeout)
        if found['online']:
            logger.info("%s answered at %s instead of %s", device.name, ip, device.ip_address)
            return {**found, 'detected_ip': ip}
    return status


def check_devices(devices, timeout=DEFAULT_TIMEOUT, max_workers=16):
    """Probe several devices concurrently. Returns a list of (device, status) pairs."""
    devices = list(devices)
    if not devices:
        return []
    with ThreadPoolExecutor(max_workers=min(max_workers, len(devices))) as pool:
        statuses = pool.map(lambda d: check_device(d, timeout), devices)
        return list(zip(devices, statuses))


def _elapsed_ms(start):
    return round((time.monotonic() - start) * 1000, 1)


def _result(online, method, latency_ms=None):
    return {'online': online, 'method': method, 'latency_ms': latency_ms, 'detected_ip': None}
