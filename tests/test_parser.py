"""Unit tests for the V2Ray config parser module."""

import unittest
from v2socks.parser import parse_config, generate_full_config
from v2socks.exceptions import ParseError

class TestParser(unittest.TestCase):
    """Tests config link parsing and full config generation."""

    def test_parse_vless(self) -> None:
        """Verifies parsing of a standard VLESS configuration link."""
        vless_link = "vless://88888888-8888-8888-8888-888888888888@example.com:443?type=ws&security=tls&sni=example.com&path=%2F#remark"
        outbound = parse_config(vless_link)
        self.assertEqual(outbound["protocol"], "vless")
        self.assertEqual(outbound["settings"]["vnext"][0]["address"], "example.com")
        self.assertEqual(outbound["settings"]["vnext"][0]["port"], 443)
        self.assertEqual(outbound["streamSettings"]["network"], "ws")
        self.assertEqual(outbound["streamSettings"]["security"], "tls")

    def test_parse_trojan(self) -> None:
        """Verifies parsing of a standard Trojan configuration link."""
        trojan_link = "trojan://my-password@example.com:443?type=tcp&security=tls&sni=example.com#remark"
        outbound = parse_config(trojan_link)
        self.assertEqual(outbound["protocol"], "trojan")
        self.assertEqual(outbound["settings"]["servers"][0]["address"], "example.com")
        self.assertEqual(outbound["settings"]["servers"][0]["port"], 443)
        self.assertEqual(outbound["settings"]["servers"][0]["password"], "my-password")
        self.assertEqual(outbound["streamSettings"]["security"], "tls")

    def test_parse_vmess(self) -> None:
        """Verifies parsing of a standard VMess configuration link."""
        vmess_link = "vmess://eyJhZGQiOiJleGFtcGxlLmNvbSIsImFpZCI6MCwiaG9zdCI6IiIsImlkIjoiODg4ODg4ODgtODg4OC04ODg4LTg4ODgtODg4ODg4ODg4ODg4IiwibmV0Ijoid3MiLCJwYXRoIjoiLyIsInBvcnQiOjQ0Mywic25pIjoiZXhhbXBsZS5jb20iLCJ0bHMiOiJ0bHMiLCJ0eXBlIjoibm9uZSJ9"
        outbound = parse_config(vmess_link)
        self.assertEqual(outbound["protocol"], "vmess")
        self.assertEqual(outbound["settings"]["vnext"][0]["address"], "example.com")
        self.assertEqual(outbound["settings"]["vnext"][0]["port"], 443)
        self.assertEqual(outbound["streamSettings"]["network"], "ws")
        self.assertEqual(outbound["streamSettings"]["security"], "tls")

    def test_invalid_protocol(self) -> None:
        """Verifies that an unsupported protocol link raises a ParseError."""
        invalid_link = "ss://method:password@example.com:443"
        with self.assertRaises(ParseError):
            parse_config(invalid_link)

    def test_generate_full_config(self) -> None:
        """Verifies full config JSON structure generation."""
        vless_link = "vless://88888888-8888-8888-8888-888888888888@example.com:443?type=ws&security=tls#remark"
        outbound = parse_config(vless_link)
        config = generate_full_config(10808, outbound)
        self.assertEqual(config["inbounds"][0]["port"], 10808)
        self.assertEqual(config["outbounds"][0]["protocol"], "vless")

if __name__ == "__main__":
    unittest.main()
