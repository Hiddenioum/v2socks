"""The v2socks library for converting V2Ray configurations to SOCKS5 proxies."""

from .core import V2Socks
from .exceptions import (
    V2SocksError,
    ParseError,
    CoreNotFoundError,
    DownloadError,
    ConnectionError,
)
from .downloader import check_updates, update_core

__version__ = "1.0.0"
__all__ = [
    "V2Socks",
    "V2SocksError",
    "ParseError",
    "CoreNotFoundError",
    "DownloadError",
    "ConnectionError",
    "check_updates",
    "update_core",
]