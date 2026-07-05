"""Parser module for V2Ray config links."""

import json
import base64
import urllib.parse
from .exceptions import ParseError

def parse_config(link: str) -> dict:
    """Dispatches config link parsing based on the protocol.

    Args:
        link (str): The configuration link.

    Returns:
        dict: The parsed outbound configuration dictionary.

    Raises:
        ParseError: If the protocol is unsupported or parsing fails.
    """
    if link.startswith("vmess://"):
        return _parse_vmess(link)
    elif link.startswith("vless://"):
        return _parse_vless(link)
    elif link.startswith("trojan://"):
        return _parse_trojan(link)
    else:
        raise ParseError(
            "Unsupported protocol. Only vmess://, vless://, and trojan:// are supported."
        )

def _parse_vmess(link: str) -> dict:
    """Parses a VMess configuration link.

    Args:
        link (str): The VMess configuration link.

    Returns:
        dict: The parsed outbound configuration.

    Raises:
        ParseError: If the base64 format or JSON content is invalid.
    """
    b64 = link[8:]
    if "#" in b64:
        b64 = b64.split("#")[0]
    if "?" in b64:
        b64 = b64.split("?")[0]
    b64 = b64.strip()
    b64 = urllib.parse.unquote(b64)
    padding = len(b64) % 4
    if padding:
        b64 += "=" * (4 - padding)
    try:
        decoded_bytes = base64.b64decode(b64, altchars=b"-_")
        conf = json.loads(decoded_bytes.decode("utf-8"))
    except Exception as e:
        raise ParseError(f"Invalid VMess link format: {e}") from e
    try:
        outbound = {
            "protocol": "vmess",
            "settings": {
                "vnext": [{
                    "address": conf.get("add"),
                    "port": int(conf.get("port")),
                    "users": [{
                        "id": conf.get("id"),
                        "alterId": int(conf.get("aid", 0)),
                        "security": "auto"
                    }]
                }]
            },
            "streamSettings": {
                "network": conf.get("net", "tcp"),
                "security": conf.get("tls", "none")
            }
        }
        net = conf.get("net", "tcp")
        tls = conf.get("tls", "none")
        if net == "ws":
            outbound["streamSettings"]["wsSettings"] = {
                "path": conf.get("path", "/"),
                "headers": {"Host": conf.get("host", "")}
            }
        elif net == "grpc":
            outbound["streamSettings"]["grpcSettings"] = {
                "serviceName": conf.get("path", "")
            }
        elif net == "xhttp":
            outbound["streamSettings"]["xhttpSettings"] = {
                "path": conf.get("path", "/"),
                "host": conf.get("host", ""),
                "mode": conf.get("mode", "stream-one")
            }
        if tls == "tls":
            outbound["streamSettings"]["tlsSettings"] = {
                "serverName": conf.get("sni") or conf.get("host") or conf.get("add")
            }
        return outbound
    except Exception as e:
        raise ParseError(f"Failed to extract VMess configuration keys: {e}") from e

def _parse_vless(link: str) -> dict:
    """Parses a VLESS configuration link.

    Args:
        link (str): The VLESS configuration link.

    Returns:
        dict: The parsed outbound configuration.

    Raises:
        ParseError: If the URL or query parameters are invalid.
    """
    try:
        parsed = urllib.parse.urlparse(link)
        if not parsed.hostname or not parsed.port or not parsed.username:
            raise ParseError("Invalid VLESS link structure.")
        params = urllib.parse.parse_qs(parsed.query)
        def get_p(key, default=""):
            return params.get(key, [default])[0]
        outbound = {
            "protocol": "vless",
            "settings": {
                "vnext": [{
                    "address": parsed.hostname,
                    "port": int(parsed.port),
                    "users": [{
                        "id": parsed.username,
                        "encryption": "none",
                        "level": 0
                    }]
                }]
            },
            "streamSettings": {
                "network": get_p("type", "tcp"),
                "security": get_p("security", "none")
            }
        }
        net = get_p("type", "tcp")
        security = get_p("security", "none")
        if net == "ws":
            outbound["streamSettings"]["wsSettings"] = {
                "path": get_p("path", "/"),
                "headers": {"Host": get_p("host", "")}
            }
        elif net == "grpc":
            outbound["streamSettings"]["grpcSettings"] = {
                "serviceName": get_p("serviceName", "")
            }
        elif net == "xhttp":
            outbound["streamSettings"]["xhttpSettings"] = {
                "path": get_p("path", "/"),
                "host": get_p("host", ""),
                "mode": get_p("mode", "stream-one")
            }
        if security in ["tls", "reality"]:
            tls_settings = {
                "serverName": get_p("sni", ""),
                "fingerprint": get_p("fp", "chrome")
            }
            if security == "reality":
                tls_settings["publicKey"] = get_p("pbk", "")
                tls_settings["shortId"] = get_p("sid", "")
                outbound["streamSettings"]["realitySettings"] = tls_settings
            else:
                outbound["streamSettings"]["tlsSettings"] = tls_settings
        return outbound
    except ParseError:
        raise
    except Exception as e:
        raise ParseError(f"Failed to parse VLESS configuration: {e}") from e

def _parse_trojan(link: str) -> dict:
    """Parses a Trojan configuration link.

    Args:
        link (str): The Trojan configuration link.

    Returns:
        dict: The parsed outbound configuration.

    Raises:
        ParseError: If the URL or parameters are invalid.
    """
    try:
        parsed = urllib.parse.urlparse(link)
        if not parsed.hostname or not parsed.port or not parsed.username:
            raise ParseError("Invalid Trojan link structure.")
        params = urllib.parse.parse_qs(parsed.query)
        def get_p(key, default=""):
            return params.get(key, [default])[0]
        outbound = {
            "protocol": "trojan",
            "settings": {
                "servers": [{
                    "address": parsed.hostname,
                    "port": int(parsed.port),
                    "password": parsed.username
                }]
            },
            "streamSettings": {
                "network": get_p("type", "tcp"),
                "security": get_p("security", "none")
            }
        }
        net = get_p("type", "tcp")
        security = get_p("security", "none")
        if net == "ws":
            outbound["streamSettings"]["wsSettings"] = {
                "path": get_p("path", "/"),
                "headers": {"Host": get_p("host", "")}
            }
        elif net == "grpc":
            outbound["streamSettings"]["grpcSettings"] = {
                "serviceName": get_p("serviceName", "")
            }
        elif net == "xhttp":
            outbound["streamSettings"]["xhttpSettings"] = {
                "path": get_p("path", "/"),
                "host": get_p("host", ""),
                "mode": get_p("mode", "stream-one")
            }
        if security == "tls":
            outbound["streamSettings"]["tlsSettings"] = {
                "serverName": get_p("sni", ""),
                "fingerprint": get_p("fp", "chrome")
            }
        return outbound
    except ParseError:
        raise
    except Exception as e:
        raise ParseError(f"Failed to parse Trojan configuration: {e}") from e

def generate_full_config(inbound_port: int, outbound_config: dict) -> dict:
    """Generates the full Xray configuration JSON dictionary.

    Args:
        inbound_port (int): Port for the local SOCKS5 proxy to listen on.
        outbound_config (dict): The outbound server configuration.

    Returns:
        dict: The full Xray configuration.
    """
    return {
        "log": {"loglevel": "error"},
        "inbounds": [{
            "port": inbound_port,
            "listen": "127.0.0.1",
            "protocol": "socks",
            "settings": {"auth": "noauth", "udp": True},
            "tag": "socks-in"
        }],
        "outbounds": [outbound_config]
    }