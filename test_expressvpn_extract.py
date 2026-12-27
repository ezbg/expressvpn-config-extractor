import tempfile
import unittest
from pathlib import Path

import expressvpn_extract as e

SOURCE = 'CAs: []string{\n"AAAA",\n"BBBB",\n},\nCert: "CCCC",\nRSAKey: "DDDD",\nTLSAuth: "' + "ab" * 32 + '",'
SERVER = {"vpn": "openvpn", "udp": True, "country": "Côte d'Ivoire", "hostname": "x-1.example.com"}


class Tests(unittest.TestCase):
    def test_secrets(self):
        text = e.shared_secrets(SOURCE)
        self.assertEqual(text.count("BEGIN CERTIFICATE"), 3)
        self.assertIn("ab" * 16 + "\n" + "ab" * 16, text)
        with self.assertRaises(ValueError):
            e.shared_secrets(SOURCE.replace("RSAKey", "Autre"))

    def test_generate(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(e.generate([SERVER, SERVER | {"vpn": "wireguard"}], "SECRETS", Path(tmp)), 1)
            text = next(Path(tmp).glob("*.ovpn")).read_text(encoding="utf-8")
            self.assertIn("remote x-1.example.com 1195\n", text)
            self.assertIn("SECRETS", text)
            for bad in ([SERVER | {"hostname": "x 1\nup evil"}], []):
                with self.assertRaises(ValueError):
                    e.generate(bad, "", Path(tmp))


if __name__ == "__main__":
    unittest.main()
