"""Context listener - detects active app and time of day."""

import datetime
import psutil

try:
    import win32gui
    import win32process
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False


def get_active_window_info():
    """Get the title and process name of the active foreground window."""
    if not WIN32_AVAILABLE:
        return None, None
    try:
        hwnd = win32gui.GetForegroundWindow()
        if not hwnd:
            return None, None
        title = win32gui.GetWindowText(hwnd)
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        try:
            proc = psutil.Process(pid)
            exe = proc.name().lower()
        except Exception:
            exe = ""
        return title.lower(), exe
    except Exception:
        return None, None


def get_context():
    """Return a context string based on current state."""
    now = datetime.datetime.now()
    hour = now.hour

    title, exe = get_active_window_info()

    # Time-based context
    if 0 <= hour < 6:
        time_context = "late_night"
    elif 6 <= hour < 11:
        time_context = "morning"
    elif 11 <= hour < 17:
        time_context = "afternoon"
    else:
        time_context = "evening"

    # App-based context (overrides time if detected)
    if exe or title:
        coding_apps = {"code.exe", "pycharm64.exe", "idea64.exe", "notepad++.exe",
                       "sublime_text.exe", "atom.exe", "vim.exe", "nvim.exe", "cursor.exe"}
        browser_apps = {"chrome.exe", "firefox.exe", "msedge.exe", "brave.exe", "opera.exe"}

        if exe in coding_apps or any(k in (title or "") for k in ["visual studio", "pycharm", "cursor", "code -"]):
            return "coding"
        if exe in browser_apps:
            return "browser"

    # Late night always wins if no app context
    if time_context == "late_night":
        return "late_night"
    if time_context == "morning":
        return "morning"

    return None  # No specific context


def is_fullscreen():
    """Check if the foreground window is fullscreen (gaming/presentation)."""
    if not WIN32_AVAILABLE:
        return False
    try:
        import ctypes
        hwnd = win32gui.GetForegroundWindow()
        if not hwnd:
            return False
        rect = win32gui.GetWindowRect(hwnd)
        # Get screen dimensions
        user32 = ctypes.windll.user32
        screen_w = user32.GetSystemMetrics(0)
        screen_h = user32.GetSystemMetrics(1)
        win_w = rect[2] - rect[0]
        win_h = rect[3] - rect[1]
        return win_w >= screen_w and win_h >= screen_h
    except Exception:
        return False


def is_user_idle(threshold_minutes=5):
    """Detect if user has been idle."""
    if not WIN32_AVAILABLE:
        return False
    try:
        import ctypes
        class LASTINPUTINFO(ctypes.Structure):
            _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]
        lii = LASTINPUTINFO()
        lii.cbSize = ctypes.sizeof(lii)
        ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
        millis = ctypes.windll.kernel32.GetTickCount() - lii.dwTime
        return millis > threshold_minutes * 60 * 1000
    except Exception:
        return False
