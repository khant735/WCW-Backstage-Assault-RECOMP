# Tower of Doom — triple-cage conversion research (2026-12-24)

**Status: static model conversion WIP; not integrated into the Backstage Assault game.**

User supplied `cage.p3o` (12,253 bytes; SHA-256 `3539a490f8e88b4bd508e73a168f61956dd9f376a7ec0fca59ca3b1c5bc3e877`) and `cage.ptl` (9,348 bytes; SHA-256 `8b1c930ae688c464d5af87cb271a385e594d173a4aefa223b467d3a60ededae6`) from the **WCW Mayhem** asset work. The inputs are not Backstage Assault assets and have not been added to this repository.

## Conversion prototype

A separate generated WIP pack was supplied in the project conversation, including `tower_of_doom.p3o`, `tower_of_doom.ptl`, `tower_of_doom.obj`, `tower_of_doom.mtl`, `tower_of_doom.glb`, PNGs, static preview and Python generator. The generator and output files are **not yet checked into this repository**: they contain transforms of user-supplied game resources, which are intentionally not shipped with the recomp.

- Source Mayhem `0x0163` P3O model: **120 vertices / 100 textured quads / two 64×64 CLUT textures** (`fence1`, `fence2`).
- Transformed three-tier P3O: **1,848 vertices / 997 quads**, one group, one quad packet block, equal paired streams, and three material slots (two original fence TIM payloads preserved byte-for-byte, plus new `steel` material).
- Preserve full-size first-tier cage dimensions, with base Y≈395 and roof Y≈1347. Middle cage is 0.69× horizontal scale and 0.81× vertical; upper cage 0.34× horizontal and 0.71× vertical. Subsequent roofs Y≈2118 and Y≈2794.
- Added visual mesh roofs with two unfilled central hatch openings, roof frames, hinged-open door meshes with source front-center panel omitted on each tier, small internal/outer ladders and steel-support bars.
- Original source geometry/material packets were reused for the repeated wall panels. New material `steel` is procedurally generated, not extracted from the disc.
- OBJ+MTL+PNG and glTF GLB export allow external 3D inspection. The converted P3O/PTL has been structurally reread; GLB loads into trimesh as three material meshes (1,994 triangles). It has not been loaded by the Backstage Assault runtime or tested against its GPU pipeline.

Design reference is the **1988 Tower of Doom** diminishing three-cage structure (the top-down escape concept), not the distinct 2000 *Ready to Rumble* title-belt version. Proportions are **artistic estimates** rather than measured arena dimensions.

## Required Backstage Assault work

Backstage Assault's `MOD3D.BIG` and standalone wrestler models do **not** use Mayhem's P3O layout. See [MOD3D structural audit](../MOD3D_ARCHIVE_AUDIT.md): BSA standalone models are **type 0x7130 V3O**, with 26 groups, 56-byte header, 8-byte coordinates, 12-byte normals, packet/table differences and an unidentified 160-byte tail. Arenas use `0x7132`/`0x7133` members inside BSE containers.

**Never rename the new P3O to V3O or inject it into MOD3D.BIG as-is.** A safe integration needs:

1. A renderer-side OBJ/GLB scene asset provider or independently audited V3O/BSE writer, with tests using actual BA data.
2. Explicit placement/scale against BA ring or arena coordinates, UV and transparency verification, render-performance profiling and optional tier LOD.
3. Separate collision/nav geometry for roof decks and hatches; climbing, functional ladders, gates and falls require gameplay/camera/input rules.
4. A feature-gated opt-in mod package with an unmodified-game fallback, packaging tests and in-game verification.

The delivered asset pack is a **visual prototype only**. It supplies no collision, pathfinding, climb animation, rules, new match selection, entrance or functional doors, and has not passed a live recomp test. The original standard cage and all existing game assets are unchanged.
