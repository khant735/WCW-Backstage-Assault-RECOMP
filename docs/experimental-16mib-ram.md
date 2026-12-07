# Experimental 16 MiB guest RAM

The 16 MiB version is a separate opt-in selection of the Expanded Game Heap package, not a change to the retail or 8 MiB mode. OpenBIOS remains the only compiled BIOS.

| Mode | Main RAM | GPU VRAM |
|---|---:|---:|
| Retail | 2 MiB | 1 MiB |
| Expanded heap 1.0.1 | 8 MiB | 1 MiB |
| Experimental expanded heap 1.1.0 | 16 MiB | 1 MiB |

After building this branch, select version 1.1.0 and enable expanded-heap. To set it manually, edit the existing entries in mods/state.toml without overwriting unrelated selections:

```toml
[[package]]
id = "wcw.enhancement.expanded-heap"
version = "1.1.0"

[[feature]]
package_id = "wcw.enhancement.expanded-heap"
id = "expanded-heap"
enabled = true
```

Cold boot; do not load a save state from another RAM geometry. The original disc executable and four stack table entries are guarded. The heap ceiling is 0x80FFE000 and startup stack top is 0x81000000 (exclusive), preserving an 8 KiB stack reserve. The alternate initializer with an 8 MiB ceiling remains unchanged pending game-path validation. The 16 MiB mapping cannot coexist with the framework's separate upper GPU DMA aperture.

## Verification

The pinned framework's native test_psx_ram_runtime_map compiled and passed with the new geometry. Tests exercise real CPU reads/writes, eight distinct banks, high-bank OTC DMA, restored 2/8 MiB mapping, 16 MiB save-state restoration and cross-geometry rejection. The actual WCW executable has not been booted with 16 MiB. Windows build, allocator sentinel/pointer checks, cold boot, gameplay, CAW, overlay changes, and duplicate costume matches are still required.

## 2 MiB VRAM is not implemented here

Expanding the GPU memory from 1024x512 to 1024x1024 16-bit words needs GP0 upload/copy/download coordinate handling, texture-page high-Y selection, rasterizer/GL/Vulkan sampling, snapshots and cache invalidation. A reset or backend switch must not drop the upper bank. Existing 256x256 wrestler textures must not be upscaled. Additional texture storage is to be dedicated to wrestlers/referees; other game assets remain in their current locations. Matching wrestler/costume instances should reference an existing resident texture when its actual content and palette match, but identical selection is not proof of current runtime deduplication. Measure this with upload/VRAM traces before changing allocator behavior.

No extra wrestler-slot support is implied by increased RAM alone.
