# Experimental 16 MiB guest RAM

**Texture regression:** expanding the original game heap in versions 1.0.1 and 1.1.0 caused corrupted arena and VS textures in gameplay tests. The 8 MiB mapping alone renders normally. Version 1.1.1 maps 16 MiB while leaving the original game heap and stack setup untouched. Windows build #299 with the restored 1.1.1 manifest was user-tested: correct textures, OpenBIOS, live 16 MiB RAM, physical 2 MiB VRAM, original 934 KiB heap with 842 KiB allocated and 78 KiB free (main-menu screenshot). This is the compatibility baseline; extra RAM is not yet allocated to additional wrestlers.

The 16 MiB version is a separate opt-in selection of the Expanded Game Heap package, not a change to the retail or 8 MiB mode. OpenBIOS remains the only compiled BIOS.

| Mode | Main RAM | GPU VRAM |
|---|---:|---:|
| Retail | 2 MiB | 1 MiB |
| Expanded heap 1.0.1 | 8 MiB | 1 MiB |
| Experimental expanded heap 1.1.0 (texture corruption) | 16 MiB | 2 MiB physical |
| Mapping only 1.1.1 (verified textures) | 16 MiB | 2 MiB physical, 1 MiB guest-visible until enabled |

After building this branch, select version 1.1.1 and enable expanded-heap. To set it manually, edit the existing entries in mods/state.toml without overwriting unrelated selections:

```toml
[[package]]
id = "wcw.enhancement.expanded-heap"
version = "1.1.1"
enabled = true

[[feature]]
package_id = "wcw.enhancement.expanded-heap"
id = "expanded-heap"
enabled = true
```

Cold boot; do not load a save state from another RAM geometry. The original disc executable and four stack table entries are guarded. Only in 1.1.0, the heap ceiling is 0x80FFE000 and startup stack top is 0x81000000 (exclusive), preserving an 8 KiB stack reserve. In 1.1.1 the original heap and stack are unchanged. The alternate initializer with an 8 MiB ceiling remains unchanged pending game-path validation. The 16 MiB mapping cannot coexist with the framework's separate upper GPU DMA aperture.

## Verification

The pinned framework's native test_psx_ram_runtime_map compiled and passed with the new geometry. Tests exercise real CPU reads/writes, eight distinct banks, high-bank OTC DMA, restored 2/8 MiB mapping, 16 MiB save-state restoration and cross-geometry rejection. The actual WCW executable boots successfully with 1.1.1; longer stage-by-stage allocation and asset trace verification is still required.

## Experimental 2 MiB VRAM runtime

The native build now allocates a 1024 x 1024 grid of 16-bit words. `-DPSX_ENABLE_2MB_VRAM=OFF` restores the 1 MiB build. The expanded build starts with legacy guest transfer coordinates; GP1(09h) value `0x09000001` enables upper-bank coordinates and texture page bit 11. `0x09000000` disables this mode. No retail GPU command or OpenBIOS changes are required at startup. Do not interchange GPU save states across physical geometries.

The GPU patch covers GP0 upload/download/fill/copy, texture-page decoding, software rasterizer, OpenGL and Vulkan source/shaders, dirty tracking and GPU snapshots. The native test `python runtime/tests/test_wcw_2mb_vram.py` passes in both physical geometries, including upper-bank upload, readback, copy, sampling via the real software renderer, wrapping and snapshot restoration. The production GP0 history regression test also passed locally. Vulkan execution and the actual game still require verification; the forensic display-ring auxiliary dump still captures only the original bank.

The game's allocator has **not** yet been changed to use upper-bank texture pages. Other game assets and the original wrestler texture sizes remain unchanged. The upper bank is reserved for additional wrestler/referee textures; eight non-overlapping 256 x 256 word regions fit, before accounting for palette constraints. Identical wrestler/costume instances should reference an existing resident texture when its actual content and palette match. Measure actual upload/VRAM traces before changing allocator behavior; identical selection does not prove current deduplication.

No additional active wrestler slots are implemented by this memory experiment.


## Provisional separate pool (no permanent allocations yet)

The benchmark samples nonzero 4 KiB pages in the entire upper 8 MiB and in a candidate six MiB region, physical `0x00900000..0x00efffff` (KSEG0 `0x80900000..0x80efffff`), leaving a 1 MiB margin at both ends. This avoids the original stack window and original primary heap. Nonzero pages are NOT necessarily live allocations and zero pages do not prove ownership.

Choose **Probe extra RAM (temporary)** while recording CSV. Only with OpenBIOS, 16 MiB live RAM, the original exact 934 KiB heap extent, an all-zero candidate, and no active netplay does the probe allocate eight synthetic 128 KiB buffer addresses (64-byte aligned), place temporary endpoint markers in backing RAM, check reads through KSEG0 and KSEG1 plus unchanged retail aliases, and restore original bytes in the same debug-server command. This does not upload any actual textures, allocate persistent wrestler state, or change the game heap. A PASS checks endpoint addressability, not sustained ownership. Record at main menu, CAW, match loading, gameplay and return; abort permanent allocation work if any candidate page is nonzero or the probe fails. Physical VRAM capacity is not evidence that upper VRAM texture pages are exposed to the game.

The standalone test covers alignment, overflow, exhaustion, wrong geometry/heap, occupied pages, mapping success and alias failure with restoration. Windows build executes this test before packaging.


## Build #300 live results and resident stress test

Four user benchmark recordings showed 196 valid primary-heap samples, live 16 MiB RAM, physical 2 MiB VRAM, unchanged 957040-byte stock heap, zero upper-bank nonzero pages and zero candidate pages. The temporary probe passed in CAW (8.838 s) and gameplay (14.055 s). This verifies sampled emptiness and endpoint addressability, not permanent ownership.

The next build adds an opt-in **Start resident test** and **Release resident test**. It allocates eight contiguous 128 KiB synthetic buffers (1 MiB total) at guest `0x80900000..0x809fffff`, checks the temporary mapping probe first, then fills all 262144 words using the host guest-memory write path. The remaining 5 MiB of candidate pool is still unallocated. At emulation-thread safe points, at most once a second, the test compares the entire 1 MiB range against its expected pattern and checks the remaining candidate pages for unexpected writes. It preserves the primary allocator and GPU configuration.

While active, record CSV; expected nonzero pages are 256 in the candidate and upper bank, and full payload checks increase. Explicit release or automatic timeout at 120 seconds rechecks the region before clearing precisely the test range. It reports released only after zero pages are observed. If data differs, safety conditions fail, or a save state is loaded, the test abandons ownership and does not clear data; cold boot is required. Do not use save states, rewind, tracing, or netplay during the test. Use 1.1.1 only. CSV resident_state: 0 idle, 1 active, 2 released, 3 refused, 4 conflict, 5 timed out and released. No actual wrestler texture or game object is allocated yet.
