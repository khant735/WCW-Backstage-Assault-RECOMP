# Arcade-class memory expansion (OpenBIOS only)

Status: **design and offline texture-page capacity verified; 16 MiB RAM and
2 MiB VRAM are not yet available at runtime**. Keep 2/8 MiB RAM and 1 MiB
VRAM unchanged until the compatibility gates below pass.

## Capacity

PS1 VRAM is addressed in 16-bit words, not necessarily 16-bit texels. The
new region is x=0..1023, y=512..1023, or 1,048,576 bytes. Indexed palettes
(CLUTs), framebuffer and alignment overhead are excluded from these ideal
counts. Existing CLUTs may remain in the original bank.

| Logical atlas per wrestler | 4-bit | 8-bit | 16-bit |
|---|---:|---:|---:|
| 256x256 | 32 (32 KiB each) | 16 (64 KiB each) | 8 (128 KiB each) |
| 512x512 | 8 (128 KiB each) | 4 (256 KiB each) | 2 (512 KiB each) |
| 1024x1024, tiled | 2 (512 KiB each) | 1 (1024 KiB each) | 0 (2048 KiB each) |

The previous RAM capture audit, using the Save Editor's
`psx_gpu_diagnostics.scan_packets` and `direct_links`, produces these
counts of structurally linked candidate textured polygons:

| Capture | 4-bit | 8-bit | 16-bit |
|---|---:|---:|---:|
| Jeff Jarrett / Kevin Nash in-game | 277 | 2213 | 0 |
| Jeff Jarrett nWo CAW | 562 | 750 | 0 |
| Yellow shirt CAW | 562 | 750 | 0 |
| Slapnuts CAW | 562 | 749 | 0 |
| Yellow trunks CAW | 560 | 749 | 0 |
| Big Sexy CAW | 542 | 797 | 0 |

The records are direct links between recognized packets in a RAM snapshot,
not proof of submission or wrestler-specific binding. They support testing
8-bit indexed atlases first, rather than assuming direct 16-bit color.
Two 512x512 8-bit atlases occupy 512 KiB, leaving 512 KiB before palettes
and other allocations. Each atlas consists of four 256x256 native pages
because per-vertex UVs are 8-bit; polygons crossing page boundaries need
appropriate remapping or splitting.

`python tools/arcade_vram_layout.py --depth 8 --width 512 --height 512 --wrestlers 2`
produces an offline non-overlapping allocation of these eight pages with
arcade-style TPage coordinates. `python tools/test_arcade_vram_layout.py`
checks capacity, overlap, upper-bank TPage encoding and invalid requests.
The planner does not modify disc files or the runtime.

## Pinned PSXRecomp source compatibility gates

16 MiB RAM is not a safe constant-only change:

- `runtime/include/psx_memory.h` and `runtime/src/psx_ram_geometry.c`
  currently implement 2/8 MiB geometry. Preserve retail mirroring and
  unmapped behavior in existing modes, and latch a distinct 16 MiB mode.
- **Address collision:** `runtime/include/mod_memory.h` reserves
  physical [0x00800000,0x01000000) as a special GPU linked-list DMA aperture.
  In a 16 MiB mode those are ordinary RAM addresses. Explicitly prevent the
  aperture allocator from mapping there in this mode; any dependent
  enhancement must use another verified allocation strategy or be rejected.
- GPU linked-list end-marker and address masks must be audited. Older
  hardware uses bit 23 as an end marker; later hardware uses 0xFFFFFF.
  Test real DMA to the upper half, not just CPU reads.
- OpenBIOS and emitted address normalization, memory checks, savestate
  geometry checks, dirty tracking, fast paths, and overlay code dispatch
  require verification. The game stack uses 0x00800000 and the existing
  heap patch ends at 0x807FE000. A 16 MiB patch must adjust both coherently
  and validate the original executable before activation.
- Maintain separate save states for each RAM/VRAM geometry.

2 MiB VRAM likewise requires a distinct opt-in graphics geometry:

- `runtime/src/gpu.c` uses 1024x512 storage and 9-bit Y masks in
  transfers, display and texture addressing; `gpu_gl_renderer.c` assumes
  VRAM_H=512 for all textures, render targets, dirty tracking and readback.
- Implement upper-bank texture selection (TPage bit 11) and 10-bit
  VRAM address fields where supported by arcade v2 hardware, not a global
  replacement of every 9-bit field. Transfer size and coordinate semantics
  are distinct. Audit palette addressing and GPU control/status behavior.
- Validate upload/readback/copy/render to both halves with unique patterns
  and verify retail wrapping is unchanged. Include save/load, software and
  OpenGL renderers, debug dumps and texture replacement.
- Only then adapt the game's atlas upload/CLUT allocator and per-polygon
  page/UV choices. Larger textures do not remove the native 256x256 page
  limit or increase polygon throughput automatically.

The proposed first art milestone is two 512x512 indexed atlases while
retaining existing environment assets, comparing visible correctness and
texture replacement frequency. Native guest VRAM is different from host
HD texture replacement; the latter need not wait for arcade GPU emulation.

Hardware references:
- https://psx-spx.consoledev.net/arcadecabinets/
- https://psx-spx.consoledev.net/dev/ps1/gpu/rendering-attributes/
- https://psx-spx.consoledev.net/psx-spx.pdf (DMA and GPU VRAM sections)
