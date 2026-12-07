# Arcade-class memory expansion (OpenBIOS only)

Status: **design and offline texture-page capacity verified; 16 MiB RAM and
2 MiB VRAM are not yet available at runtime**. Keep 2/8 MiB RAM and 1 MiB
VRAM unchanged until the compatibility gates below pass.

## Capacity

The second MiB is exclusively reserved for **additional wrestlers** and
their own texture palettes. Keep the original two wrestlers, framebuffers,
arena, HUD and existing assets in the first MiB unchanged. All wrestler
atlases stay at the original **256x256 texels** and retain their native
color format; no texture-quality or resolution increase is planned.

PS1 VRAM is addressed in 16-bit words. The new region is x=0..1023,
y=512..1023, or 1,048,576 bytes.

| Texture depth | Bytes per 256x256 atlas | Extra wrestlers, texture-only | Extra wrestlers with one separate upper-bank CLUT each | Total including original two |
|---|---:|---:|---:|---:|
| 4-bit indexed | 32 KiB | 32 | 31 | 33 |
| 8-bit indexed | 64 KiB | 16 | 14 | 16 |
| 16-bit direct | 128 KiB | 8 | 8 (no CLUT) | 10 |

These are page allocation model limits, not verified engine/player limits.
An 8-bit CLUT must occupy 256 contiguous words on one row, so one remaining
128-word-wide texture slot is insufficient; the model reserves two slots.
Actual palette counts and any other wrestler-specific storage must be
verified. Mixed-depth layouts may differ. No non-wrestler assets may be
placed in the second bank.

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
The first goal is four simultaneous wrestlers: original two plus two additional
256x256 pages in the upper bank, with their palettes also in the upper bank.
The 8-bit texture-only cost for those two extra wrestlers is 128 KiB.

`python tools/arcade_vram_layout.py --depth 8 --wrestlers 2`
produces an offline non-overlapping allocation of pages for wrestlers 3
and 4, with upper-bank TPage and CLUT coordinates. The optional
`--palettes N` models multiple CLUTs per wrestler; 0 is a texture-only
capacity calculation, not permission to modify the lower bank.
`python tools/test_arcade_vram_layout.py` checks texture-only capacity,
palette-aware capacity, overlap, upper-bank address encoding and invalid
requests. The planner does not modify disc files or the runtime.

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
  page choices. Preserve original 256x256 UVs and texture quality;
  expansion adds simultaneous wrestler capacity, not polygon throughput.

The first gameplay milestone is four wrestlers with original 256x256
textures. Verify original players and all non-wrestler VRAM regions
remain intact, then test increasing simultaneous wrestler counts.
This also requires game-engine work on player slots, AI, physics,
animations and drawing; texture capacity alone is not a player limit.

Hardware references:
- https://psx-spx.consoledev.net/arcadecabinets/
- https://psx-spx.consoledev.net/dev/ps1/gpu/rendering-attributes/
- https://psx-spx.consoledev.net/psx-spx.pdf (DMA and GPU VRAM sections)
