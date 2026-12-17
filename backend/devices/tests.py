import errno
import socket
from unittest import mock

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from . import status as device_status
from .models import Device


class ProbeTests(TestCase):
    def _listening_port(self):
        server = socket.socket()
        server.bind(('127.0.0.1', 0))
        server.listen(1)
        self.addCleanup(server.close)
        return server.getsockname()[1]

    def _closed_port(self):
        sock = socket.socket()
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
        sock.close()
        return port

    def test_tcp_open_port_is_online(self):
        online, latency = device_status.tcp_probe('127.0.0.1', self._listening_port())
        self.assertTrue(online)
        self.assertIsNotNone(latency)

    def test_tcp_refused_port_still_means_host_is_up(self):
        online, _ = device_status.tcp_probe('127.0.0.1', self._closed_port())
        self.assertTrue(online)

    def test_tcp_timeout_is_offline(self):
        with mock.patch('socket.create_connection', side_effect=socket.timeout()):
            self.assertEqual(device_status.tcp_probe('10.0.0.1', 3389), (False, None))

    def test_tcp_unreachable_is_offline(self):
        err = OSError(errno.EHOSTUNREACH, 'No route to host')
        with mock.patch('socket.create_connection', side_effect=err):
            self.assertEqual(device_status.tcp_probe('10.0.0.1', 3389), (False, None))

    def _device(self, **kw):
        return Device(name='x', mac_address='aa-bb-cc-dd-ee-ff', ip_address='10.0.0.1', **kw)

    def test_check_device_falls_back_to_ping_without_arp(self):
        with mock.patch.object(device_status, 'tcp_probe', return_value=(False, None)), \
                mock.patch.object(device_status, 'arp_probe', return_value=(None, None, None)), \
                mock.patch.object(device_status, 'icmp_probe', return_value=(True, 0.4)), \
                mock.patch.object(device_status, 'ips_for_mac', return_value=[]):
            status = device_status.check_device(self._device(tcp_check_port=3389))
        self.assertEqual((status['online'], status['method']), (True, 'icmp'))

    def test_arp_catches_firewalled_host(self):
        with mock.patch.object(device_status, 'tcp_probe', return_value=(False, None)), \
                mock.patch.object(device_status, 'arp_probe', return_value=(True, 0.7, 'AA:BB:CC:DD:EE:FF')):
            status = device_status.check_device(self._device(tcp_check_port=3389))
        self.assertEqual((status['online'], status['method']), (True, 'arp'))

    def test_arp_reply_from_other_machine_is_not_our_device(self):
        with mock.patch.object(device_status, 'arp_probe', return_value=(True, 0.7, '11:22:33:44:55:66')), \
                mock.patch.object(device_status, 'ips_for_mac', return_value=[]):
            self.assertFalse(device_status.check_device(self._device())['online'])

    def test_device_found_at_new_dhcp_address(self):
        def arp(ip, timeout):
            return (True, 0.5, 'AA:BB:CC:DD:EE:FF') if ip == '10.0.0.7' else (False, None, None)
        with mock.patch.object(device_status, 'arp_probe', side_effect=arp), \
                mock.patch.object(device_status, 'ips_for_mac', return_value=['10.0.0.7']):
            status = device_status.check_device(self._device())
        self.assertEqual((status['online'], status['detected_ip']), (True, '10.0.0.7'))

    def test_ips_for_mac_reads_only_complete_entries(self):
        import tempfile
        with tempfile.NamedTemporaryFile('w', suffix='arp', delete=False) as f:
            f.write('IP address  HW type  Flags  HW address  Mask  Device\n'
                    '10.0.0.7  0x1  0x2  aa:bb:cc:dd:ee:ff  *  eth0\n'
                    '10.0.0.9  0x1  0x0  aa:bb:cc:dd:ee:ff  *  eth0\n'
                    '10.0.0.8  0x1  0x2  11:22:33:44:55:66  *  eth0\n')
        self.addCleanup(lambda: __import__('os').unlink(f.name))
        self.assertEqual(device_status.ips_for_mac('AA:BB:CC:DD:EE:FF', f.name), ['10.0.0.7'])

    def test_check_device_without_any_probe_is_unknown(self):
        with mock.patch.object(device_status, 'arp_probe', return_value=(None, None, None)), \
                mock.patch.object(device_status, 'icmp_probe', return_value=(None, None)), \
                mock.patch.object(device_status, 'ips_for_mac', return_value=[]):
            self.assertIsNone(device_status.check_device(self._device())['online'])


class StatusApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(User.objects.create_user('u', password='p'))
        self.pc = Device.objects.create(name='PC', mac_address='AA:BB:CC:DD:EE:01',
                                        ip_address='192.168.1.10', tcp_check_port=3389)
        self.nas = Device.objects.create(name='NAS', mac_address='AA:BB:CC:DD:EE:02',
                                         ip_address='192.168.1.11', is_active=False)

    def test_requires_auth(self):
        self.assertEqual(APIClient().get('/api/devices/status/').status_code, 401)

    @mock.patch('devices.views.check_device',
                return_value={'online': True, 'method': 'tcp', 'latency_ms': 2.0, 'detected_ip': None})
    def test_single_status_records_last_seen(self, _):
        resp = self.client.get(f'/api/devices/{self.pc.id}/status/')
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.data['online'])
        self.assertEqual(resp.data['method'], 'tcp')
        self.pc.refresh_from_db()
        self.assertIsNotNone(self.pc.last_seen_online)

    @mock.patch('devices.views.check_device',
                return_value={'online': False, 'method': 'tcp', 'latency_ms': None, 'detected_ip': None})
    def test_offline_does_not_touch_last_seen(self, _):
        resp = self.client.get(f'/api/devices/{self.pc.id}/status/')
        self.assertFalse(resp.data['online'])
        self.pc.refresh_from_db()
        self.assertIsNone(self.pc.last_seen_online)

    def test_bulk_status_respects_active_filter(self):
        with mock.patch.object(device_status, 'check_device',
                               return_value={'online': False, 'method': 'icmp', 'latency_ms': None, 'detected_ip': None}):
            all_resp = self.client.get('/api/devices/status/')
            active_resp = self.client.get('/api/devices/status/?active=true')
        self.assertEqual({d['id'] for d in all_resp.data}, {self.pc.id, self.nas.id})
        self.assertEqual([d['id'] for d in active_resp.data], [self.pc.id])

    def test_blank_tcp_check_port_is_accepted(self):
        resp = self.client.post('/api/devices/', {
            'name': 'New', 'mac_address': 'aa-bb-cc-dd-ee-03', 'ip_address': '192.168.1.12',
            'broadcast_address': '192.168.1.255', 'port': 9, 'tcp_check_port': '',
        }, format='json')
        self.assertEqual(resp.status_code, 201, resp.data)
        self.assertIsNone(resp.data['tcp_check_port'])
        self.assertEqual(resp.data['mac_address'], 'AA:BB:CC:DD:EE:03')

    @mock.patch('devices.views.send_magic_packet', return_value=True)
    def test_wake_no_longer_blocks(self, send):
        resp = self.client.post(f'/api/devices/{self.pc.id}/wake/')
        self.assertEqual(resp.status_code, 200)
        self.assertIsNone(resp.data['device_online'])
        send.assert_called_once()
