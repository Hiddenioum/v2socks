"""Unit tests for the utility functions module."""

import unittest
from v2socks.utils import get_free_port, get_default_bin_dir

class TestUtils(unittest.TestCase):
    """Tests helper utilities."""

    def test_get_free_port(self) -> None:
        """Verifies that a free port can be found successfully."""
        port = get_free_port()
        self.assertIsInstance(port, int)
        self.assertTrue(port > 0)

    def test_get_default_bin_dir(self) -> None:
        """Verifies default binary directory retrieval."""
        path = get_default_bin_dir()
        self.assertTrue(path.name == "bin")
        self.assertTrue(path.parent.name == ".v2socks")

if __name__ == "__main__":
    unittest.main()
