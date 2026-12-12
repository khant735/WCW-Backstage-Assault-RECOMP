# Native body, hair and scaling cheat trace (USA SLUS-01274)

Verified 12 December 2026 from the resident PSXRECOMP C translation for SLUS_012.74 and the original GAME.OVR and FLUFF.OVR binaries. No new runtime patch is required for the already-present Advanced Options / Cheats switches.

## Two separate selector domains

The serialized stock costume record is 246 bytes. Its first byte is the CAW menu size selector (expanded appearance record offset 0x171). FLUFF.OVR contains the menu label pointer table at 0x8010329C and the conversion routine at 0x800BD76C. Do not pass the serialized menu index directly as an internal body model ID.

| Menu/preset byte | Label | Native model ID |
|---:|---|---:|
| 1 | LIGHTWEIGHT | 5 |
| 2 | CRUISERWEIGHT | 3 |
| 3 | AVERAGE | 1 |
| 4 | HEAVYWEIGHT | 2 |
| 5 | SUPER HEAVY | 4 |
| 6 | FEMALE | 7 |
| 7 | LARGE FEMALE | 6 |

Index zero is labelled NONE; the converter falls back to native model ID 1. A local extracted 256 x 246-byte preset table contains 36 FEMALE and 8 LARGE FEMALE costume records (44 eligible records out of 256; not 44 distinct wrestlers).

## Large Women

Existing F8 Advanced Options entry: byte 0x80095EB7 bit 6, corresponding to 32-bit word 0x80095EB4 mask 0x40000000. The native consumer is in SLUS_012.74 function 0x8001476C, called at 0x80013D38 in the front-end setup path. In the consumer, s4 is 0x80095998 (see 0x80014778, 0x80014790, 0x800147DC and 0x800147F0); s1 is the same base plus a per-player index. Thus s4+0x51C is **exactly** the existing cheat word.

| PC | Native operation |
|---|---|
| 0x80014854–0x80014860 | Read expanded CAW record +0x171, convert with FLUFF 0x800BD76C, store internal body ID at s1+0x481 |
| 0x80014864–0x80014870 | Read expanded CAW record +0x174, convert with FLUFF 0x800E89F4, store internal hair ID at s1+0x485 |
| 0x80014874 | Read word at s4+0x51C |
| 0x80014878–0x80014880 | Test mask 0x40000000; skip replacement if clear |
| 0x80014888–0x80014898 | Read body ID; unsigned (ID-6) < 2 selects internal IDs 6 and 7 only |
| 0x800148A0 | Store internal body ID 4 (SUPER HEAVY) |
| 0x800148A8 | Store internal hair ID 6 |

The secondary field is not an additional body-size index: group_mapping.csv maps expanded appearance offset 0x174 to costume group 3 (HAIR STYLE); FLUFF's HAIR STYLE menu begins at 0x801034A4 and its conversion table is at 0x8010FB50. The lookup table is a classification used for special cases, not the returned hair index. Replaying every instruction of 0x800E89F4 including branch delay slots gives menu hair choice 7 (LONG) -> native hair ID 6. This establishes a native hair geometry selector replacement, not a confirmed replacement of the original PUP hair texture or palette.

Equivalent runtime behavior:

```cpp
// After native preset conversion, before the model builder.
if ((cheatWord & 0x40000000u) != 0 &&
    (nativeBodyId == 6 || nativeBodyId == 7)) {
    nativeBodyId = 4;
    nativeHairId = 6;
}
```

GAME.OVR reads the resulting per-player values at 0x800B2BD4–0x800B2BD8 and passes both into resident model-construction routine 0x8001A754 at 0x800B2BE0. The earlier front-end write occurs before that path: switching the flag while a model is already resident should not be assumed to rebuild it immediately. Native cheat does not rewrite the stock costume preset record or save index 7. Do not implement the editor preview by changing a saved body-size byte or by replacing original female texture banks without evidence.

## Tiny Mode

Existing F8 switch: byte 0x80095EB7 bit 5 / word 0x80095EB4 mask 0x20000000. GAME.OVR function 0x800B2824 reads the flag at 0x800B2CA0, tests the mask at 0x800B2CA8, and conditionally loads the existing object scale at +0x1D0, calls signed 16.16 fixed-point multiplication routine 0x8006E880 with 0x8000, then writes the returned scale at 0x800B2CD0. The multiplier is exactly 0.5. This is separate from the body-size/menu index. Both flags may coexist.

## Reproducible bounded audit

Run with user-owned originals:
```sh
python tools/audit_body_cheats.py FLUFF.OVR GAME.OVR SLUS_012.74
# Or use the generated C translation instead of the original EXE:
python tools/audit_body_cheats.py FLUFF.OVR GAME.OVR generated/SLUS_012.74_full_00.c
```

An optional --presets path accepts an extracted 256 x 246-byte table. Tested locally against both raw overlays and the available generated C, with 1,024 combinations of all 256 possible runtime selector bytes and four flag configurations (off, Large Women, Tiny, both). All passed; the separate hair converter was also replayed for all 32 menu choices. The cheat-body opcode slice was replayed with MIPS branch delay slots; the Tiny Mode opcode sequence and fixed-point multiply implementation were checked statically. This is not a live gameplay/rendering test and does not claim all mesh, skin, hair or animation reconstruction is complete.
