# WCW Uncensored 1996 — Doomsday Cage V10 (27 December 2026)

V10 applies the user's seating and barrier corrections to the V9 two-ring arena.
- Both five-tier seating zones shorten from 5,550 to 3,150 model units along Z, retaining their stage-side end at Z6900 and starting at Z3750. This leaves 196 units of separation from the cage walkway barrier ends at Z3554. Their inner edges move 740 units toward the ring (from absolute X2440 to X1700). Heights, tier profiles and materials are retained.
- The previous single side boundary is shortened and moved beside the conventional ring, and an identical fence is added on its opposite side. Both run from Z4250 to Z5750 (1,500 units, exactly matching the ring apron), at X±1300. The post/rail geometry and silverrail texture are reused. Arena ring sits at X±750, leaving 544 units from its apron edge to each barrier's nearest face. Existing walking route remains on the outer side of the right barrier.
- The original walkway barricades, stage, route, floor, two rings, cage, entrance and doors are unchanged. All 19 PTL materials, standard PNGs and HD maps are byte-identical. Standalone cage binary files are unmodified; OBJ references the renamed MTL.
- The new seat and fence placements are user-directed estimates, not measured historic dimensions.

| Scene | Vertices | Quads | Triangles |
|---|---:|---:|---:|
| Standalone | 6493 | 3577 | 7154 |
| Arena | 8862 | 5215 | 10430 |

P3O/PTL reread, OBJ/MTL bounds, standard and HD GLB parity, exact mesh placement and unchanged groups validated. All four GLBs imported in Godot 4.8. Coarse entrance route clearance: 574 samples, zero overlaps. Native gameplay and collision untested. V9 preserved.

Rebuild: `python source/build_v10.py V9 V10`, `python source/check_route.py V10`, `python source/verify_v10.py V9 V10` after Godot import, `blender -b --factory-startup --python source/render_blender.py -- V10`.

V10 ZIP: https://drive.google.com/file/d/1I1I38hBos3qItlFt5We_NnK3U7ADiuBT/view?usp=drivesdk (SHA-256 `938836f63c9cbccc28c5574a9d66f0034ef174f6417f8b40805e04cee1393ee0`).
