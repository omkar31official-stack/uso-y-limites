"""Win32 structures shared by every module that calls the same user32 functions.

ctypes stores argtypes on the shared user32 object, so two modules defining their own
MONITORINFO class make each other's GetMonitorInfoW calls fail with ArgumentError.
"""

import ctypes
import ctypes.wintypes


class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.wintypes.LONG), ("top", ctypes.wintypes.LONG),
                ("right", ctypes.wintypes.LONG), ("bottom", ctypes.wintypes.LONG)]


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.wintypes.DWORD), ("rcMonitor", RECT),
                ("rcWork", RECT), ("dwFlags", ctypes.wintypes.DWORD)]


def monitor_info(monitor):
    """Return MONITORINFO for a monitor handle, or None if Windows cannot provide it."""
    user32 = ctypes.windll.user32
    user32.GetMonitorInfoW.restype = ctypes.wintypes.BOOL
    user32.GetMonitorInfoW.argtypes = [ctypes.c_void_p, ctypes.POINTER(MONITORINFO)]
    info = MONITORINFO()
    info.cbSize = ctypes.sizeof(MONITORINFO)
    if not monitor or not user32.GetMonitorInfoW(ctypes.c_void_p(monitor), ctypes.byref(info)):
        return None
    return info


SPI_GETCLIENTAREAANIMATION = 0x1042


def system_animations_enabled():
    """False when the user turned off Windows animation effects (Accessibility settings)."""
    try:
        user32 = ctypes.windll.user32
        user32.SystemParametersInfoW.restype = ctypes.wintypes.BOOL
        user32.SystemParametersInfoW.argtypes = [ctypes.wintypes.UINT, ctypes.wintypes.UINT,
                                                 ctypes.c_void_p, ctypes.wintypes.UINT]
        enabled = ctypes.wintypes.BOOL(True)
        if user32.SystemParametersInfoW(SPI_GETCLIENTAREAANIMATION, 0, ctypes.byref(enabled), 0):
            return bool(enabled.value)
    except (AttributeError, OSError, ctypes.ArgumentError):
        pass
    return True
