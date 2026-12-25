# Doomsday Cage (WCW Uncensored 1996) — converted geometry prototype
**Research date:** 2026-12-25  
**Status:** Validated static mesh and texture exports; **not** a playable Backstage Assault arena or compatible native `.v3o`.

This is a **separate variant** from the earlier [1988 Tower of Doom geometry study](TOWER_OF_DOOM_TRIPLE_CAGE_2026-12-24.md). The user supplied the original WCW Mayhem `cage.p3o` (12,253 bytes, SHA-256 `3539a490f8e88b4bd508e73a168f61956dd9f376a7ec0fca59ca3b1c5bc3e877`) and `cage.ptl` (9,348 bytes, SHA-256 `8b1c930ae688c464d5af87cb271a385e594d173a4aefa223b467d3a60ededae6`). The original assets remain unchanged.

## Historic distinction
The **1996 Doomsday Cage** (WCW *Uncensored*, 24 March 1996) consisted of a full-size bottom cage containing a wrestling ring, a **middle tier divided into two adjacent chambers**, and a smaller uppermost cage. It was constructed beside the entrance/ramp in the actual event, rather than around the primary arena ring. Wrestlers descended from the upper level through the different sections. This differs from the 1988 Tower of Doom configuration under development in another model pack.

References: [411Mania 1996 event review](https://411mania.com/wrestling/leightys-retro-review-wcw-uncensored-1996/), [Wrestling Inc match retrospective](https://www.wrestlinginc.com/news/2020/12/views-from-the-turnbuckle-looking-back-at-one-of-678382/).

## Geometry conversion
The independent user-delivered downloadable WIP pack contains `doomsday_cage.p3o`, `doomsday_cage.ptl`, `doomsday_cage.obj`, `doomsday_cage.mtl`, `doomsday_cage.glb`, three material PNGs, a static preview, a validation JSON file, Python generator and parser helper, a source-preservation test and usage notes.

- **2,296 vertices, 1,269 textured quad faces**, three material slots (two preserved chain-link TIM data streams and newly generated steel material).
- **Three stacked levels**, approximate floors at Y=395, 1347 and 2077, top roof Y=2732 (same arbitrary Mayhem coordinate space; not measured physical metres).
- The lower and central exterior cages use the source cage's unscaled horizontal footprint; the upper cage is approximately 55% of the original footprint.
- The middle tier uses an explicit mesh dividing wall and visible connecting doorway.
- Added chain-link platform decks and roofs, outside braced supports, visual door openings, two exterior scaffold stair flights with handrails and landings.
- The pack deliberately **does not use the two angled straight ladders from Tower of Doom V3**. The source ladder corrections remain unchanged in that variant.
- These are research proportions, not a frame-perfect reconstruction. The source 1996 set's exact structural dimensions, door hinges, support truss loads and ring fit were not established. The supplied mesh does not include a newly generated wrestling ring or native arena collision.

## Validation
Local Python regression test independently reparses the generated Mayhem P3O, verifies material IDs and group/packet counts, checks generated coordinates remain signed 16-bit, confirms all **original TIM substreams are copied byte for byte** in the new PTL, confirms the original input hashes remain unchanged, and loads the GLB through trimesh. The generator also passed a ZIP-app invocation smoke test using those supplied assets. These tests do **not** cover GPU rendering or actual in-game behavior.

## Backstage Assault integration boundary
A Mayhem `0x0163` **P3O is not a Backstage Assault `0x7130` V3O**. Backstage Assault's MOD3D/BSE asset hierarchy has different geometry and metadata; see [MOD3D_ARCHIVE_AUDIT.md](../MOD3D_ARCHIVE_AUDIT.md). **Do not rename P3O to V3O, inject P3O into MOD3D.BIG or replace an existing game asset.** For actual gameplay, first implement a tested external OBJ/GLB asset provider in the recomp or a verified native V3O/BSE encoder; then align it against a real arena/ring model, supply dynamic collision decks/stairs/doors, movement/climbing, multi-tier cameras and match logic.

**Repository scope:** This commit records the geometry research and reproducible-output inventory. The user-supplied source cage files and derivative binaries are **not** committed to the public recomp repo. The full pack, including generator sources, was supplied separately in the conversation.