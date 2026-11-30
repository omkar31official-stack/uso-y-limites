from pathlib import Path
import sys
import unittest
from unittest import mock

from usage_monitor import autostart
from usage_monitor.storage import default_data_dir


class AutostartTests(unittest.TestCase):
    def test_frozen_exe_starts_itself(self):
        with mock.patch.object(sys, "frozen", True, create=True), \
                mock.patch.object(sys, "executable", r"C:\Apps\UsoYLimites.exe"):
            self.assertEqual(autostart.command(), '"C:\\Apps\\UsoYLimites.exe"')

    def test_source_checkout_uses_launcher(self):
        self.assertIn("app.pyw", autostart.command())

    @unittest.skipIf(autostart.supported(), "only checks the non-Windows guard")
    def test_not_available_outside_windows(self):
        self.assertFalse(autostart.is_enabled())
        with self.assertRaises(OSError):
            autostart.set_enabled(True)


class DataDirTests(unittest.TestCase):
    def test_override(self):
        with mock.patch.dict("os.environ", {"USO_LIMITES_DATA": "/tmp/uso"}):
            self.assertEqual(default_data_dir(), Path("/tmp/uso"))

    def test_source_checkout_keeps_runtime_folder(self):
        with mock.patch.dict("os.environ", {"USO_LIMITES_DATA": ""}):
            self.assertEqual(default_data_dir().name, ".runtime")

    def test_frozen_uses_local_app_data(self):
        with mock.patch.dict("os.environ", {"USO_LIMITES_DATA": "", "LOCALAPPDATA": "/tmp/local"}), \
                mock.patch.object(sys, "frozen", True, create=True):
            self.assertEqual(default_data_dir(), Path("/tmp/local") / "uso-y-limites")


if __name__ == "__main__":
    unittest.main()
