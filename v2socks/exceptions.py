"""Custom exception classes for the v2socks library."""

class V2SocksError(Exception):
    """Base exception class for all errors in the v2socks library."""

class ParseError(V2SocksError):
    """Raised when parsing the V2Ray/Xray config link fails."""

class CoreNotFoundError(V2SocksError):
    """Raised when the Xray core executable is not found or is invalid."""

class DownloadError(V2SocksError):
    """Raised when downloading the Xray core executable fails."""

class ConnectionError(V2SocksError):
    """Raised when the connection test or delay measurement fails."""
