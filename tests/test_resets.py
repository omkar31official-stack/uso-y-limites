import unittest

from usage_monitor.models import UsageSnapshot, WindowUsage
from usage_monitor.resets import detect


class ResetDetectionTests(unittest.TestCase):
    def snapshot(self, session_used=70, session_reset=5000, weekly_used=55, weekly_reset=50000):
        return UsageSnapshot((
            WindowUsage("5 horas", session_used, session_reset),
            WindowUsage("7 días", weekly_used, weekly_reset),
        ), 1000, "test")

    def test_detects_session_reset(self):
        previous = self.snapshot(session_used=80, session_reset=5000)
        current = self.snapshot(session_used=0, session_reset=8600)

        self.assertEqual(detect("claude", previous, current), ["session"])

    def test_detects_weekly_reset(self):
        previous = self.snapshot(weekly_used=80, weekly_reset=50000)
        current = self.snapshot(weekly_used=0, weekly_reset=53600)

        self.assertEqual(detect("codex", previous, current), ["weekly"])

    def test_detects_codex_reset_when_window_duration_is_missing(self):
        previous = UsageSnapshot((WindowUsage("Plan · Ventana principal", 80, 5000),),
                                 1000, "test")
        current = UsageSnapshot((WindowUsage("Plan · Ventana principal", 0, 8600),),
                                2000, "test")

        self.assertEqual(detect("codex", previous, current), ["session"])

    def test_weekly_reset_takes_precedence_when_both_windows_reset(self):
        previous = self.snapshot(session_used=80, session_reset=5000,
                                 weekly_used=75, weekly_reset=50000)
        current = self.snapshot(session_used=0, session_reset=8600,
                                weekly_used=0, weekly_reset=53600)

        self.assertEqual(detect("claude", previous, current), ["weekly"])

    def test_percentage_increase_is_not_a_reset(self):
        previous = self.snapshot(session_used=20, session_reset=5000)
        current = self.snapshot(session_used=25, session_reset=8600)

        self.assertEqual(detect("claude", previous, current), [])

    def test_reset_time_must_advance_at_least_one_hour(self):
        previous = self.snapshot(session_used=80, session_reset=5000)
        current = self.snapshot(session_used=0, session_reset=8599)

        self.assertEqual(detect("claude", previous, current), [])

    def test_missing_snapshots_windows_or_reset_times_are_ignored(self):
        previous = self.snapshot(session_reset=None)
        current = self.snapshot(session_used=0, session_reset=9000)
        no_weekly = UsageSnapshot((WindowUsage("5 horas", 80, 5000),), 1000, "test")

        self.assertEqual(detect("claude", None, current), [])
        self.assertEqual(detect("claude", previous, current), [])
        self.assertEqual(detect("claude", no_weekly, no_weekly), [])


if __name__ == "__main__":
    unittest.main()
