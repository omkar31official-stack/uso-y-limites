import ast
import os
from pathlib import Path
import unittest
from unittest import mock

from usage_monitor import i18n


PACKAGE = Path(__file__).resolve().parent.parent / "usage_monitor"


def translated_literals():
    """Every literal passed to _() in the package, so the catalog cannot fall behind the code."""
    found = set()
    for path in PACKAGE.glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "_"
                    and node.args and isinstance(node.args[0], ast.Constant)):
                found.add(node.args[0].value)
    return found


class I18nTests(unittest.TestCase):
    def tearDown(self):
        i18n.set_language("es")

    def test_every_translated_string_has_english(self):
        missing = sorted(text for text in translated_literals() if text not in i18n.EN)
        self.assertEqual(missing, [])

    def test_placeholders_match(self):
        for spanish, english in i18n.EN.items():
            names = lambda text: sorted(part.split("}")[0] for part in text.split("{")[1:])
            self.assertEqual(names(spanish), names(english), spanish)

    def test_english_and_spanish(self):
        i18n.set_language("en")
        self.assertEqual(i18n._("hace {n} min", n=4), "4 min ago")
        self.assertEqual(i18n.weekday(0), "Mon")
        i18n.set_language("es")
        self.assertEqual(i18n._("hace {n} min", n=4), "hace 4 min")
        self.assertEqual(i18n.weekday(0), "lun")

    def test_unknown_text_falls_back_to_spanish(self):
        i18n.set_language("en")
        self.assertEqual(i18n._("Texto sin traducir"), "Texto sin traducir")

    def test_display_label(self):
        i18n.set_language("en")
        self.assertEqual(i18n.display_label("5 horas"), "5 hours")
        self.assertEqual(i18n.display_label("GPT-5 · 7 días"), "GPT-5 · 7 days")
        self.assertEqual(i18n.display_label("Ventana principal"), "Primary window")
        self.assertEqual(i18n.display_label("Sesión"), "Session")
        i18n.set_language("es")
        self.assertEqual(i18n.display_label("GPT-5 · 7 días"), "GPT-5 · 7 días")

    def test_detect_order(self):
        with mock.patch.dict(os.environ, {i18n.ENV_VAR: "en"}):
            self.assertEqual(i18n.detect("es"), "en")
        with mock.patch.dict(os.environ, {i18n.ENV_VAR: ""}):
            self.assertEqual(i18n.detect("es"), "es")
            self.assertEqual(i18n.detect("en"), "en")


if __name__ == "__main__":
    unittest.main()
