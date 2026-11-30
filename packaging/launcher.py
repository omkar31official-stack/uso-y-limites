"""PyInstaller entry point for the portable .exe."""

from usage_monitor.gui import main


if __name__ == "__main__":
    raise SystemExit(main())
