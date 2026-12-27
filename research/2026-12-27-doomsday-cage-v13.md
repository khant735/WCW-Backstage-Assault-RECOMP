# WCW Uncensored 1996 — Doomsday Cage / two-ring arena V13

27 December 2026 — user-directed reconstruction, retaining V12 untouched.

## Layout corrections
- Both spectator seating blocks now span Z=3550–5750 (2200 model units), matching the straight sides of the joined conventional-ring fence perimeter, formerly Z=3750–6900.
- Conventional ring, ropes and turnbuckles all translated 350 units toward the cage, from Z=5000 to Z=4650. Apron Z=3900–5400 leaves 350 units at both ends of the fence span. Ring orientation and mat UVs unchanged.
- All fences, corners, Doomsday Cage and entry step unchanged. Rerouted walking surface takes the right-hand side of the conventional ring, then the central corridor to the cage.
- Generic stage removed. Reused user-supplied retail WCW Mayhem Uncensored high-detail entrance `uncensrh.p3o` and `uncensrh.ptl`, native stage, screen pair, panels, barrels and wooden ramp. All 231 source vertices and 133 quad / 35 triangle faces read from the original geometry; triangle faces converted into midpoint quads for the existing P3O pipeline (five source triangles already collinear). Primary packet material IDs corroborated by alternate packet name table. Original source files are preserved under source_inputs.
- Nine additional stage material slots: eight original TIM payloads unchanged, wood renamed unc_wood to avoid collision with the cage's existing wood. Native `uncensrd.psh` supplies ten 64×64 decoded TitanTron frames; first frame applied as a static screen material to the two native screen polygons. The original PTL, including its original static screen texture, is retained separately. Animation playback not implemented. Native Gouraud packet lighting is not reproduced by the export; current renderer lighting is used.
- Historic positioning remains an estimate: stage/ramp geometry comes from the **1999 game**, not a survey of the **1996** live event. Uniform scale 0.79, Z=6250 ramp foot, Y=395 floor datum. The seating dimensions, clearances and stage alignment are user-directed model geometry, not verified venue measurements.

## Formats and validation
Standalone V12 cage P3O/PTL, MTL and GLBs byte-identical; only OBJ MTL filename updated. Arena P3O/PTL, OBJ/MTL, GLB and HD GLB exported and checked. Original 19 TIM payloads and existing texture PNGs preserved. Native stage UVs preserved at original dimensions; all ten PSH frames retained. 474 route samples, zero coarse face-AABB overlaps (not collision or game play testing). All four GLBs imported/instantiated in Godot 4.8. Blender previews are illustrative, not archival footage. See validation.json and source/verify_v13.py; no native engine execution or collision test.

Use the standalone or arena folder as a set; OBJ requires matching MTL and PNGs. HD GLB contains the prior HD ring/fence textures with native stage textures. V12 remains separate.

## Deliverables
- [V13 ZIP](https://drive.google.com/file/d/1Xee9NDVJS8vZycnA6INd8AgPGLVy1oOG/view?usp=drivesdk) SHA-256 `b33c09873c990a047ec198163f4acebf17e2c11b0e0c57d892693c270236ffe8` (Drive confirmed).
- [Arena overview](https://drive.google.com/file/d/1HwIcJjIUFnBw2rBs-jEKigk9U-raoFJ5/view?usp=drivesdk) · [Plan](https://drive.google.com/file/d/1iqrZzwOEayu77vYuF-rLRBYQrRz-cCwc/view?usp=drivesdk) · [Native entrance detail](https://drive.google.com/file/d/1DUdANDZiz6FPGyX1-SAeXRhxQwF5uoYr/view?usp=drivesdk).
