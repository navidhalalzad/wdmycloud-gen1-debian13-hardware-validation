from pathlib import Path
import hashlib
import io
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from offline_backup import digest_range, PARTS, SECTOR, SECTORS
from windows_recovery import validate

class Tests(unittest.TestCase):
    def test_digest_range(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/"source"
            src.write_bytes(b"0123456789")
            out=io.BytesIO()
            self.assertEqual(digest_range(src,2,5,out),hashlib.sha256(b"23456").hexdigest())
            self.assertEqual(out.getvalue(),b"23456")
            self.assertEqual(src.read_bytes(),b"0123456789")
            with self.assertRaises(IOError):
                digest_range(src,9,2)
    def test_geometry(self):
        self.assertNotIn(4,PARTS)
        self.assertEqual(34*SECTOR,17408)
        self.assertEqual(33*SECTOR,16896)
        self.assertEqual(SECTORS*SECTOR,2000398934016)
    def test_network(self):
        validate("192.168.50.50","192.168.50.20","02:00:00:00:00:20")
        for host,target,mac in [
            ("192.168.50.50","192.168.51.20","02:00:00:00:00:20"),
            ("192.168.50.50","192.168.50.50","02:00:00:00:00:20"),
            ("192.168.50.50","192.168.50.255","02:00:00:00:00:20"),
            ("192.168.50.50","192.168.50.20","ff:ff:ff:ff:ff:ff"),
            ("192.168.50.50","192.168.50.20","00:00:00:00:00:00"),
        ]:
            with self.subTest(target=target,mac=mac),self.assertRaises(ValueError):
                validate(host,target,mac)

if __name__=="__main__":
    unittest.main()
