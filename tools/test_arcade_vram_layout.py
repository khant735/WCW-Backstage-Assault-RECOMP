import unittest
from arcade_vram_layout import plan


class LayoutTests(unittest.TestCase):
    def test_capacity(self):
        for depth, count in ((4, 8), (8, 4), (16, 2)):
            with self.subTest(depth=depth):
                pages = plan(depth, 512, 512, count)
                self.assertEqual(sum(p.width_words * 256 * 2 for p in pages), 1048576)
                cells = set()
                for p in pages:
                    self.assertEqual(p.x, (p.tpage & 15) * 64)
                    self.assertEqual(p.y, (((p.tpage >> 4) & 1) + 2 * ((p.tpage >> 11) & 1)) * 256)
                    self.assertLessEqual(p.x + p.width_words, 1024)
                    self.assertGreaterEqual(p.y, 512)
                    self.assertLessEqual(p.y + 256, 1024)
                    for x in range(p.x, p.x + p.width_words, 64):
                        self.assertNotIn((x, p.y), cells)
                        cells.add((x, p.y))
                with self.assertRaises(ValueError):
                    plan(depth, 512, 512, count + 1)

    def test_two_wrestlers(self):
        pages = plan(8, 512, 512, 2)
        self.assertEqual(len(pages), 8)
        self.assertEqual(sum(p.width_words * 512 for p in pages), 524288)
        for wrestler in (1, 2):
            self.assertEqual({(p.u, p.v) for p in pages if p.wrestler == wrestler},
                             {(0, 0), (256, 0), (0, 256), (256, 256)})

    def test_invalid(self):
        for args in [(24, 512, 512, 2), (8, 257, 512, 2), (8, 512, 512, 0)]:
            with self.assertRaises(ValueError):
                plan(*args)


if __name__ == '__main__':
    unittest.main()
