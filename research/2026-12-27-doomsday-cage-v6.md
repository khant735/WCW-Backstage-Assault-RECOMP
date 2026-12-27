# WCW Uncensored 1996 — Doomsday Cage V6 (27 December 2026)

V6 is a non-destructive correction of the historical real-world arena model V5, based on twelve additional user-supplied archival video stills. Not a native game level, and not a playable match.

## Evidence

| Feature | Conventional ring | Doomsday Cage ring | Confidence |
|---|---|---|---|
| Canvas | Teal-blue, yellow UNCENSORED centre lettering and four yellow WCW corner marks | Teal-blue, large yellow circular WCW centre mark | Directly visible in footage stills at 2:12:38, 2:12:40, 2:16:00, 2:19:26 and 2:25:16 |
| Ropes | Black, three per side | Black, three per side | Directly visible |
| Turnbuckles | Red | Yellow/gold | Directly visible; three per corner |
| Posts/aprons | Black posts; dark blue apron | Black posts; dark blue apron | Directly visible |
| Ground entrance | Not part of cage | One raised wood-plank platform on dark support, side access | User's footage and close-ups around 2:25:13–16, untimed doorway stills |
| Arrangement | Ring visible in foreground with cage behind (2:16:26) | Other ring appears through cage (2:19:26) | Supports separate rings; no exact venue survey |

The previously inferred yellow ropes are corrected; yellow objects in the cage were turnbuckle pads. The two canvas designs are newly drawn approximations based on the supplied images, not original production texture scans. Letter shapes, size, precise angle/orientation and shades are estimates. The new wooden top is a procedural four-plank surface; plank count/dimensions and step height are provisional. The existing +X single-entry orientation and dimensions are unchanged; no extra steps added. The previously built cage mesh, doors, scaffold, stair flights, stage, seating, walkway and spacing are unchanged. The generic stage/TitanTron and arena arrangement remain estimates (V5 research). The images show steel door frames/midbars, chain-link mesh and overhead beams; those existing features were retained rather than remeasured from perspective images.

## Exports
- Standalone cage: 6,312 vertices, 3,482 quads, 6,964 triangles.
- Two-ring arena: 8,408 vertices, 4,942 quads, 9,884 triangles.
- 19 material slots with all 13 V5 TIM payloads and original PNGs preserved. New 64x64 indexed TIMs and corresponding PNGs: separate canvas maps, wood entry top, black ropes, red and gold pads. Native-style P3O/PTL uses 64x64 textures; OBJ/MTL matches these. Separate HD GLBs embed 1024x1024 canvas and wood textures, provided also under hd_textures/ for later use.
- 12 individually modeled beveled pads per ring, each with ten quads. The standalone has twelve; arena has twenty-four. Existing vertices remain unchanged; all existing face indices and pre-ring cage packets remain unchanged. Step footprint x750..1150, y395..460, z±190; mat Y525. Rope Y640, 750, 860.
- P3O and PTL structural reread, every OBJ index, GLB header, buffer bounds and triangle counts validated. Route clearance proxy 607 samples, no overlap; not physical collision or native game testing.
- Both standard and HD GLBs independently imported and instantiated in Godot 4.8 (four imports); HD and standard geometry accessors are byte-identical.
- V5 preserved unchanged in its original Google Drive archive: https://drive.google.com/file/d/1jhWJMirxysC3tJm2qe0PF_JnuVI-swTB/view?usp=drivesdk (verified MD5 d82457073a4f68e80dc0ad784b3aa34b). Source asset SHA-256 hashes are recorded in validation.json.

## Reproduction
Extract V5 archive, then run `python source/build_v6.py V5_DIR V6_DIR`, `python source/check_route.py V6_DIR`, and `blender -b --factory-startup --python source/render_blender.py -- V6_DIR`. Requires Python, numpy, Pillow and the DejaVu Sans Bold Oblique font. Godot check script loads the standard and HD GLBs in a project containing them. Render images are actual model previews; the caged-ring cutaway intentionally hides the cage to expose its canvas, not a different geometry.

## Package verification

ZIP integrity verified; SHA-256 `28869a67ac43ea84ef6942c4a858ad268f7e8c436895d8d5aebefbdae795b961`. V5 source hashes independently checked against the preserved source directory. Four Blender model previews include arena overview, cage walkway, conventional ring and caged ring cutaway.
