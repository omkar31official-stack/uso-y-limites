"""Tests for the local usage monitor."""

import os

# The tests check the Spanish source strings; the English catalog is tested in test_i18n.
os.environ["USO_LIMITES_LANG"] = "es"
