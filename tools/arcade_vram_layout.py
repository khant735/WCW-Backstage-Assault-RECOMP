"""Plan 256x256 textures for additional wrestlers ONLY in the second VRAM MiB.

Offline model, not a runtime GPU patch. Coordinates are 16-bit VRAM words.
Original wrestlers 1 and 2, framebuffers and original assets remain untouched.
"""
import argparse
from dataclasses import dataclass

PAGE = 256
BANK_Y = 512
BANK_W = 1024
BANK_H = 512


@dataclass(frozen=True)
class Page:
    wrestler: int
    x: int
    y: int
    width_words: int
    tpage: int


@dataclass(frozen=True)
class Palette:
    wrestler: int
    index: int
    x: int
    y: int
    width_words: int
    clut: int


def plan(depth, wrestlers, palettes_per_wrestler=None):
    """One full 256x256 page per extra wrestler; CLUTs in unused upper-bank cells."""
    if depth not in (4, 8, 16):
        raise ValueError("texture depth must be 4, 8 or 16")
    if wrestlers <= 0:
        raise ValueError("additional wrestler count must be positive")
    if palettes_per_wrestler is None:
        palettes_per_wrestler = 0 if depth == 16 else 1
    if palettes_per_wrestler < 0 or (depth == 16 and palettes_per_wrestler):
        raise ValueError("invalid palette count for selected depth")
    page_words = PAGE * depth // 16
    across = BANK_W // page_words
    capacity = across * (BANK_H // PAGE)
    if wrestlers > capacity:
        raise ValueError("additional wrestler textures exceed the second VRAM bank")
    pages = []
    for slot in range(wrestlers):
        x = slot % across * page_words
        y = BANK_Y + slot // across * PAGE
        tpage = x // 64 | ((y // PAGE & 1) << 4) | ((y // 512) << 11)
        tpage |= {4: 0, 8: 1, 16: 2}[depth] << 7
        pages.append(Page(slot + 3, x, y, page_words, tpage))
    palettes = []
    if palettes_per_wrestler:
        clut_words = 1 << depth
        needed = wrestlers * palettes_per_wrestler
        # Scan the free right-hand region of each 256-row band. CLUTs start
        # at 16-word boundaries and must be contiguous within a single line.
        for band in range(BANK_H // PAGE):
            occupied = min(across, max(0, wrestlers - band * across))
            first_x = occupied * page_words
            for y in range(BANK_Y + band * PAGE, BANK_Y + (band + 1) * PAGE):
                for x in range(first_x, BANK_W - clut_words + 1, clut_words):
                    i = len(palettes)
                    if i == needed:
                        return pages, palettes
                    palettes.append(Palette(3 + i // palettes_per_wrestler,
                                            i % palettes_per_wrestler,
                                            x, y, clut_words, (y << 6) | (x // 16)))
        if len(palettes) != needed:
            raise ValueError("insufficient upper-bank CLUT space; lower the wrestler count")
    return pages, palettes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--depth', type=int, choices=(4, 8, 16), default=8)
    parser.add_argument('--wrestlers', type=int, default=2, help='additional wrestlers, excluding original two')
    parser.add_argument('--palettes', type=int, default=None, help='CLUTs per extra wrestler (default 1 indexed, 0 direct); 0 is texture-only capacity')
    args = parser.parse_args()
    try:
        pages, palettes = plan(args.depth, args.wrestlers, args.palettes)
    except ValueError as exc:
        parser.error(str(exc))
    used = sum(p.width_words * PAGE * 2 for p in pages) + sum(p.width_words * 2 for p in palettes)
    print(f'Additional wrestlers: {len(pages)}; total including original pair: {len(pages)+2}')
    print(f'Used: {used} bytes; remaining in dedicated wrestler bank: {1048576-used} bytes')
    print('wrestler,vram_x_word,vram_y,page_width_words,tpage')
    for p in pages:
        print(f'{p.wrestler},{p.x},{p.y},{p.width_words},0x{p.tpage:04x}')
    print('wrestler,palette_index,vram_x_word,vram_y,width_words,clut')
    for p in palettes:
        print(f'{p.wrestler},{p.index},{p.x},{p.y},{p.width_words},0x{p.clut:04x}')


if __name__ == '__main__':
    main()
