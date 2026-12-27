# SPDX-License-Identifier: MIT
import importlib.util
from pathlib import Path
import socket
import unittest
from unittest.mock import patch

path = Path(__file__).resolve().parents[1] / "tools" / "linux_stability_monitor.py"
spec = importlib.util.spec_from_file_location("monitor", path)
monitor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(monitor)


class MonitorTests(unittest.TestCase):
    def test_classification(self):
        for icmp, tcp, expected in [
            ("OK", "OPEN", "ONLINE"),
            ("NO_REPLY", "OPEN", "SERVICE_REACHABLE"),
            ("OK", "REFUSED", "DEGRADED"),
            ("NO_REPLY", "REFUSED", "DEGRADED"),
            ("NO_REPLY", "TIMEOUT", "UNREACHABLE"),
            ("UNAVAILABLE", "TIMEOUT", "TCP_UNREACHABLE"),
            ("ERROR", "ERROR_None", "UNKNOWN"),
        ]:
            with self.subTest(icmp=icmp, tcp=tcp):
                self.assertEqual(monitor.classify(icmp, tcp), expected)

    def test_tcp_open(self):
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen(1)
            self.assertEqual(monitor.tcp_probe("127.0.0.1", listener.getsockname()[1], 1),
                             "OPEN")

    def test_tcp_refused(self):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            self.assertEqual(monitor.tcp_probe("127.0.0.1", sock.getsockname()[1], 1),
                             "REFUSED")

    def test_missing_ping(self):
        with patch.object(monitor.shutil, "which", return_value=None):
            self.assertEqual(monitor.ping_probe("127.0.0.1", 1), "UNAVAILABLE")


if __name__ == "__main__":
    unittest.main()
