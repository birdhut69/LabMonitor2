#!/usr/bin/env python3

import os
import sys
import time
import json
import socket
import platform
import threading
import requests
import psutil
import subprocess
from datetime import datetime

# Copy the pretty formatting code from lab_agent.py
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    GREY = '\033[90m'
    WHITE = '\033[97m'
    YELLOW = '\033[33m'
    CYAN = '\033[36m'
    BLUE = '\033[34m'
    GREEN = '\033[32m'
    RED = '\033[31m'
    MAGENTA = '\033[35m'
    BG_GREY = '\033[100m'
    BG_BLUE = '\033[44m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_RED = '\033[41m'
    BG_MAGENTA = '\033[45m'
    BG_CYAN = '\033[46m'
    BG_WHITE = '\033[47m'

ICONS = {
    'info': f"{Colors.OKBLUE}ℹ️{Colors.ENDC}",
    'success': f"{Colors.OKGREEN}✅{Colors.ENDC}",
    'warning': f"{Colors.WARNING}⚠️{Colors.ENDC}",
    'error': f"{Colors.FAIL}❌{Colors.ENDC}",
    'command': f"{Colors.CYAN}💻{Colors.ENDC}",
    'event': f"{Colors.HEADER}🔔{Colors.ENDC}",
    'section': f"{Colors.BOLD}{Colors.OKCYAN}---{Colors.ENDC}",
}

def pretty_log(msg, level='info'):
    icon = ICONS.get(level, '')
    line = f"{icon} [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)

def pretty_section(title):
    print(f"\n{ICONS['section']} {Colors.BOLD}{title}{Colors.ENDC} {ICONS['section']}")

def pretty_table(rows):
    maxlen = max(len(str(k)) for k, _ in rows)
    for k, v in rows:
        print(f"{Colors.BOLD}{str(k).ljust(maxlen)}{Colors.ENDC}: {v}")

def get_hostname():
    return platform.node()

def get_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return '127.0.0.1'

def get_os():
    return platform.system().lower()

def print_test_info():
    pretty_section("LabMonitor Agent Diagnostics")
    pretty_table([
        ("Hostname", get_hostname()),
        ("IP", get_ip()),
        ("OS", get_os()),
        ("CPU", f"{psutil.cpu_percent()}%"),
        ("Memory", f"{psutil.virtual_memory().percent}%"),
        ("Processes", len(list(psutil.process_iter()))),
        ("Network", psutil.net_io_counters()),
    ])
    print(f"{ICONS['section']} End Diagnostics {ICONS['section']}\n")

if __name__ == '__main__':
    print("Testing pretty formatting...")
    print_test_info()
    pretty_log("This is a test message", 'info')
    pretty_log("This is a success message", 'success')
    pretty_log("This is a warning message", 'warning')
    pretty_log("This is an error message", 'error')
    pretty_log("This is a command message", 'command')
    pretty_log("This is an event message", 'event') 