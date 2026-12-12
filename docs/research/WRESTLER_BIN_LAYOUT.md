# wrestler.bin verified layout

Original CAW_DATA.BIG member offset 0xA2E8, size 70260 (0x11274).
Nested cawbin.big at 0x1B560, cawcobin.big at relative 0x1CE0.
Parsed BIGF directory, decompressed all 64 cawcoNNN.bin members using
EA RefPack (10 FB header, 24-bit expanded length, literal and backreference
commands). Each expands to 984 bytes. Compared every byte against
wrestler.bin[0x8C + N*984 : 0x8C + (N+1)*984].
All 64 records and all 256 246-byte costumes match exactly (62976 bytes,
zero differences).

Layout (end exclusive):
- 0x0000–0x008C: 140-byte prefix, semantics unknown.
- 0x008C–0xF68C: 64 wrestler records, 4 costumes each, 246 bytes per costume.
- 0xF68C–0x11274: 7144-byte suffix, semantics unknown; last 384 bytes zero.

Costume address = 0x8C + wrestler_index*984 + costume_index*246.
Both indices zero-based; bounds 0–63 and 0–3. This is an alternative
uncompressed source for the exact original costume presets, not evidence
that the retail executable actually consumes wrestler.bin. Native consumer,
prefix and suffix semantics remain unverified. No renderer changes.
