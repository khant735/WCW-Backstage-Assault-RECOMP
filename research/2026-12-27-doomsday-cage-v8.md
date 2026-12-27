# WCW Uncensored 1996 — Doomsday Cage V8 (27 December 2026)

V8 corrects the V7 lower door swing, replaces placeholder ring bodies and turnbuckles with the user's previously supplied WCW Mayhem asset geometry, and improves the reconstructed historic mat artwork using the three new archival images.

## Source provenance and geometry
The source was the user's previously uploaded retail-labelled `r-MOTEX.BIG` archive (SHA-256 64d7896c54cb6b1ef127b4620d503965644a65ec164986d43a9671c80af4c047). The relevant original inputs and hashes are in source_inputs/ and validation.json. No external game asset download was used.
- `ringhigh.p3o`: 153 source vertices, 112 textured quads (64 mat quads, 48 apron quads). Retains the native segmented apron and canvas mesh. Normalized to ±750 in X/Z, floor Y395 and canvas Y525; apron reaches Y526. The cage still meets its apron perimeter. The same model is used for both rings.
- `tbuckle1.p3o`–`tbuckle4.p3o`: each 57 source vertices, 35 quads and eight triangles for the post and three pad/link assemblies. The native polygons are retained, except each original triangle is expressed as a quad with an interpolated edge midpoint for the existing quad-only export pipeline; both output triangles are nondegenerate. The four original models retain their individual corner orientation. Scaled to fit the ring.
- Original turnbuckle atlas luminance is used for recolored red and gold leather, with separate dark post and metallic link materials. The ropes themselves are procedural black beams, aligned to native pad heights and inward attachment points; no separately exported native dynamic rope system is claimed.
- The lower left door leaf now hinges on Z310 rather than Z690, swapping the side of the unchanged single external wood step. It still opens outward. Step bounds X=-1150..-750, Z310..690, Y395..460. All other cage/scaffold geometry and non-ring arena groups remain unchanged from V7.

## Historical artwork
The new conventional-ring photograph shows uneven mixed-case, block-backed Uncensored lettering and angular yellow WCW corner markings. The cage images show yellow circular WCW branding on teal-blue canvas.
- Replaced generic uniform text with individually styled mixed-case lettering, irregular yellow cutout blocks, angular WCW marks, and a segmented circular motif on the cage mat.
- Both native-style mats now use 128×128 indexed TIMs, with UVs mapped from native ring surface positions. Matching 1024×1024 textures and HD GLBs included for modern display.
- 15 of 19 V7 PTL payloads and PNGs remain byte-identical. Four updated slots: the two mat images and two pad textures. Exact historical typography, spacing, logo shapes, shades and sizes remain reconstructed estimates, not production-art scans.
- Main-ring red pads, cage-ring gold pads, black ropes, dark posts and blue aprons retain the verified color distinction.

## Results and verification
| Model | Vertices | Quad faces | Triangles |
|---|---:|---:|---:|
| Standalone | 6537 | 3616 | 7232 |
| Arena | 8842 | 5206 | 10412 |

P3O/PTL structural reread, OBJ/MTL index bounds, GLB structural and standard/HD parity checks passed. Native ring and corner face counts, triangle nondegeneracy, unchanged V7 groups, step bounds and opposite hinge independently checked. All four GLBs imported and instantiated in Godot 4.8. Coarse route clearance check found zero overlaps across 574 samples. Static geometry only; native gameplay and collision not tested.

V7 is preserved in its original Google Drive ZIP: https://drive.google.com/file/d/1JkT3JGEDU8hR-F1C9KnU_CPQCXMM_cfs/view?usp=drivesdk (MD5 3d29e82ea2023467a4c8fad2deda1bd8). V8 is a separate update.

Rebuild: `python source/build_v8.py V7_DIR V8_DIR source_inputs`; `python source/check_route.py V8_DIR`; `python source/verify_v8.py V7_DIR V8_DIR`; `blender -b --factory-startup --python source/render_blender.py -- V8_DIR`. Source code requires Python with numpy and Pillow plus DejaVu fonts. The included cutaway intentionally hides the cage to show the native ring components.

## V8 package
[Google Drive archive](https://drive.google.com/file/d/102z5KXzdN5XiSnfxeUO_n_v5I1wYVNuC/view?usp=drivesdk) (21,097,489 bytes; SHA-256 `43b4fb78db480fc07dbf10448b01223c697b92fdeb332eb91a0e369ff3573333`). The archive contains the two scenes, HD and native-style materials, six actual Blender renders, build scripts and verification report. ZIP CRC check passed.
