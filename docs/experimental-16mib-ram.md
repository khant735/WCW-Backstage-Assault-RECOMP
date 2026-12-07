# Experimental 16 MiB guest RAM

**Texture regression:** expanding the original game heap in versions 1.0.1 and 1.1.0 caused corrupted arena and VS textures in gameplay tests. The 8 MiB mapping alone renders normally. Version 1.1.1 maps 16 MiB while leaving the original game heap and stack setup untouched. Use that version for the next compatibility test; extra RAM is not yet allocated to additional wrestlers.

The 16 MiB version is a separate opt-in selection of the Expanded Game Heap package, not a change to the retail or 8 MiB mode. OpenBIOS remains the only compiled BIOS.

| Mode | Main RAM | GPU VRAM |
|---|---:|---:|
| Retail | 2 MiB | 1 MiB |
| Expanded heap 1.0.1 | 8 MiB | 1 MiB |
| Experimental expanded heap 1.1.0 | 16 MiB | 2 MiB physical, 1 MiB guest-visible until enabled |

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

Cold boot; do not load a save state from another RAM geometry. The original disc executable and four stack table entries are guarded. The heap ceiling is 0x80FFE000 and startup stack top is 0x81000000 (exclusive), preserving an 8 KiB stack reserve. The alternate initializer with an 8 MiB ceiling remains unchanged pending game-path validation. The 16 MiB mapping cannot coexist with the framework's separate upper GPU DMA aperture.

## Verification

The pinned framework's native test_psx_ram_runtime_map compiled and passed with the new geometry. Tests exercise real CPU reads/writes, eight distinct banks, high-bank OTC DMA, restored 2/8 MiB mapping, 16 MiB save-state restoration and cross-geometry rejection. The actual WCW executable has not been booted with 16 MiB. The 16 MiB-only Windows build #291 compiled successfully; allocator sentinel/pointer checks, cold boot, gameplay, CAW, overlay changes, and duplicate costume matches are still required.

## Experimental 2 MiB VRAM runtime

The native build now allocates a 1024 x 1024 grid of 16-bit words. `-DPSX_ENABLE_2MB_VRAM=OFF` restores the 1 MiB build. The expanded build starts with legacy guest transfer coordinates; GP1(09h) value `0x09000001` enables upper-bank coordinates and texture page bit 11. `0x09000000` disables this mode. No retail GPU command or OpenBIOS changes are required at startup. Do not interchange GPU save states across physical geometries.

The GPU patch covers GP0 upload/download/fill/copy, texture-page decoding, software rasterizer, OpenGL and Vulkan source/shaders, dirty tracking and GPU snapshots. The native test `python runtime/tests/test_wcw_2mb_vram.py` passes in both physical geometries, including upper-bank upload, readback, copy, sampling via the real software renderer, wrapping and snapshot restoration. The production GP0 history regression test also passed locally. Vulkan execution and the actual game still require verification; the forensic display-ring auxiliary dump still captures only the original bank.

The game's allocator has **not** yet been changed to use upper-bank texture pages. Other game assets and the original wrestler texture sizes remain unchanged. The upper bank is reserved for additional wrestler/referee textures; eight non-overlapping 256 x 256 word regions fit, before accounting for palette constraints. Identical wrestler/costume instances should reference an existing resident texture when its actual content and palette match. Measure actual upload/VRAM traces before changing allocator behavior; identical selection does not prove current deduplication.

No additional active wrestler slots are implemented by this memory experiment.
