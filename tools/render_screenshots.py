"""Draw the README images with the widget's own renderer and made-up demo data.

No screen capture is involved, so nothing from your desktop, accounts or real usage ends up
in the images. Run from the project folder:

    py -3 tools/render_screenshots.py [en|es]

The images are written to docs/. On Windows they use Segoe UI like the widget; elsewhere the
script falls back to Inter or DejaVu Sans.
"""

from pathlib import Path
import os
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["USO_LIMITES_LANG"] = sys.argv[1] if len(sys.argv) > 1 else "en"

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

from usage_monitor import render  # noqa: E402
from usage_monitor.i18n import _, display_label  # noqa: E402

OUT = ROOT / "docs"
SCALE = 2  # Like a 200 % display, so the images stay sharp on GitHub.
FALLBACK_FONTS = {
    "regular": ["/usr/share/fonts/opentype/inter/Inter-Regular.otf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
    "medium": ["/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
}


def use_available_fonts():
    if (render.FONT_DIR / "segoeui.ttf").exists():
        return
    cache = {}

    def font(size, weight="regular"):
        if (size, weight) not in cache:
            path = next((p for p in FALLBACK_FONTS[weight] if Path(p).exists()), None)
            cache[size, weight] = ImageFont.truetype(path, size) if path else ImageFont.load_default(size)
        return cache[size, weight]

    render.font = font


def demo_providers(now):
    """Invented numbers: a busy afternoon with Claude near its limit."""
    def row(label, percent, resets_in):
        resets_at = now + resets_in
        return render.Row(display_label(label), percent, render.reset_label(resets_at, now),
                          render.countdown(resets_at, now))
    claude = render.Provider("claude", 82, (row(_("Sesión"), 82, 74 * 60), row(_("Semana"), 46, 3 * 86400 + 5 * 3600)),
                             render.age_label(now - 20, now))
    codex = render.Provider("codex", 37, (row("5 horas", 37, 3 * 3600 + 12 * 60), row("7 días", 21, 5 * 86400)),
                            render.age_label(now - 40, now))
    return [claude, codex]


def backdrop(size, top=(39, 46, 66), bottom=(22, 24, 34)):
    """A neutral gradient standing in for the desktop."""
    image = Image.new("RGB", size)
    draw = ImageDraw.Draw(image)
    for y in range(size[1]):
        t = y / max(1, size[1] - 1)
        draw.line((0, y, size[0], y), fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
    return image


def on_backdrop(widget, margin=28 * SCALE):
    canvas = backdrop((widget.width + 2 * margin, widget.height + 2 * margin))
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    mask = widget.getchannel("A").point(lambda a: min(a, 120))
    shadow.paste((0, 0, 0, 255), (margin, margin + 6 * SCALE), mask)
    canvas.paste(shadow.filter(ImageFilter.GaussianBlur(10 * SCALE)), (0, 0),
                 shadow.filter(ImageFilter.GaussianBlur(10 * SCALE)))
    canvas.paste(widget, (margin, margin), widget)
    return canvas


def main():
    use_available_fonts()
    render.SCALE = SCALE
    OUT.mkdir(exist_ok=True)
    now = time.time()
    providers = demo_providers(now)
    suffix = "" if os.environ["USO_LIMITES_LANG"] == "en" else "-es"
    images = {
        f"compact{suffix}.png": render.compact(providers, vertical=False, mode="layered"),
        f"compact-vertical{suffix}.png": render.compact(providers, vertical=True, mode="layered"),
        f"compact-single{suffix}.png": render.compact(providers[:1], vertical=False, mode="layered"),
        f"expanded{suffix}.png": render.expanded(providers, mode="layered"),
    }
    for name, image in images.items():
        on_backdrop(image).save(OUT / name, optimize=True)
        print(OUT / name)


if __name__ == "__main__":
    main()
