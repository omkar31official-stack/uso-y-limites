"""Detect session and weekly window resets from consecutive usage snapshots."""

from .models import UsageSnapshot, WindowUsage


MIN_RESET_ADVANCE_SECONDS = 3600
WINDOW_LABELS = {
    "session": {"5 horas", "Ventana principal"},
    "weekly": {"7 días", "Ventana secundaria"},
}


def window_for(snapshot, reset_type):
    """Find a known reset window by its provider-independent label."""
    if snapshot is None or reset_type not in WINDOW_LABELS:
        return None
    expected = WINDOW_LABELS[reset_type]
    return next((window for window in snapshot.windows
                 if window.label.rsplit(" · ", 1)[-1] in expected), None)


def detect(provider, previous, current):
    """Return reset types confirmed by a newer snapshot for the same provider."""
    if provider not in {"claude", "codex"} or previous is None or current is None:
        return []

    detected = []
    for reset_type in ("session", "weekly"):
        old_window = window_for(previous, reset_type)
        new_window = window_for(current, reset_type)
        if old_window is None or new_window is None:
            continue
        if old_window.resets_at is None or new_window.resets_at is None:
            continue
        if (new_window.resets_at - old_window.resets_at >= MIN_RESET_ADVANCE_SECONDS
                and new_window.used_percent < old_window.used_percent):
            detected.append(reset_type)

    return ["weekly"] if "weekly" in detected else detected
