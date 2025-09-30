"""
Helper functions for LabMonitor agent.
"""

import os
import sys
import platform
import subprocess
import socket
import uuid
import re
import json
import shutil
import hashlib
from typing import Optional, Dict, List, Tuple, Union, Any, Callable
from pathlib import Path

# Platform detection
IS_WINDOWS = platform.system() == 'Windows'
IS_LINUX = platform.system() == 'Linux'
IS_MAC = platform.system() == 'Darwin'
IS_ROOT = os.geteuid() == 0 if not IS_WINDOWS else False

def is_running_as_root() -> bool:
    """Check if the script is running as root/administrator."""
    return IS_ROOT

def get_platform_info() -> Dict[str, Any]:
    """Get detailed platform information."""
    return {
        'system': platform.system(),
        'node': platform.node(),
        'release': platform.release(),
        'version': platform.version(),
        'machine': platform.machine(),
        'processor': platform.processor(),
        'python_version': platform.python_version(),
        'is_windows': IS_WINDOWS,
        'is_linux': IS_LINUX,
        'is_mac': IS_MAC,
        'is_root': IS_ROOT
    }

def run_command(
    command: Union[str, List[str]],
    shell: bool = None,
    cwd: str = None,
    env: Dict[str, str] = None,
    timeout: int = None,
    check: bool = False,
    capture_output: bool = True,
    encoding: str = 'utf-8',
    errors: str = 'replace'
) -> subprocess.CompletedProcess:
    """
    Run a shell command and return the result.
    
    Args:
        command: Command to run (string or list of args).
        shell: Whether to use shell. If None, auto-detect based on command type.
        cwd: Working directory for the command.
        env: Environment variables to use.
        timeout: Command timeout in seconds.
        check: If True, raise CalledProcessError on non-zero exit code.
        capture_output: If True, capture stdout and stderr.
        encoding: Encoding for command output.
        errors: How to handle encoding errors.
        
    Returns:
        subprocess.CompletedProcess: Result of the command execution.
    """
    if shell is None:
        shell = isinstance(command, str)
    
    try:
        result = subprocess.run(
            command,
            shell=shell,
            cwd=cwd,
            env=env,
            timeout=timeout,
            check=check,
            capture_output=capture_output,
            encoding=encoding,
            errors=errors
        )
        return result
    except subprocess.CalledProcessError as e:
        print(f"Command failed with exit code {e.returncode}: {e}")
        if e.output:
            print(f"Output: {e.output}")
        if e.stderr:
            print(f"Error: {e.stderr}")
        raise
    except subprocess.TimeoutExpired as e:
        print(f"Command timed out after {timeout} seconds: {e}")
        raise
    except Exception as e:
        print(f"Error running command: {e}")
        raise

def parse_size(size_str: str) -> int:
    """
    Parse a human-readable file size string to bytes.
    
    Examples:
        >>> parse_size('1KB')
        1024
        >>> parse_size('1.5MB')
        1572864
    """
    size_str = size_str.upper().strip()
    if not size_str:
        return 0
    
    # Extract number and unit
    match = re.match(r'^([\d.]+)\s*([KMGTP]?B?)?$', size_str)
    if not match:
        raise ValueError(f"Invalid size format: {size_str}")
    
    num = float(match.group(1))
    unit = match.group(2) or 'B'
    
    # Convert to bytes
    units = {
        'B': 1,
        'KB': 1024,
        'MB': 1024 ** 2,
        'GB': 1024 ** 3,
        'TB': 1024 ** 4,
        'PB': 1024 ** 5,
        'K': 1024,
        'M': 1024 ** 2,
        'G': 1024 ** 3,
        'T': 1024 ** 4,
        'P': 1024 ** 5
    }
    
    if unit not in units:
        raise ValueError(f"Unknown unit: {unit}")
    
    return int(num * units[unit])

def format_bytes(size_bytes: int, precision: int = 2) -> str:
    """
    Format bytes to a human-readable string.
    
    Args:
        size_bytes: Size in bytes.
        precision: Number of decimal places to round to.
        
    Returns:
        str: Formatted size string with unit.
    """
    if size_bytes == 0:
        return '0B'
    
    units = ['B', 'KB', 'MB', 'GB', 'TB', 'PB', 'EB', 'ZB', 'YB']
    unit_idx = 0
    size = float(size_bytes)
    
    while size >= 1024 and unit_idx < len(units) - 1:
        size /= 1024
        unit_idx += 1
    
    return f"{size:.{precision}f}{units[unit_idx]}"

def get_mac_address(interface: str = None) -> Optional[str]:
    """
    Get the MAC address of a network interface.
    
    Args:
        interface: Network interface name. If None, use the default gateway interface.
        
    Returns:
        str: MAC address in format 'XX:XX:XX:XX:XX:XX' or None if not found.
    """
    try:
        if IS_WINDOWS:
            return _get_mac_address_windows(interface)
        elif IS_LINUX or IS_MAC:
            return _get_mac_address_unix(interface)
        else:
            return None
    except Exception as e:
        print(f"Error getting MAC address: {e}")
        return None

