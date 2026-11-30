"""Entry point for the installed widget (pipx's GUI launcher and the .exe): no console window."""

import sys


def main():
    from .ui import run
    try:
        run()
    except Exception:
        import tkinter as tk
        from tkinter import messagebox
        from .i18n import _
        fallback = tk.Tk()
        fallback.withdraw()
        messagebox.showerror(_("Uso y límites"), _(
            "No se pudo iniciar la aplicación. Ejecuta python -m usage_monitor desde la carpeta del proyecto para diagnosticar el error."))
        fallback.destroy()
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
