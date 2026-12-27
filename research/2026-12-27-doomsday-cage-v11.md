# WCW Uncensored 1996 — Doomsday Cage V11 (27 December 2026)

V11 joins both conventional ringside barriers to the corresponding Doomsday Cage walkway barricades, with matching 90-degree corners. Each connector runs from (X±1300, Z4254) to (X±1300, Z3550), then (X±810, Z3550). Silver upper/lower rails (Y730/455), vertical bars and feet join the existing barriers. The original ringside fences and walkway fence lengths are unchanged; this is additional geometry.

The new fence layout would obstruct the V10 path outside the right ringside barrier, so V11 reroutes the entrance walkway surface **inside** the right-hand barrier, between it and the conventional ring, entering from the stage-facing opening. It turns toward the central aisle before reaching the corner. The left external cage entry route remains unchanged. The stage, two rings, seating, all existing barrier geometry and standalone cage are otherwise unchanged. All 19 textures and HD maps are byte-identical.

| Scene | Vertices | Quads | Triangles |
|---|---:|---:|---:|
| Standalone | 6493 | 3577 | 7154 |
| Arena | 9410 | 5592 | 11184 |

P3O/PTL, OBJ/MTL, standard and HD GLB checked; all four GLBs imported in Godot 4.8. Both rail connections were checked at the upper and lower rail heights; the route centreline is covered by the walkway and 528 coarse clearance samples found zero overlaps. Native collision and gameplay are not tested. The corner positions are user-directed estimated model geometry, not measured historical dimensions.

V10 preserved: https://drive.google.com/file/d/1I1I38hBos3qItlFt5We_NnK3U7ADiuBT/view

Rebuild from V10: `python source/build_v11.py V10 V11`, `python source/check_route.py V11`, `python source/verify_v11.py V10 V11` (after Godot import), then `blender -b --factory-startup --python source/render_blender.py -- V11`.

V11 ZIP: https://drive.google.com/file/d/1RBUpwR5u1C022cwvmU6tBueRs_grmN-e/view?usp=drivesdk (SHA-256 `9e4e239f8dd34cb245b23cec1ecc446b58b0240a9963b895793366ea6a079956`).
