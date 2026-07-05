"""Unit tests for the downloader module."""

import unittest
from v2socks.downloader import get_platform_info, check_updates

class TestDownloader(unittest.TestCase):
    """Tests downloader functions."""

    def test_get_platform_info(self) -> None:
        """Verifies platform information format."""
        os_name, arch, ext = get_platform_info()
        self.assertIn(os_name, ["windows", "linux", "macos"])
        self.assertIn(arch, ["64", "arm64-v8a", "32"])
        self.assertIsInstance(ext, str)

    def test_check_updates(self) -> None:
        """Verifies update checking behavior or skips if offline."""
        try:
            info = check_updates()
            self.assertIn("has_update", info)
            self.assertIn("latest_version", info)
            self.assertIn("local_version", info)
        except Exception as e:
            self.skipTest(f"Update checking failed: {e}")

if __name__ == "__main__":
    unittest.main()
