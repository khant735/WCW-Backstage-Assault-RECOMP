# WCW Uncensored 1996 — Doomsday Cage V12 (27 December 2026)

The user identified large gaps between the vertical members on the two ringside fence sections in V11. The cause was inherited V5 side-boundary placeholder geometry: V10 shortened and duplicated its six vertical members without adding additional infill. V11 added closely spaced bars only to the corner extensions. This was a geometry omission, not a renderer or texture issue.

V12 replaces both sparse straight sections with continuous silver barriers at the same positions (X±1300, Z4250..5750), with matching upper and lower rails at Y730 and Y455. Each 1,500-unit section contains 28 vertical members plus the existing shared V11 corner post, spaced at most 54 units centre-to-centre; four of the members are full-height ground posts with 170-unit support feet. Ring width, seating, both connector corners, walkway, stage, cage geometry, and all 19 textures and HD maps remain unchanged.

| Scene | Vertices | Quads | Triangles |
|---|---:|---:|---:|
| Standalone | 6493 | 3577 | 7154 |
| Arena | 9826 | 5904 | 11808 |

P3O/PTL, OBJ/MTL and standard/HD GLB checks passed. The exported member counts, spacing, feet, both rail connections and unchanged groups were independently checked. All four GLBs imported in Godot 4.8; 528 coarse entrance route samples found no overlaps. Native gameplay and collision remain untested. Fence dimensions are estimated model units.

V11 preserved: https://drive.google.com/file/d/1RBUpwR5u1C022cwvmU6tBueRs_grmN-e/view

Rebuild: `python source/build_v12.py V11 V12`, `python source/check_route.py V12`, `python source/verify_v12.py V11 V12` after Godot import, `blender -b --factory-startup --python source/render_blender.py -- V12`.

V12 ZIP: https://drive.google.com/file/d/1PYi1s5utH4WiG-PR9fHOOyfwtO98RJsI/view?usp=drivesdk (SHA-256 `ea5a1f811338915e1bc858c19586a9d98b1ebfdbd140bb286872bbcbabe68b17`).