def _get_mac_address_windows(interface: str = None) -> Optional[str]:
    """Get MAC address on Windows."""
    import ctypes
    import ctypes.wintypes
    
    class MIB_IFROW(ctypes.Structure):
        _fields_ = [
            ('Name', ctypes.wintypes.WCHAR * 256),
            ('Index', ctypes.wintypes.DWORD),
            ('Type', ctypes.wintypes.DWORD),
            ('Mtu', ctypes.wintypes.DWORD),
            ('Speed', ctypes.wintypes.DWORD),
            ('PhysAddrLen', ctypes.wintypes.DWORD),
            ('PhysAddr', ctypes.c_ubyte * 8),
            ('AdminStatus', ctypes.wintypes.DWORD),
            ('OperStatus', ctypes.wintypes.DWORD),
            ('LastChange', ctypes.wintypes.DWORD),
            ('InOctets', ctypes.wintypes.DWORD),
            ('InUcastPkts', ctypes.wintypes.DWORD),
            ('InNUcastPkts', ctypes.wintypes.DWORD),
            ('InDiscards', ctypes.wintypes.DWORD),
            ('InErrors', ctypes.wintypes.DWORD),
            ('InUnknownProtos', ctypes.wintypes.DWORD),
            ('OutOctets', ctypes.wintypes.DWORD),
            ('OutUcastPkts', ctypes.wintypes.DWORD),
            ('OutNUcastPkts', ctypes.wintypes.DWORD),
            ('OutDiscards', ctypes.wintypes.DWORD),
            ('OutErrors', ctypes.wintypes.DWORD),
            ('OutQLen', ctypes.wintypes.DWORD),
            ('DescrLen', ctypes.wintypes.DWORD),
            ('Descr', ctypes.c_ubyte * 1)
        ]
    
    # Get interface index
    if interface is None:
        # Use the default route interface
        try:
            # This is a simple way to get the default interface on Windows
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            
            # Now find the interface with this IP
            for iface in socket.if_nameindex():
                try:
                    iface_ip = socket.inet_ntoa(
                        socket.inet_aton(socket.inet_ntoa(
                            socket.inet_pton(socket.AF_INET, local_ip)
                        ))
                    )
                    if iface_ip == local_ip:
                        interface = iface[1]
                        break
                except:
                    continue
        except:
            pass
    
    if interface is None:
        return None
    
    # Get interface index from name
    if_index = socket.if_nametoindex(interface)
    
    # Call GetIfEntry to get the MAC address
    mib = MIB_IFROW()
    mib.Index = if_index
    
    # Load the IP helper library
    iphlpapi = ctypes.WinDLL('iphlpapi')
    
    # Call GetIfEntry
    if iphlpapi.GetIfEntry(ctypes.byref(mib)) != 0:
        return None
    
    # Format the MAC address
    mac_bytes = bytes(mib.PhysAddr[:mib.PhysAddrLen])
    return ':'.join(f"{b:02X}" for b in mac_bytes)

def _get_mac_address_unix(interface: str = None) -> Optional[str]:
    """Get MAC address on Unix-like systems."""
    import fcntl
    import struct
    
    if interface is None:
        # Get the default route interface
        try:
            with open("/proc/net/route") as f:
                for line in f:
                    fields = line.strip().split()
                    if len(fields) >= 2 and fields[1] == '00000000':
                        interface = fields[0]
                        break
        except:
            pass
    
    if interface is None:
        return None
    
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        info = fcntl.ioctl(
            s.fileno(),
            0x8927,  # SIOCGIFHWADDR
            struct.pack('256s', interface[:15].encode('utf-8'))
        )
        return ':'.join(f"{b:02x}" for b in info[18:24])
    except:
        return None

def get_local_ip() -> Optional[str]:
    """
    Get the local IP address of the machine.
    
    Returns:
        str: Local IP address or None if not found.
    """
    try:
        # Try to connect to Google's DNS server to get the local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except:
        try:
            # Fallback to gethostbyname
            return socket.gethostbyname(socket.gethostname())
        except:
            return None

def is_port_open(host: str, port: int, timeout: float = 1.0) -> bool:
    """
    Check if a TCP port is open on a remote host.
    
    Args:
        host: Hostname or IP address.
        port: Port number.
        timeout: Connection timeout in seconds.
        
    Returns:
        bool: True if the port is open, False otherwise.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            return s.connect_ex((host, port)) == 0
    except:
        return False

def is_process_running(process_name: str) -> bool:
    """
    Check if a process is running.
    
    Args:
        process_name: Name of the process to check.
        
    Returns:
        bool: True if the process is running, False otherwise.
    """
    try:
        if IS_WINDOWS:
            # On Windows, process names end with .exe
            if not process_name.lower().endswith('.exe'):
                process_name += '.exe'
            
            # Use tasklist to check for the process
            output = subprocess.check_output(['tasklist'], text=True, stderr=subprocess.PIPE)
            return process_name.lower() in output.lower()
        else:
            # On Unix-like systems, use ps
            output = subprocess.check_output(['ps', 'aux'], text=True, stderr=subprocess.PIPE)
            return process_name.lower() in output.lower()
    except:
        return False
