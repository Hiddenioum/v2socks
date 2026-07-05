"""Utility functions for the v2socks library."""

import socket
import time
import urllib.parse
from pathlib import Path
from .exceptions import ConnectionError

def get_free_port() -> int:
    """Finds a free TCP port on localhost.

    Returns:
        int: A free port number.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]

def get_default_bin_dir() -> Path:
    """Returns the default directory for downloaded Xray binary.

    Returns:
        Path: Path to the user's home-based bin directory.
    """
    return Path.home() / ".v2socks" / "bin"

def measure_socks5_delay(proxy_port: int, target_url: str, timeout: float = 5.0) -> float:
    """Measures the connection delay to a target URL via the local SOCKS5 proxy.

    Args:
        proxy_port (int): Port of the SOCKS5 proxy running on localhost.
        target_url (str): The target URL to measure delay to.
        timeout (float): Connection timeout in seconds. Defaults to 5.0.

    Returns:
        float: The latency/delay in milliseconds.

    Raises:
        ConnectionError: If the handshake or connection fails.
    """
    try:
        parsed = urllib.parse.urlparse(target_url)
        target_host = parsed.hostname
        if not target_host:
            raise ConnectionError(f"Invalid target URL: {target_url}")
        target_port = parsed.port or (443 if parsed.scheme == "https" else 80)
        start_time = time.perf_counter()
        with socket.create_connection(("127.0.0.1", proxy_port), timeout=timeout) as sock:
            sock.sendall(b"\x05\x01\x00")
            resp = sock.recv(2)
            if len(resp) < 2 or resp[0] != 5 or resp[1] != 0:
                raise ConnectionError("Invalid SOCKS5 greeting response.")
            host_bytes = target_host.encode("utf-8")
            port_bytes = target_port.to_bytes(2, "big")
            req = b"\x05\x01\x00\x03" + bytes([len(host_bytes)]) + host_bytes + port_bytes
            sock.sendall(req)
            resp = sock.recv(10)
            if len(resp) < 2 or resp[0] != 5 or resp[1] != 0:
                status_code = resp[1] if len(resp) >= 2 else "unknown"
                raise ConnectionError(f"SOCKS5 connection request rejected with status: {status_code}")
            return (time.perf_counter() - start_time) * 1000.0
    except Exception as e:
        raise ConnectionError(f"Failed to connect through proxy: {e}") from e