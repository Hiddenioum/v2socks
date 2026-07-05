"""Core module for managing Xray client processes and proxies."""

import subprocess
import json
import time
import tempfile
import os
import atexit
from typing import Dict, Any, Tuple
from .downloader import download_xray, get_platform_info
from .parser import parse_config, generate_full_config
from .utils import get_free_port, measure_socks5_delay
from .exceptions import CoreNotFoundError, DownloadError, ConnectionError, V2SocksError

class V2Socks:
    """Manages a local Xray SOCKS5 proxy client instance."""

    _custom_core_path = None
    _instances: Dict[int, "V2Socks"] = {}

    @classmethod
    def set_core_path(cls, path: str) -> None:
        """Sets a custom path for the Xray core executable globally.

        Args:
            path (str): Absolute path to the Xray executable.
        """
        cls._custom_core_path = path

    @classmethod
    def is_active(cls, port: int) -> bool:
        """Checks if a client is active on the specified port.

        Args:
            port (int): The port to check.

        Returns:
            bool: True if the client is registered and alive, False otherwise.
        """
        instance = cls._instances.get(port)
        return instance is not None and instance.is_alive()

    def __init__(self, config_link: str, port: int = None, verbose: bool = False):
        """Initializes the V2Socks client.

        Args:
            config_link (str): The V2Ray configuration link.
            port (int, optional): The port to listen on. If None, a free port is found.
            verbose (bool): If True, logs Xray output and connection details.

        Raises:
            V2SocksError: If the specified port is already in use by another instance.
        """
        self.config_link = config_link
        self.verbose = verbose
        self.process = None
        self.config_file_path = None
        if port:
            if port in self._instances:
                raise V2SocksError(f"Port {port} is already registered by another V2Socks instance.")
            self._port = port
        else:
            self._port = get_free_port()

    def start(self) -> None:
        """Generates configuration and starts the Xray client process.

        Raises:
            CoreNotFoundError: If the Xray executable cannot be found or run.
            V2SocksError: If the Xray process fails to start.
        """
        if self.is_alive():
            return
        try:
            outbound = parse_config(self.config_link)
            full_config = generate_full_config(self._port, outbound)
            tf = tempfile.NamedTemporaryFile(
                mode="w+",
                delete=False,
                suffix=".json",
                encoding="utf-8"
            )
            json.dump(full_config, tf, indent=2)
            self.config_file_path = tf.name
            tf.close()
            if self._custom_core_path:
                executable = self._custom_core_path
            else:
                executable = download_xray()
            if not os.path.exists(executable):
                raise CoreNotFoundError(f"Xray core executable not found at: {executable}")
            os_name, _, _ = get_platform_info()
            if os_name != "windows" and not os.access(executable, os.X_OK):
                raise CoreNotFoundError(f"Xray file is not executable: {executable}")
            cmd = [executable, "-c", self.config_file_path]
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL if not self.verbose else None,
                stderr=subprocess.DEVNULL if not self.verbose else None
            )
            time.sleep(1.0)
            if self.process.poll() is not None:
                raise V2SocksError("Xray process terminated unexpectedly on startup.")
            self._instances[self._port] = self
            atexit.register(self.stop)
        except Exception as e:
            self.stop()
            raise e

    def stop(self) -> None:
        """Stops the Xray process and cleans up temporary config files."""
        if self.process:
            self.process.terminate()
            try:
                self.process.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                self.process.kill()
            self.process = None
        if self._port in self._instances:
            self._instances.pop(self._port, None)
        if self.config_file_path and os.path.exists(self.config_file_path):
            try:
                os.remove(self.config_file_path)
            except Exception:
                pass

    def port(self) -> int:
        """Gets the port number used by this client.

        Returns:
            int: The active port number.
        """
        return self._port

    def is_alive(self) -> bool:
        """Checks if the Xray process is currently running.

        Returns:
            bool: True if the process is running, False otherwise.
        """
        return self.process is not None and self.process.poll() is None

    def delay(self, target: str = "https://www.google.com", timeout: float = 5.0) -> float:
        """Measures connection latency to a target URL in milliseconds.

        Args:
            target (str): The target URL to test connection to.
            timeout (float): Time in seconds before timeout occurs.

        Returns:
            float: Delay in milliseconds.

        Raises:
            ConnectionError: If the proxy is not running or connection fails.
        """
        if not self.is_alive():
            raise ConnectionError("Proxy client is not running.")
        return measure_socks5_delay(self._port, target, timeout)

    def export_config(self) -> Dict[str, Any]:
        """Exports the generated configuration structure as a dictionary.

        Returns:
            dict: The full Xray configuration structure.
        """
        outbound = parse_config(self.config_link)
        return generate_full_config(self._port, outbound)

    def __enter__(self) -> "V2Socks":
        """Starts the client when entering the context.

        Returns:
            V2Socks: The active client instance.
        """
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Stops the client when exiting the context."""
        self.stop()

    @property
    def socks_url(self) -> str:
        """Gets the SOCKS5 proxy URL string.

        Returns:
            str: SOCKS5 address string.
        """
        return f"socks5://127.0.0.1:{self._port}"

    @property
    def host(self) -> str:
        """Gets the local IP address the proxy is listening on.

        Returns:
            str: The local IP address (always '127.0.0.1').
        """
        return "127.0.0.1"