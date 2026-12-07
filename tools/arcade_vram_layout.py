"""Plan additional texture pages in the PS1 arcade GPU's second MiB.

This is an offline capacity and address model, not a runtime GPU patch.
Coordinates in VRAM are 16-bit words; atlas coordinates are texels.
Palettes must be allocated separately (e.g. in the original VRAM bank).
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
    u: int
    v: int
    x: int
    y: int
    width_words: int
    tpage: int


def plan(depth, width, height, wrestlers):
    if depth not in (4, 8, 16):
        raise ValueError("texture depth must be 4, 8 or 16")
    if min(width, height, wrestlers) <= 0 or width % PAGE or height % PAGE:
        raise ValueError("positive atlas dimensions must be multiples of 256")
    page_words = PAGE * depth // 16
    across = BANK_W // page_words
    capacity = across * (BANK_H // PAGE)
    per_atlas = (width // PAGE) * (height // PAGE)
    if per_atlas * wrestlers > capacity:
        raise ValueError("atlas pages exceed extra VRAM bank (palette space excluded)")
    pages = []
    for wrestler in range(wrestlers):
        for v in range(0, height, PAGE):
            for u in range(0, width, PAGE):
                slot = len(pages)
                x = slot % across * page_words
                y = BANK_Y + slot // across * PAGE
                # TPage: X in 64-word increments, Y bits 4 and 11,
                # texture depth bits 7-8. Blending bits intentionally zero.
                tpage = x // 64 | ((y // PAGE & 1) << 4) | ((y // 512) << 11)
                tpage |= {4: 0, 8: 1, 16: 2}[depth] << 7
                pages.append(Page(wrestler + 1, u, v, x, y, page_words, tpage))
    return pages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--depth', type=int, choices=(4, 8, 16), default=8)
    parser.add_argument('--width', type=int, default=512)
    parser.add_argument('--height', type=int, default=512)
    parser.add_argument('--wrestlers', type=int, default=2)
    args = parser.parse_args()
    try:
        pages = plan(args.depth, args.width, args.height, args.wrestlers)
    except ValueError as exc:
        parser.error(str(exc))
    used = len(pages) * PAGE * pages[0].width_words * 2
    print(f'Used: {used // 1024} KiB; available: {(1048576-used)//1024} KiB (excluding CLUTs)')
    print('wrestler,atlas_u,atlas_v,vram_x_word,vram_y,page_width_words,tpage')
    for p in pages:
        print(f'{p.wrestler},{p.u},{p.v},{p.x},{p.y},{p.width_words},0x{p.tpage:04x}')


if __name__ == '__main__':
    main()
