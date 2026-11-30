"""Start with Windows through the current user's Run key (no admin rights, no shortcut files)."""

import os
from pathlib import Path
import sys


RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
VALUE_NAME = "UsoYLimites"
ROOT = Path(__file__).resolve().parent.parent


def supported():
    return os.name == "nt"


def command():
    """The command Windows runs at sign-in for this copy of the widget."""
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    python = Path(sys.executable)
    pythonw = python.with_name("pythonw.exe")
    interpreter = pythonw if pythonw.exists() else python
    launcher = ROOT / "app.pyw"
    if launcher.exists():
        return f'"{interpreter}" "{launcher}"'
    return f'"{interpreter}" -m usage_monitor'


def _registry():
    import winreg
    return winreg


def is_enabled():
    if not supported():
        return False
    winreg = _registry()
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            value, _kind = winreg.QueryValueEx(key, VALUE_NAME)
    except OSError:
        return False
    return value == command()


def set_enabled(enabled):
    """Add or remove the Run entry. Raises OSError if Windows refuses."""
    if not supported():
        raise OSError("Start with Windows is only available on Windows.")
    winreg = _registry()
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, VALUE_NAME, 0, winreg.REG_SZ, command())
        else:
            try:
                winreg.DeleteValue(key, VALUE_NAME)
            except FileNotFoundError:
                pass
