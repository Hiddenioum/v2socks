"""Unit tests for the core V2Socks client functionality."""

import unittest
from v2socks import V2Socks, V2SocksError

class TestCore(unittest.TestCase):
    """Tests client lifecycle, classmethods, and attributes."""

    def test_client_init(self) -> None:
        """Verifies standard client initialization."""
        vless_link = "vless://88888888-8888-8888-8888-888888888888@example.com:443?type=ws&security=tls#remark"
        client = V2Socks(vless_link, port=10808)
        self.assertEqual(client.port(), 10808)
        self.assertEqual(client.host, "127.0.0.1")
        self.assertEqual(client.socks_url, "socks5://127.0.0.1:10808")

    def test_client_export(self) -> None:
        """Verifies configuration structure exporting."""
        vless_link = "vless://88888888-8888-8888-8888-888888888888@example.com:443?type=ws&security=tls#remark"
        client = V2Socks(vless_link, port=10809)
        config = client.export_config()
        self.assertEqual(config["inbounds"][0]["port"], 10809)
        self.assertEqual(config["outbounds"][0]["protocol"], "vless")

    def test_duplicate_port_error(self) -> None:
        """Verifies that launching duplicate ports raises V2SocksError."""
        vless_link = "vless://88888888-8888-8888-8888-888888888888@example.com:443?type=ws&security=tls#remark"
        client1 = V2Socks(vless_link, port=20809)
        client1.start()
        with self.assertRaises(V2SocksError):
            V2Socks(vless_link, port=20809)
        client1.stop()

if __name__ == "__main__":
    unittest.main()
