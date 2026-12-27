# WCW Uncensored 1996 — Doomsday Cage V9 (27 December 2026)

V9 makes two user-directed corrections to V8, without changing the previous assets.

- The conventional ring is rotated 90° clockwise in the top-down plan (X right, +Z down toward the aisle, +Y up). The ring body, its mapped canvas, all four turnbuckles and the ropes rotate together about the unchanged centre (0,395,5000). The world-space transform is X'=5000-Z, Z'=5000+X, Y'=Y. The caged ring and arena remain unchanged.
- Removed the first-tier +X/right door leaf and the surrounding doorway frame (25 + 18 quads), and replaced the former four mesh quads above the door with eight full-height fence panels matching the adjacent wall. Continuous mesh spans X750, Z-150..150, Y395..1347. The left doorway, its hinge, exterior wooden step, upper-tier doors and scaffold remain unchanged.
- All 19 PTL textures and standard PNGs are byte-identical to V8; the HD maps are unchanged as well. Native Mayhem ring and turnbuckle geometry is retained.

| Scene | Vertices | Quads | Triangles |
|---|---:|---:|---:|
| Standalone cage | 6493 | 3577 | 7154 |
| Two-ring arena | 8798 | 5167 | 10334 |

P3O/PTL reread, OBJ/MTL indices, GLB structure, standard/HD geometry parity, full-height mesh coverage, source hashes and rotation verified. All four GLBs imported in Godot 4.8; 574 coarse route clearance samples found zero overlaps. Native gameplay, collisions and moving doors remain untested. The exact historical dimensions, artwork, and orientations are estimates/user corrections, not independently measured.

V8 preserved: https://drive.google.com/file/d/102z5KXzdN5XiSnfxeUO_n_v5I1wYVNuC/view?usp=drivesdk

Build from V8: `python source/build_v9.py V8 V9`, then `python source/check_route.py V9`, `python source/verify_v9.py V8 V9` (after Godot import check), and `blender -b --factory-startup --python source/render_blender.py -- V9`.

V9 ZIP: https://drive.google.com/file/d/1iLyrmyC3g4uNkp46Fyk1xmg7-23TuUXQ/view?usp=drivesdk (SHA-256 `7924cba1b6435e0106deff73b164e46d5c969ec97b05336a4754bdff941ab6a2`).
