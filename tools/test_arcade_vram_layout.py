import unittest
from arcade_vram_layout import plan


class LayoutTests(unittest.TestCase):
    def check_layout(self, depth, count, palettes):
        pages, cluts = plan(depth, count, palettes)
        self.assertEqual(len(pages), count)
        self.assertEqual(len(cluts), count * palettes)
        self.assertEqual([p.wrestler for p in pages], list(range(3, count + 3)))
        # Track 16-word CLUT-sized cells for every row.
        cells = set()
        for p in pages:
            self.assertEqual(p.x, (p.tpage & 15) * 64)
            self.assertEqual(p.y, (((p.tpage >> 4) & 1) + 2 * ((p.tpage >> 11) & 1)) * 256)
            self.assertLessEqual(p.x + p.width_words, 1024)
            self.assertGreaterEqual(p.y, 512)
            self.assertLessEqual(p.y + 256, 1024)
            for y in range(p.y, p.y + 256):
                for x in range(p.x, p.x + p.width_words, 16):
                    self.assertNotIn((x, y), cells)
                    cells.add((x, y))
        for c in cluts:
            self.assertGreaterEqual(c.y, 512)
            self.assertLess(c.y, 1024)
            self.assertLessEqual(c.x + c.width_words, 1024)
            self.assertEqual(c.x, (c.clut & 63) * 16)
            self.assertEqual(c.y, c.clut >> 6)
            self.assertIn(c.wrestler, range(3, count + 3))
            for x in range(c.x, c.x + c.width_words, 16):
                self.assertNotIn((x, c.y), cells)
                cells.add((x, c.y))
        return pages, cluts

    def test_texture_only_capacity(self):
        for depth, count in ((4, 32), (8, 16), (16, 8)):
            with self.subTest(depth=depth):
                pages, _ = self.check_layout(depth, count, 0)
                self.assertEqual(sum(p.width_words * 256 * 2 for p in pages), 1048576)
                with self.assertRaises(ValueError):
                    plan(depth, count + 1, 0)

    def test_separate_palettes(self):
        for depth, count in ((4, 31), (8, 14)):
            self.check_layout(depth, count, 1)
            with self.assertRaises(ValueError):
                plan(depth, count + 1, 1)

    def test_two_additional_wrestlers(self):
        pages, cluts = self.check_layout(8, 2, 4)
        self.assertEqual(sum(p.width_words * 512 for p in pages), 131072)
        self.assertEqual(sum(p.width_words * 2 for p in cluts), 4096)

    def test_invalid(self):
        for args in [(24, 2, 1), (8, 0, 1), (8, 2, -1), (16, 2, 1)]:
            with self.assertRaises(ValueError):
                plan(*args)


if __name__ == '__main__':
    unittest.main()
