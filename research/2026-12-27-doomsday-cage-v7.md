# WCW Uncensored 1996 — Doomsday Cage V7 — tight apron fit and left-corner external step (27 December 2026)

## User-confirmed corrections

V6 had a 298-model-unit gap between the cage wall and the ring apron on each side, and placed the ground-level step on the wrong side and partly inside the cage. The user clarified that the real cage tightly fit the ring apron/canvas, had no intervening floor gap, and the single step was outside the left corner. These observations are consistent with the supplied close-up event stills.

## V7 geometry

- The equal-sided three-tier cage wall planes now sit at X/Z ±750, exactly aligned with the existing 1500 × 1500 ring apron and canvas perimeter. Previously the walls were at ±1048. Ground wall and apron both start at Y395; canvas is Y525. No floor strip lies between the mesh plane and apron.
- Cage ring ropes, posts and pads are inset 8% horizontally so that they fit behind the tight wall. The apron and mat themselves are unchanged. Outer scaffold bays shift inward with the walls, retaining exterior lateral stair bay widths; tier heights and existing stair topology are preserved.
- Left interpreted from the view looking toward the cage from the main walkway (+Z). Lower left doorway moved along the -X wall toward the aisle-side (+Z) corner. Opening Z310..690, on X=-750. The existing separate ground door leaf now opens outward, hinged on the aisle-side jamb. Other doors remain present.
- Single step X=-1150..-750, Z310..690, Y395..460, entirely outside, directly against the cage/apron plane. No other ground step added; four-plank wood texture and dark base retained.
- Arena access route now turns toward the left corner, rather than the old right-side entry. Front lighting proxies shift to the new face. Ordinary ring, stage, seating, barricades, and original two-ring spacing unchanged.
- These are model dimensions, not historical measurements. Exact left-corner offset, hinge position, pad inset, step dimensions, scaffold dimensions and orientation remain estimates. No actual venue survey or native gameplay collision implemented.

## Deliverables and validation

| Model | Vertices | Quads | Triangles |
|---|---:|---:|---:|
| Standalone | 6312 | 3482 | 6964 |
| Arena | 8392 | 4938 | 9876 |

All 19 PTL materials and PNGs are byte-identical to V6. Separate standard 64×64 native-style P3O/PTL and OBJ/MTL, standard GLBs and HD GLBs (1024×1024 canvas/entry textures) included. HD and standard geometry accessors match byte-for-byte. Structural P3O/PTL, OBJ/MTL and GLB checks passed. Independent checks verified wall-apron contact, floor level, exterior step bounds, clear left doorway, outward door, unchanged conventional ring and textures, and original V6 source hashes. Four GLBs independently imported and instantiated in Godot 4.8. A 574-sample 140-unit-wide coarse AABB route test found zero overlapping samples. This is a clearance proxy, not collision or gameplay testing.

V6 original ZIP remains unchanged: https://drive.google.com/file/d/1jPdHeZd-RAVkbfxFwSz3evWpKO5mYdB6/view?usp=drivesdk (MD5 4c2556fa0a6ef984c214aa61c5317c9a).

Reproduce using `python source/build_v7.py V6_DIR V7_DIR`, `python source/check_route.py V7_DIR`, `python source/verify_v7.py V6_DIR V7_DIR`, and `blender -b --factory-startup --python source/render_blender.py -- V7_DIR`. Godot check.gd loads the four GLBs. The cutaway preview deliberately hides the cage and scaffold to make the ring and step visible; the complete exported geometry retains them.

ZIP integrity passed; SHA-256 `ff571f2b143e958fa592581217ba9df9965e4680ef693f420ec2b0b3e25646be`.
