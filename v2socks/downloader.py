"""Downloader module for managing the Xray core executable."""

import os
import platform
import zipfile
import requests
import stat
import subprocess
from pathlib import Path
from .exceptions import DownloadError, V2SocksError
from .utils import get_default_bin_dir

XRAY_DEFAULT_VERSION = "v26.6.27"
GITHUB_RELEASES_URL = "https://api.github.com/repos/XTLS/Xray-core/releases"

def get_platform_info() -> tuple:
    """Detects the operating system and architecture.

    Returns:
        tuple: A tuple containing:
            - os_name (str): Name of the OS ('windows', 'linux', 'macos').
            - arch (str): CPU architecture ('64', 'arm64-v8a', '32').
            - ext (str): Executable extension ('.exe' for Windows, empty otherwise).

    Raises:
        V2SocksError: If the operating system is unsupported.
    """
    system = platform.system().lower()
    machine = platform.machine().lower()
    if system == "windows":
        os_name = "windows"
        ext = ".exe"
    elif system == "linux":
        os_name = "linux"
        ext = ""
    elif system == "darwin":
        os_name = "macos"
        ext = ""
    else:
        raise V2SocksError(f"Unsupported operating system: {system}")
    if "64" in machine:
        arch = "64"
    elif "arm" in machine or "aarch" in machine:
        arch = "arm64-v8a"
    else:
        arch = "32"
    return os_name, arch, ext

def get_local_version(executable_path: str) -> str:
    """Gets the version string of the local Xray binary.

    Args:
        executable_path (str): The absolute path to the Xray binary.

    Returns:
        str: The version number (e.g., "1.8.24"), or None if check fails.
    """
    if not os.path.exists(executable_path):
        return None
    try:
        output = subprocess.check_output(
            [executable_path, "version"],
            stderr=subprocess.DEVNULL
        ).decode("utf-8")
        for line in output.splitlines():
            if "xray" in line.lower() or "version" in line.lower() or line.strip().startswith("Xray"):
                parts = line.split()
                for part in parts:
                    if part and part[0].isdigit():
                        return part
    except Exception:
        pass
    return None

def check_updates() -> dict:
    """Queries the GitHub API to check for available Xray core updates.

    Returns:
        dict: A dictionary containing update information:
            - has_update (bool): True if a newer version is available.
            - latest_version (str): The latest tag name from GitHub.
            - local_version (str): The currently installed local version.

    Raises:
        DownloadError: If querying the GitHub releases API fails.
    """
    os_name, arch, ext = get_platform_info()
    bin_dir = get_default_bin_dir()
    executable_path = bin_dir / f"xray{ext}"
    local_ver = get_local_version(str(executable_path))
    url = f"{GITHUB_RELEASES_URL}/latest"
    headers = {"User-Agent": "v2socks-library"}
    try:
        response = requests.get(url, headers=headers, timeout=1.5)
        response.raise_for_status()
        data = response.json()
        latest_ver = data.get("tag_name", "")
        if not latest_ver:
            raise DownloadError("Latest tag name not found in API response.")
        clean_latest = latest_ver.lstrip("v")
        clean_local = local_ver.lstrip("v") if local_ver else None
        has_update = False
        if clean_local:
            try:
                has_update = [int(x) for x in clean_latest.split(".")] > [int(x) for x in clean_local.split(".")]
            except ValueError:
                has_update = clean_latest != clean_local
        else:
            has_update = True
        return {
            "has_update": has_update,
            "latest_version": latest_ver,
            "local_version": local_ver
        }
    except Exception as e:
        raise DownloadError(f"Failed to query GitHub for Xray updates: {e}") from e

def download_xray(version: str = XRAY_DEFAULT_VERSION) -> str:
    """Downloads and extracts Xray core to the default binary directory.

    Args:
        version (str): The target version of Xray core (e.g., 'v1.8.24').

    Returns:
        str: The path to the downloaded executable.

    Raises:
        DownloadError: If downloading or extracting the ZIP file fails.
    """
    os_name, arch, ext = get_platform_info()
    bin_dir = get_default_bin_dir()
    bin_dir.mkdir(parents=True, exist_ok=True)
    executable_path = bin_dir / f"xray{ext}"
    if executable_path.exists():
        return str(executable_path)
    print(f"[v2socks] Xray core not found. Preparing to download version {version}...")
    if not version.startswith("v"):
        version = f"v{version}"
    zip_name = f"Xray-{os_name}-{arch}.zip"
    url = f"https://github.com/XTLS/Xray-core/releases/download/{version}/{zip_name}"
    print(f"[v2socks] Downloading Xray core ({version}) for {os_name}-{arch}...")
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        zip_path = bin_dir / zip_name
        with open(zip_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print("[v2socks] Extracting package files...")
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(bin_dir)
        os.remove(zip_path)
        if os_name != "windows":
            st = os.stat(executable_path)
            os.chmod(executable_path, st.st_mode | stat.S_IEXEC)
        print(f"[v2socks] Xray core successfully installed at: {executable_path}")
        return str(executable_path)
    except Exception as e:
        raise DownloadError(f"Failed to download Xray core {version}: {e}") from e

def update_core(version: str = None) -> str:
    """Updates or installs the local Xray core binary to a specific version.

    Args:
        version (str): The target version tag. If None, it queries GitHub for the latest version.

    Returns:
        str: The path to the downloaded executable.

    Raises:
        DownloadError: If query, download or extraction fails.
    """
    if not version:
        info = check_updates()
        version = info["latest_version"]
    os_name, arch, ext = get_platform_info()
    bin_dir = get_default_bin_dir()
    executable_path = bin_dir / f"xray{ext}"
    if executable_path.exists():
        try:
            os.remove(executable_path)
        except Exception:
            pass
    return download_xray(version)