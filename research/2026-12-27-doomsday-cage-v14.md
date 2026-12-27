# WCW Uncensored 1996 — Doomsday Cage / two-ring arena V14
27 December 2026 — user-directed revision of the V13 master. V13 remains untouched.

## Changes
- Both ring canvases use the exact user-supplied WCW-mat.webp and U-Mat.webp artwork. Lossless decoded 1254×1254 PNG maps are in hd_textures; original WebPs are retained in source_inputs. Both native-format 128×128 8-bit RGB555 indexed TIMs are supplied individually and embedded in both applicable PTLs, with their descriptors unchanged. All other TIMs and PNGs are byte-identical to V13.
- Cage WCW target mat UVs rotated 90 degrees in both P3O packet tables (u'=v, v'=127-u). In the supplied overhead orientation, the cage is left, conventional ring right, lettering reads left-to-right toward conventional ring. Conventional ring UVs and coordinates preserved.
- Single exterior wooden platform moved from negative X to positive X (lower-left to upper-left in supplied overhead orientation). Bounds now X750–1150, Y395–460, Z310–690; the relocated outward-opening lower gate hinges at X750/Y395/Z310. The old wall is fully infilled using the opposing wall, and the new entrance wall retains its native-sized opening. No second lower opening. Both upper-tier staircases, other doors, trapdoors and all other geometry preserved.
- Cage-end walkway branch reflected to positive X. Ring-end route, fences, seating, second ring and V13 stage are unchanged.

## Validation
Standalone 6,493 vertices / 3,577 quads; full arena 9,988 vertices / 5,986 quads. P3O/PTL, OBJ/MTL and standard/HD GLB structural validation passed. Independent world-space packet equality for unchanged groups, lower mesh coverage and sole step location, both UV tables, texture dimensions/embedded TIM identity, embedded GLB texture bytes, exact standard/HD geometry parity and full route surface coverage verified. All four GLBs imported and instantiated in Godot 4.8; 474 coarse route samples, zero AABB overlaps. Refer to validation.json and source/verify_v14.py.

## Historical certainty and limitations
The new user-supplied designs and corrected placements are reconstruction choices, not verified dimensions or a surveyed venue plan. Native Mayhem stage represents the 1999 game, not confirmed 1996 stage geometry. Rendered cutaway hides the structure for mat inspection only; exported cage is intact. The failed V13 PS1 PPF is not fixed by V14 and is not included. These are static models, not a native playable arena, and real VRAM, collisions and gameplay have not been verified.

Use standalone or arena assets as a set, including the associated PTL or MTL and PNG files. HD GLBs include the new full-resolution textures. Source build requires V13 as input.

## Download
[WCW_Doomsday_Cage_V14.zip](https://drive.google.com/file/d/1V0OqIsjTjHsIWgAxQ-EUtl3qDWorDZyQ/view?usp=drivesdk) — ZIP integrity and Drive SHA-256 verified: `e9bd6b5f1a7c972c822848d713aa7f7277b7d262205348b628b1fcaaaddaf935`. Four rendered previews in the ZIP: overview, matching overhead plan, entry detail, and mat-orientation cutaway.
