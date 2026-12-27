# WCW Uncensored 1996 — Doomsday Cage V15
27 December 2026. Non-destructive revision of V14.1 using the user's own model and supplied reference screenshots.

## Corrections
- Retains the external single wooden step at the rear corner of the original side (-X, -Z). Step top Y525, floor Y395, canvas base Y655. The two rises are equal at 130 units. The fixed cage mesh beneath the threshold closes the old lower opening.
- Outward-swinging first cage door is now ABOVE the platform (bottom Y531, top Y1021), independent pivot (-773,531,-685), and two hinge bracket proxies. Closed position is a 90-degree rotation of the exported open leaf about positive Y (glTF). Step clearance 6 units; a sampled 90-degree sweep found no intersections in the tested structure triangles, with minimum sampled overhead clearance 125.7 units. This is a geometric check, not an engine collision simulation; vertical/near-degenerate projected surfaces and hinge contact are not covered by the sampled ray test.
- Both ring aprons doubled from 130 to 260 units. Canvases raised from Y525 to Y655 (top surface Y656); ropes, posts and pads translated +130 so heights above the mat remain unchanged. Ring footprints, orientation and both texture mappings preserved.
- The first scaffold half-turn landing raised from Y871 to Y1120; lower cage roof and upper tiers/landings lifted 260 units. The lower staircase slope is increased to preserve its footprint and create clearance. Original upper tiers retain their spacing.
- Twelve scaffold landings (six each side) receive steel top and mid rails on exposed rear and outer edges, with inner-edge protection at rear half-turns. Stair mouths and cage access remain open. Guardrail height 220 units; dimensions and spacing are provisional, not archival measurements.
- Original V14.1 HD canvas images and indexed PS1 TIMs/PTLs remain byte-identical. Conventional ring, stage, ramp, pathway, seating and fence footprints unchanged.

## Verification
Standalone: 7,333 vertices / 4,203 quads. Full arena: 10,728 vertices / 6,587 quads. P3O/PTL readback, OBJ/MTL counts and index bounds, GLB triangle counts and buffer bounds all pass. All four GLBs imported and instantiated in Godot 4.8. Independent regression verifies unchanged group geometry, specified heights, UV packet identity, texture bytes, and source preservation. See validation.json, regression_tests.txt, godot_load.txt, and source/.
 
The rendered open/closed states demonstrate the independent gate pivot only; actual engine door animation, collision, climbability, PS1 memory and playable PPF have NOT been implemented or tested. The prior failed PPF remains unresolved. Historical dimensions are estimates from the reference photographs and user feedback.


[Verified V15 ZIP, including six previews](https://drive.google.com/file/d/1XtVWupom6CjpQ4l_cGi_fG7ykYqe_7E5/view?usp=drivesdk)

SHA-256: `087c424d4704182e35732248433186d7f1b8771c3481124461a78d36170b041d`.
