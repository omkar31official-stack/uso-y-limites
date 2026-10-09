import random
import unittest

from usage_monitor import effects, render


class EffectsTests(unittest.TestCase):
    def test_same_seed_gives_identical_frames(self):
        for kind in ("popcorn", "confetti"):
            first = effects.create(kind, "claude", 4, random.Random(3), previous=87)
            second = effects.create(kind, "claude", 4, random.Random(3), previous=87)
            for t in (0, 200, 600, 1200):
                self.assertEqual(effects.frame(first, t), effects.frame(second, t))

    def test_particles_appear_after_the_swell_and_are_gone_at_the_end(self):
        for kind in ("popcorn", "confetti"):
            effect = effects.create(kind, "codex", 10, random.Random(1), previous=95)
            self.assertEqual(effects.frame(effect, 0)[1], [])
            self.assertGreater(len(effects.frame(effect, effects.SWELL_MS + 20)[1]), 0)
            self.assertEqual(effects.frame(effect, effect.duration)[1], [])

    def test_ring_swells_with_old_value_hides_and_returns_to_new_value(self):
        effect = effects.create("popcorn", "claude", 4, random.Random(5), previous=87)
        swelling, _ = effects.frame(effect, effects.SWELL_MS - 10)
        self.assertGreater(swelling.scale, 1.2)
        self.assertEqual(swelling.percent, 87)
        hidden, _ = effects.frame(effect, effects.SWELL_MS + 10)
        self.assertFalse(hidden.visible)
        final, _ = effects.frame(effect, effect.duration)
        self.assertTrue(final.visible)
        self.assertAlmostEqual(final.scale, 1.0)
        self.assertAlmostEqual(final.percent, 4)

    def test_confetti_is_bigger_and_longer_than_popcorn(self):
        popcorn = effects.create("popcorn", "claude", 0, random.Random(2))
        confetti = effects.create("confetti", "claude", 0, random.Random(2))
        self.assertGreater(len(confetti.sparks), len(popcorn.sparks))
        self.assertGreater(confetti.duration, popcorn.duration)
        self.assertTrue(all(spark.rect for spark in confetti.sparks))

    def test_unknown_kind_is_rejected(self):
        with self.assertRaises(ValueError):
            effects.create("fireworks", "claude", 0, random.Random(0))

    def test_particle_layer_is_transparent_except_particles(self):
        particle = effects.Particle(0, 0, 3, "#F0997B", 1.0, 0.0, False)
        layer = effects.draw_particles([particle], (60, 60), (30, 30), 1.25)
        self.assertEqual(layer.mode, "RGBA")
        self.assertEqual(layer.getpixel((0, 0))[3], 0)
        self.assertGreater(layer.getpixel((30, 30))[3], 200)


class RingOverrideTests(unittest.TestCase):
    def setUp(self):
        self.providers = [render.Provider("claude", 80, (), ""), render.Provider("codex", 30, (), "")]

    def test_hidden_ring_leaves_only_the_other_one(self):
        hidden = render.content(self.providers, True, ring=render.RingOverride("claude", 0, False, 0))
        top_x, top_y = render.ring_center(0, 2, True)
        bottom_x, bottom_y = render.ring_center(1, 2, True)
        # The claude ring track (17 px above its centre) is gone; the codex one remains.
        self.assertEqual(hidden.getpixel((round(top_x), round(top_y - 17)))[3], 0)
        self.assertGreater(hidden.getpixel((round(bottom_x), round(bottom_y - 17)))[3], 0)

    def test_scaled_ring_reaches_further_than_normal(self):
        normal = render.content(self.providers, True)
        bigger = render.content(self.providers, True, ring=render.RingOverride("claude", 1.3, True, 80))
        cx, cy = render.ring_center(0, 2, True)
        point = (round(cx), round(cy - 21))  # outside the normal ring, inside the swollen one
        self.assertEqual(normal.getpixel(point)[3], 0)
        self.assertGreater(bigger.getpixel(point)[3], 0)

    def test_ring_centres_match_the_layout(self):
        self.assertEqual(render.ring_center(0, 1, False), (28, 28))
        self.assertEqual(render.ring_center(0, 2, False), (38, 28))
        self.assertEqual(render.ring_center(1, 2, True), (28, 86))


if __name__ == "__main__":
    unittest.main()
