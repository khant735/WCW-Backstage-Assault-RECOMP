# WCW Backstage Assault — Native Windows Recompilation (Experimental)

**Work in progress · Windows x64 · PlayStation SLUS-01274 (USA) · Latest development build: 3 December 2026**

An unofficial experimental Windows PC port of **WCW Backstage Assault** (original PlayStation version by Kodiak Interactive) using static MIPS-to-C recompilation with [PSXRecomp](https://github.com/mstan/psxrecomp). The compiled executable uses the PSXRecomp runtime, SDL3, OpenGL, and OpenBIOS. This repository records development sources, selected runtime patches, build configuration and the ongoing work; it is **not** an official game release.

**Credits and research:** The technical approach, build structure, runtime integration ideas and some initial comparisons were informed by [dotGrx/WCW-Mayhem-RECOMP](https://github.com/dotGrx/WCW-Mayhem-RECOMP). That is a separate recompilation project for **WCW Mayhem**, not a port of Backstage Assault; its game-specific function addresses, patches, and assets were not transplanted into this game. Further credit to the authors and contributors of PSXRecomp, SDL3 and OpenBIOS. Refer to their upstream licences.

## Research & development log — newest first

The dated findings and experimental milestones below are ordered by **research date**, newest first. Undated design proposals, reference galleries, software instructions and legal notices remain in their own sections below. Dates of historical WCW matches mentioned in those sections are *event dates*, not research dates.

### 2026-12-27 — Doomsday Cage V16: animated arena lighting (WIP)

V15 is preserved. V16 retains all existing arena geometry and textures, splits the six floor lights into stationary bases and movable heads, and adds four provisional scaffold lights. Separate pivots and emitters support RGB animation and independent/synchronized rotation in the Mayhem Asset Viewer. The scaffold placements and lighting choreography are estimates, not verified historical measurements.

- [Research and validation](research/2026-12-27-doomsday-cage-v16.md)
- [V16 ZIP](https://drive.google.com/file/d/1RYl7JTsteGoY6WalTuylsL33o7g4XfgX/view?usp=drivesdk) · [Animated preview](https://drive.google.com/file/d/1k8-e1YtMyqgPQzNs6ghMbTEbfoit8hTc/view?usp=drivesdk) · [Render still](https://drive.google.com/file/d/10Iyz5w9wYUBYSBYMuGGSi_SPUGHq62Zj/view?usp=drivesdk)
- [Mayhem viewer implementation](https://github.com/khant735/WCW-Mayhem-Save-Editor/commit/31adc5ea2442089554bb3e3ae8d9a361aca2d97c) · [Windows CI build](https://github.com/khant735/WCW-Mayhem-Save-Editor/actions/runs/52085688132)

Native P3O/PTL remain static; the optional lighting sidecar is PC-preview-only. No PS1 lighting or PPF fix is claimed.

### 2026-12-27 — Doomsday Cage V15: gate clearance, taller rings and scaffold guardrails (WIP)

- External rear-corner wooden step retained on the original cage side. Raised the gate bottom above the step, added hinge brackets and adjusted the lower stair/landing and cage tiers to give the gate clearance. A sampled 90° swing found no structure intersections, with 125.7 model units minimum sampled overhead clearance.
- Both ring aprons doubled (130 → 260 units); canvases, turnbuckles and ropes raised together. Ring footprints, canvas orientation and HD/PS1 textures unchanged.
- Added top and middle guardrails to exposed scaffold landing edges on both sides, leaving stair and cage access open. Historical dimensions remain estimates.
- P3O/PTL, OBJ/MTL, standard/HD GLB validation, four Godot 4.8 imports and source preservation checks passed. V14.1 retained. This remains static geometry; previous failed PS1 PPF has not been repaired.
- [V15 research and verification](research/2026-12-27-doomsday-cage-v15.md) · [V15 ZIP with six rendered previews](https://drive.google.com/file/d/1XtVWupom6CjpQ4l_cGi_fG7ykYqe_7E5/view?usp=drivesdk).

### 2026-12-27 — Doomsday Cage V14.1: corrected rear corner entry and target canvas rotation (WIP)

- User clarified the platform belongs at the **rear corner of the original side** (-X, -Z), not across the cage. The same-side front opening is closed, the rear doorway hinges outward, and a narrow connecting aisle now runs between cage wall and scaffold to the platform. Opposite wall and upper-tier geometry unchanged.
- WCW target canvas rotated another 90° (180° from V13), both P3O UV tables corrected. Both V14 PTLs and HD texture images byte-identical; conventional ring unchanged.
- P3O/PTL, OBJ/MTL, standard/HD GLB checks passed; all four GLBs loaded in Godot 4.8; 493 coarse clearance samples, zero overlaps. V13 and V14 are retained; V14.1 supersedes V14's incorrect entrance position. PS1 PPF loading issue remains unresolved.
- [V14.1 research and verification](research/2026-12-27-doomsday-cage-v14-1.md) · [V14.1 ZIP](https://drive.google.com/file/d/11ji-o8ZXM8XoMzExXfW_hFI3Pi2JyYzz/view?usp=drivesdk) · [Corrected mat and rear entrance cutaway](https://drive.google.com/file/d/1F3qfr8rSTdH2jPepn7FMGbhrBXto0joQ/view?usp=drivesdk).

### 2026-12-27 — Doomsday Cage V14: supplied mat textures and initial entrance revision (superseded by V14.1)

- Replaced both V13 canvases with the user-supplied `WCW-mat.webp` and `U-Mat.webp`: full-resolution 1254×1254 PNG maps plus 128×128 8-bit indexed TIMs in the native PTLs. Rotated the cage WCW target UVs 90° to read toward the conventional ring in the supplied overhead view. Conventional ring orientation unchanged.
- Moved the single external wooden platform and outward-swinging lower doorway to the upper-left corner in that view (+X); the former lower-left opening is closed. Cage-end access walkway mirrored to connect. All other geometry and textures preserved.
- Static P3O/PTL, OBJ/MTL, standard/HD GLB validation passed, including both UV packet tables, wall closure and step bounds. All four GLBs imported in Godot 4.8; 474 coarse clearance samples, zero overlaps. V13 assets retained. **The failed V13 PS1 PPF remains unresolved; V14 is an asset revision, not a tested playable patch.**
- [V14 research and verification](research/2026-12-27-doomsday-cage-v14.md) · [V14 ZIP with four rendered previews](https://drive.google.com/file/d/1V0OqIsjTjHsIWgAxQ-EUtl3qDWorDZyQ/view?usp=drivesdk).

### 2026-12-27 — Doomsday Cage V13: centred conventional ring and native Mayhem Uncensored entrance (WIP)

- Both seating banks now match the full 2,200-unit straight ringside fence span (Z=3550–5750). Conventional ring, ropes and turnbuckles moved 350 units toward the cage, centring the apron between fence ends. All fences and standalone cage unchanged.
- Generic entrance replaced by the user-supplied Mayhem high-detail Uncensored entrance (`uncensrh.p3o` / `uncensrh.ptl`): original stage, skyline, barrels, ramp and two screen surfaces. Ten frames decoded from `uncensrd.psh`; frame 1 shown statically, not animated playback. Original source preserved; stage scale/placement estimated and 1999 game design not proof of 1996 stage geometry.
- P3O/PTL, OBJ/MTL and standard/HD GLB validation passed, all four GLBs imported in Godot 4.8. 474 coarse route samples, zero overlaps. Native collision and gameplay untested.
- [V13 research and verification](research/2026-12-27-doomsday-cage-v13.md) · [V13 ZIP and renders](https://drive.google.com/file/d/1Xee9NDVJS8vZycnA6INd8AgPGLVy1oOG/view?usp=drivesdk). V12 preserved.

**V13 arena overview — reconstructed two-ring layout, centred conventional ring, shortened seating banks and original Mayhem Uncensored entrance.**

![V13 arena overview with Doomsday Cage, conventional ring, seating, connected fencing and entrance stage](docs/images/doomsday-cage/v13-arena-overview.webp)

**V13 cage entrance detail — three-tier cage, single external wooden step, separate ring canvases and connected walkway barricades.**

![V13 Doomsday Cage entrance and walkway detail](docs/images/doomsday-cage/v13-cage-entrance-detail.webp)

### 2026-12-27 — Doomsday Cage V12: consistent ringside fence infill (WIP)

- User screenshot exposed large gaps in the two long ringside fences, inherited from the six-bar V5 side-boundary placeholder; V11 had added dense bars only to the corner connectors.
- Replaced each sparse section with 28 closely spaced vertical members plus the shared corner post, four ground posts and support feet, with the same 1,500-unit length and positions. All other arena and cage geometry and 19 materials unchanged.
- P3O/PTL, OBJ/MTL and GLB checks passed; all four GLBs loaded in Godot 4.8. Verified maximum 54-unit bar centre spacing, grounded posts, rail continuity and 528 route clearance samples without overlaps. Native collision not tested.
- [V12 research and verification](research/2026-12-27-doomsday-cage-v12.md) · [V12 ZIP and renders](https://drive.google.com/file/d/1PYi1s5utH4WiG-PR9fHOOyfwtO98RJsI/view?usp=drivesdk). V11 preserved.

### 2026-12-27 — Doomsday Cage V11: connected ringside and walkway barricades (WIP)

- Both conventional-ring fences now connect to the corresponding cage walkway barricade via matching right-angle corner sections. Existing fences, ring and seating positions are unchanged.
- Entrance walkway rerouted inside the right-side fence past the conventional ring to the central aisle, avoiding the newly joined perimeter. Left cage entry unchanged.
- All 19 materials unchanged. P3O/PTL, OBJ/MTL, standard and HD GLB validation passed; all four GLBs imported in Godot 4.8. Connector rail continuity and route surface checked; 528 clearance samples found zero overlaps. In-game collision remains untested.
- [V11 research and verification](research/2026-12-27-doomsday-cage-v11.md) · [V11 ZIP and rendered previews](https://drive.google.com/file/d/1RBUpwR5u1C022cwvmU6tBueRs_grmN-e/view?usp=drivesdk). V10 preserved.

### 2026-12-27 — Doomsday Cage V10: shorter seating zones and paired ringside barriers (WIP)

- Both seating banks shortened from 5,550 to 3,150 model units, ending before the cage walkway barricades, and moved 740 units closer to the conventional ring.
- The single side boundary moved beside the conventional ring, shortened to 1,500 units (apron width), and duplicated on the opposite side. Existing cage walkway barriers, entrance route, both rings and standalone cage remain unchanged.
- All 19 materials preserved. P3O/PTL, OBJ/MTL and GLB checks passed; all four GLBs loaded in Godot 4.8. Coarse route clearance test: 574 samples, zero overlaps. Updated placement remains an estimate; native gameplay/collision not tested.
- [V10 research and verification](research/2026-12-27-doomsday-cage-v10.md) · [V10 ZIP with rendered arena previews](https://drive.google.com/file/d/1I1I38hBos3qItlFt5We_NnK3U7ADiuBT/view?usp=drivesdk). V9 preserved.

### 2026-12-27 — Doomsday Cage V9: ring orientation and single ground-floor entrance (WIP)

- Conventional ring rotated 90° clockwise in plan, with canvas UVs, native Mayhem ring body, turnbuckles and ropes moving together about its unchanged centre.
- Removed the first-tier right-hand gate and its frame, replacing the opening with uninterrupted full-height chain-link mesh. Left entrance, external wooden step, upper-tier doors and cage ring remain unchanged.
- All 19 PTL materials unchanged. P3O/PTL, OBJ/MTL, standard and HD GLB checks passed; four GLBs imported in Godot 4.8. Static construction only, native gameplay and collision not yet tested.
- [V9 research and verification](research/2026-12-27-doomsday-cage-v9.md) · [V9 ZIP and four rendered previews](https://drive.google.com/file/d/1iLyrmyC3g4uNkp46Fyk1xmg7-23TuUXQ/view?usp=drivesdk). V8 preserved.

### 2026-12-27 — Doomsday Cage V8: corrected door hinge, native Mayhem ring geometry and historical mats (WIP)

- Lower doorway hinge moved to the opposite jamb (Z310 instead of Z690); single exterior left-corner wooden step retained. Tight cage/apron fit and the existing two-ring scene preserved.
- Both rings now use the user's supplied Mayhem `ringhigh.p3o` mesh (153 source vertices, 112 quads); all four original corner `tbuckle1.p3o`–`tbuckle4.p3o` models are adapted with red or gold pad textures. Procedural black ropes align to the native pad heights; they are not a native dynamic rope export.
- New archival reference images guide the angular yellow WCW circle on the cage mat and irregular mixed-case Uncensored lettering with four WCW corner marks on the conventional mat. Both use teal-blue canvas, 128×128 native-style indexed TIM and matching 1024×1024 HD textures. Artwork proportions and exact historic logo lettering remain estimates.
- 15 of 19 V7 materials remain byte-identical. P3O/PTL, OBJ/MTL and GLB checks passed; standalone 6,537 vertices / 3,616 quads, arena 8,842 vertices / 5,206 quads. All four GLBs loaded in Godot 4.8. Gameplay integration and collision remain untested.
- [V8 research and verification](research/2026-12-27-doomsday-cage-v8.md) · [V8 ZIP with six rendered previews](https://drive.google.com/file/d/102z5KXzdN5XiSnfxeUO_n_v5I1wYVNuC/view?usp=drivesdk). V7 remains preserved.

### 2026-12-27 — Doomsday Cage V7: tight apron fit and external left-corner entry (WIP)

The user clarified that the Doomsday Cage tightly surrounded the ring apron and canvas with no intervening arena floor, and the single wooden step was outside the cage at the left corner.

- Cage mesh footprint reduced from 2,096 × 2,096 to **1,500 × 1,500 model units**, matching the apron perimeter on all four sides and contacting the floor at Y395. All three equal-width tiers retain their elevations; external scaffold bays follow the fitted cage. Caged ring posts, ropes and pads inset 8% horizontally to clear the walls.
- Relocated the lower left doorway toward the walkway-facing corner and opened its existing leaf outward. The single wood-topped step lies entirely outside the wall and directly meets it. The arena walking route turns toward this left entrance.
- Both distinct V6 canvases, red/gold pads and all 19 PTL materials/PNGs remain unchanged; conventional ring, stage, seating and barricades also unchanged.
- Standalone: **6,312 vertices / 3,482 quads / 6,964 triangles**; arena: **8,392 vertices / 4,938 quads / 9,876 triangles**. P3O/PTL, OBJ/MTL, GLB, ZIP and geometry checks passed. All four standard/HD GLBs independently imported and instantiated in Godot 4.8. 574 sampled route clearance checks found zero overlaps.
- Left is defined from the main walkway facing the cage. Exact doorway offset, step dimensions, scaffold dimensions and historical venue scale remain estimates; native collision and gameplay are not implemented.

[Detailed V7 research and geometry verification](research/2026-12-27-doomsday-cage-v7.md).

### 2026-12-27 — Doomsday Cage V6: distinct Uncensored 1996 ring canvases (WIP)

Twelve additional archival footage stills supplied by the user clarify the historical ring appearance. Both rings used black ropes and posts, blue aprons and teal-blue canvases, but different yellow graphics and turnbuckle colours.

- **Ring 1 (conventional):** yellow UNCENSORED centre lettering, four yellow WCW corner marks and twelve red turnbuckle pads.
- **Ring 2 (Doomsday Cage):** large yellow circular WCW centre mark and twelve gold/yellow pads. The V5 yellow-rope assumption is superseded by the clearer footage.
- The existing single raised ground entry step now has a wood-plank top over a dark support. Its exact dimensions, plank count, side orientation and the arena distances remain estimates.
- The cage, scaffold, doors and V5 arena placement remain unchanged. All 13 V5 embedded TIMs and PNGs are retained; six new 64×64 materials are appended. Separate HD GLBs embed 1024×1024 canvas and step textures.
- Standalone: **6,312 vertices / 3,482 quads / 6,964 triangles**. Arena: **8,408 vertices / 4,942 quads / 9,884 triangles**. P3O/PTL, OBJ/MTL, GLB and ZIP checks passed; all four standard and HD GLBs independently imported and instantiated in Godot 4.8. Standard and HD geometry accessors are byte-identical; 607 sampled route clearance checks found no overlaps.
- Historical markings are newly drawn approximations, not original production texture scans. Exact lettering, shades, layout dimensions and native collision/gameplay are unverified.

[Detailed V6 evidence and validation](research/2026-12-27-doomsday-cage-v6.md).

### 2026-12-27 — Doomsday Cage V5: Uncensored 1996 entrance stage and arena layout (WIP)

A newly supplied archival photograph shows the three-tier cage at the end of a straight barricaded walkway, with what was initially interpreted as yellow ring ropes (corrected to black ropes and gold pads in V6), a blue apron, exterior scaffold platforms and floor-level lighting. The user's additional observation places the conventional ring nearer the entrance stage and TitanTron, with wrestlers passing that ring before reaching the Doomsday Cage.

- V5 models an unbranded provisional entrance stage and screen beyond the conventional ring, a route past Ring 1, the long straight barricaded aisle, and Ring 2 inside the cage.
- Adds physical silver rail panels, simplified empty seating banks, floor and lighting proxies. V5 applied provisional yellow rope and blue apron materials to both rings; V6 supersedes the rope and turnbuckle colours.
- Standalone cage: **6,168 vertices / 3,362 quads / 6,724 triangles**. Expanded arena: **8,120 vertices / 4,702 quads / 9,404 triangles**. Both have 13 material slots, preserving the original six TIM payloads and PNGs. V4 cage geometry and the single entry step are unchanged.
- P3O/PTL, OBJ/MTL and GLB checks passed; both GLBs independently imported and instantiated in Godot 4.8. Two rendered viewpoints were generated from the actual GLB in Blender 4.3.2. The coarse route clearance proxy checked 607 samples with no overlaps; native collision and gameplay are not yet implemented or tested.
- Stage design, TitanTron appearance, passage side, seating dimensions, scaffold proportions, cage entrance orientation and ring spacing are all provisional. The photograph does not independently establish the stage or second ring position. The venue shell and audience are not reconstructed.

[Detailed V5 research, layout assumptions, model validation and reproduction notes](research/2026-12-27-doomsday-cage-v5.md).

### 2026-12-27 — Doomsday Cage V4: single entry step and two-ring layout (WIP)

The Uncensored 1996 Doomsday Cage research now has two independently exported models: a standalone cage with one raised entry step, and a separate arena-layout proxy with an uncaged ring down the aisle. This follows the user's footage observation of a single step instead of conventional multi-tread ringside steps. The existence of the separated rings is corroborated by [TJR Wrestling](https://tjrwrestling.net/review/a-collective-review-of-wcw-uncensored-1996-doomsday-cage-by-lance-augustine/) and [411Mania](https://411mania.com/wrestling/leightys-retro-review-wcw-uncensored-1996/); the cage architecture is visible in [archival stills](https://www.sportskeeda.com/wwe/6-gimmick-some-lovin-the-doomsday-cage-match). The full-event [video](https://www.youtube.com/watch?v=NnTkBOQJ9Co) was located but playback could not be inspected independently.

- V3 Ground Floor Fix remains unchanged: its 6,160 vertices, 3,356 quads, six textures, all seven static door leaves, 12 stair flights and upper landings are retained in V4.
- A single black steel step is added at one existing doorway. Its +X placement, 65-unit height, 380-unit width and 400-unit depth are provisional model dimensions, not historical measurements.
- The second uncaged ring is placed 5,000 model units away, centre-to-centre; orientation and separation remain estimates. A simple shared floor is included, not a reconstructed venue shell.
- Standalone: **6,168 vertices / 3,362 quads / 6,724 triangles**. Two-ring scene: **6,312 vertices / 3,470 quads / 6,940 triangles**. P3O, PTL, OBJ/MTL and GLB structural checks passed, both GLBs imported and instantiated in Godot 4.8, and ZIP integrity passed. Existing PTL and textures are byte-identical to V3.
- Static geometry only; not yet native Backstage Assault V3O or a playable match. Collision, traversal, ropes, doors and match logic remain untested.

[Detailed V4 research, source evidence, estimated dimensions and validation notes](research/2026-12-27-doomsday-cage-v4.md).

### 2026-12-27 — Tower of Doom: V7 final base model

The **unused steel cage asset from WCW Mayhem** has been adapted into a three-tier Tower of Doom reconstruction inspired by the NWA Great American Bash 1988 match. V7 is the **final base model** for future gameplay development.

![Tower of Doom V7 — final base model](Screenshot%202026-12-27%20000211.png)

*User-supplied render of the completed base model, showing the black cage structure, internal blue framework, twin silver ladders and suspended white rope.*

- Three progressively narrower cages, with the base designed to fit inside the ring ropes.
- Black chain-link fencing, steel posts, supports and exposed roof edging.
- Blue perimeter edging and structural brackets located inside the second and third cages, rather than on the exposed roofs beneath them.
- Open steel mesh elevated floors and roof, with two independently hinged floor trapdoors.
- Two silver external ladders reaching the same top-cage entrance level; no external middle-cage doorway. The bottom exit and top entrance are retained.
- A white rope or cable suspended inside the third cage, secured to the roof at both ends. Its exact historical purpose is uncertain; it is currently a separate static mesh.

**Asset validation:** V7 contains 3,560 vertices, 2,150 quads and seven textures. P3O/PTL structural parsing, OBJ/MTL and GLB imports, both trapdoor animation channels and ZIP integrity checks passed. Historical dimensions, paint shades and rope attachment positions remain approximate.

**Development status:** The base model is finalised, but it is not yet a playable Backstage Assault arena. Future work focuses on collision, climbing, traversal, trapdoor interaction, optional rope physics, match rules and in-game integration.

### 2026-12-25 — Doomsday Cage: first 3D mockup (WIP)

**Happy Xmas 2026! 🎄🎅**

The **unused steel cage asset from WCW Mayhem** has been reused and adapted into a three-tier **Doomsday Cage**, based on the structure featured at **WCW Uncensored 1996**. The existing cage model and chain-link textures provided the starting point; additional cage levels, internal separation, exterior scaffolding, black steel staircases, wooden upper landings and access openings were reconstructed for this mockup.

These renders document the **first mockup design**, before further visual corrections and historical accuracy adjustments. The middle tier is divided into two compartments with a connecting doorway, and the external scaffolds provide access to the upper levels and roof. Proportions, stair and doorway details remain provisional. This is **not yet a playable Backstage Assault arena**: collision, traversal, interactive doors, match rules and in-game testing are still outstanding.

| Front elevation | Elevated three-quarter view |
| --- | --- |
| ![Doomsday Cage initial mockup — front elevation](doomsday-cage-mockup-front-elevation.jpg) | ![Doomsday Cage initial mockup — elevated three-quarter view](doomsday-cage-mockup-elevated-three-quarter-view.jpg) |

| Front three-quarter view | Side elevation and access doors |
| --- | --- |
| ![Doomsday Cage initial mockup — front three-quarter view](doomsday-cage-mockup-front-three-quarter-view.jpg) | ![Doomsday Cage initial mockup — side elevation](doomsday-cage-mockup-side-elevation.jpg) |

## Two-player gameplay engine — Vulkan prototype (14 December 2026)

![Two wrestlers performing a linked move in the experimental native Vulkan renderer](docs/images/vulkan/WCW-Two-Wrestler-Vulkan-2026-12-14.gif)

*Development recording: synchronized two-wrestler animation playback in the standalone native Vulkan roster/animation preview, apparently featuring Billy Kidman and Rey Mysterio Jr. The looping GIF is sampled at 20 FPS for presentation; it is not a renderer performance benchmark.*

This is a work-in-progress demonstration of the two-player gameplay engine's proposed Vulkan rendering and animation pipeline. Both wrestlers are rendered together with linked move animations, providing a foundation for future two-player gameplay, grappling and contact synchronization. The animation playback is currently hard-locked and synchronized to the original **30 FPS** timing. Full interactive gameplay and integration of this renderer into the recompiled game remain future work; the published RECOMP build still uses its existing rendering path.

### Current model and animation baseline

| Feature | Current baseline |
| --- | --- |
| Wrestlers | Two simultaneously rendered models |
| Animation timing | Locked to 30 FPS, synchronized between wrestlers |
| Skeletal detail | Approximately 26–27 joints per wrestler |
| Geometry | Approximately 700–800 polygons per wrestler |

The joint and polygon counts are the reported current model baseline; individual model and costume variations have not all been independently audited.

### Planned rendering and skeletal optimizations

- Concentrate additional joints and polygons around areas where they preserve visible detail and improve movement, including the shoulders, elbows, torso, hips and knees, while reducing unnecessary joint and mesh complexity in less demanding areas.
- Refine skinning, joint weights and muscle deformation for more concentrated, natural-looking muscle movement and smoother articulation.
- Target **60 FPS and above** for rendering and interpolated animation playback while preserving the original 30 FPS animation timing and synchronized contact between the two wrestlers.
- Investigate an enhanced body rig with mapping for **up to 360 joints** on stronger hardware, together with scalable geometry and skeletal detail. This is a long-term research target, not the joint count of the original PlayStation models or a currently implemented feature.

The higher-detail meshes, expanded rigs, muscle deformation and 60+ FPS animation presentation are planned enhancements; their feasibility and performance must be established through profiling and testing.

## Downloads and current build status

| Distribution | Status |
| --- | --- |
| [Latest successful development build (3 December 2026)](https://github.com/khant735/WCW-Backstage-Assault-RECOMP/actions/runs/47198739802) | Commit [`71219c1`](https://github.com/khant735/WCW-Backstage-Assault-RECOMP/commit/71219c162cebf36dbed831d069577bf47baec845): compilation, packaging and artifact upload passed. Download the `WCW-Windows-x64` Actions artifact. |
| [Published pre-release v0.15B.3](https://github.com/khant735/WCW-Backstage-Assault-RECOMP/releases/tag/v0.15B.3) | Older published build; does not necessarily contain the latest F8 changes. |

The linked development package contains both executables, but user testing found that AdvancedOptions.exe cannot start because libunwind.dll is missing. A subsequent static-linking fix resolved the F8 startup issue in user testing. Scanlines and texture filtering are also user-confirmed live. Extract the package before running it and supply your own USA SLUS-01274 disc image. Successful compilation is not proof of gameplay compatibility.

## Implemented features and testing status

- **Previously user-tested:** native Windows gameplay, wired PS4 controller D-pad and left analogue movement, FPS telemetry, F6 scanlines, F7 save-state menu and F9 picture stretching. These observations refer to earlier builds, not a complete regression test of the latest artifact.
- **Compiled and packaged, awaiting in-game verification:** F8 Advanced Options, live application of selected settings, 240p–2160p resolution presets, and preservation of the selected window height when cycling F9.
- **Experimental:** widescreen projection, host-side cheats and diagnostic tracing. Extended scene visibility, clipping, HUD and FMV compatibility require testing.
- **Not implemented or verified:** right-stick manual camera, integration of host options into the original game menu, enhanced wrestler models, new match types and expanded roster. PGXP geometry correction and perspective texture options are disabled in the F8 interface pending verification.

## Function-key hotkeys (Windows build)

These are host-side shortcuts, not original PS1 controller commands.

| Key | Function | Behaviour |
| --- | --- | --- |
| **F6** | Scanlines | Toggle the display effect. |
| **F7** | Save-state menu | Open the 12-slot save/load menu. |
| **F8** | Advanced Options | Open the separate Windows settings utility; see below. |
| **F9** | Display modes | Cycle eight aspect/presentation modes while retaining the configured window height. |
| **F10** | Cheats | Open the experimental SDL3 host cheats window. Arrow keys or D-pad navigate; Enter/Space or A select; Esc/F10 or B go back/close. Cheats may affect saves. |
| **F11** | FPS telemetry | Toggle performance reporting; does not uncap FPS or change game speed. |

F8–F10 are disabled during netplay. No additional WCW-specific F1–F5 or F12 shortcuts are implemented in the checked-in patch. The pinned framework's optional F8 rewind is disabled in the standard Windows build.

### F7 save-state controls

Use arrows or controller D-pad/left stick to select one of 12 slots. Keyboard shortcuts: 1–9, 0, minus and equals select slots directly; S saves, L loads; Enter/Space loads, Shift+Enter/Space saves. Esc/Backspace cancels. Controller A loads, X saves and B cancels (SDL button names). These controls are documented from the pinned framework source; the full set has not been individually retested in the latest build.

### F8 Advanced Options

The separate utility reads and saves `settings.toml` beside the game executable. Apply saves without closing; OK saves and closes; Cancel discards unapplied edits (previous Apply changes remain). Live window sizing and aspect changes are experimental; internal rendering scale still requires restart because the GL framebuffer is allocated at context initialization. A backup of an existing settings file is made before saving.

| Setting | Application |
| --- | --- |
| Scanlines, nearest/bilinear texture filtering, low-latency input, player 1 stick deadzone | Intended to apply live after Save and closing the utility. |
| Display mode, resolution, aspect ratio, VSync, controller device/mode, SPU quality, audio frequency | Restart the game after saving. |
| PGXP geometry correction and perspective textures | Disabled in the utility pending verification. |

Resolution choices: **240p (Native), 360p, 480p, 540p, 576p, 720p, 900p, 1080p, 1200p, 1440p, 1600p, 1800p and 2160p (4K)**. Aspect choices: 4:3, 16:9, 17:9 and 21:9. Window width is calculated from the selected height and aspect ratio; it is not a separate editable setting. These are selectable presets, not a guarantee of exact internal rendering or performance at every resolution.

### F9 display mode cycle

| Mode index | Mode | Example at 720p |
| --- | --- | --- |
| 0 | 4:3 original | 960 × 720 |
| 1 | 16:9 stretch | 1280 × 720 |
| 2 | Fill | 1280 × 720 |
| 3 | 17:9 stretch | 1360 × 720 |
| 4 | 21:9 stretch | 1680 × 720 |
| 5 | 17:9 projection | 1360 × 720 |
| 6 | 21:9 projection | 1680 × 720 |
| 7 | 16:9 projection | 1280 × 720 |

The startup mode can depend on saved aspect settings or launcher overrides. F9 wraps from mode 7 to mode 0. The dimensions above are examples, not fixed presets; the windowed height is retained. Stretching does not reveal additional scenery. Projection modes attempt extended visibility using the framework widescreen path and remain experimental.

Implementation: [runtime patch](runtime_patches/psxrecomp_runtime__src__main.cpp.patch), [Advanced Options source](tools/AdvancedOptions/options.cpp).

## Contents and building

- `generated/`: generated MIPS-to-C game and overlay code (see legal note).
- `seeds/`, `game.toml`: game identity, recompilation and overlay configuration.
- `runtime_patches/`: patches for PSXRecomp revision `8077e71098ce0347d7d41d267630bc856816cf77`.
- `tools/AdvancedOptions/`, `tools/apply_resolution_limits.py`: settings utility and 240p window compatibility script.
- `CMakeLists.txt`, `build-windows.ps1`, `compat/`: Windows build configuration.
- `Launch*.cmd`, `mods/`, `docs/`: launchers, mods, diagnostics and development documentation.

1. Obtain the pinned PSXRecomp revision from upstream, including its submodules, under `psxrecomp/`. Consult its PolyForm Noncommercial 1.0.0 terms.
2. Apply each patch in `runtime_patches/` to the framework checkout, using `git apply --check` before applying it.
3. Install Python, CMake and Ninja and run `./build-windows.ps1` in PowerShell. The script provisions the toolchain, applies the idempotent 240p compatibility changes and compiles both `psx-runtime` and `AdvancedOptions`.
4. Supply your own legally obtained USA BIN/CUE under `disc/` as configured in `game.toml`, plus required runtime resources. Run from the distribution folder.
5. For the complete CI diagnostic instrumentation and packaging procedure, consult the [Windows workflow](.github/workflows/build-windows.yml).

The Windows CI build is verified at the development commit linked above; gameplay testing is separate. See [build notes](docs/BUILD_AND_PROVENANCE.md).

## Next improvements

See [ROADMAP.md](docs/ROADMAP.md). Priorities include widescreen projection validation, right-stick camera control, video/MDEC playback improvements, file-backed virtual CD reads, native menu integration, and regression testing. See also the separate [WCW Backstage Assault Save Editor](https://github.com/khant735/WCW-Backstage-Assault-Save-Editor) for save and model research.

## Screenshots

Captured from the native Windows recompilation during development.

| Backstage gameplay — In-game options | Global options — Audio and controller settings |
| --- | --- |
| ![In-game options](Screenshot%202026-11-24%20211933.png) | ![Global options](Screenshot%202026-11-24%20211625.png) |

![Additional Windows recompilation screenshot](Screenshot%202026-11-25%20004908.png)

![Additional Windows recompilation screenshot](Screenshot%202026-11-25%20011312.png)

### Main menu and options

| Main menu | Advanced Options — proposed native menu layout |
| --- | --- |
| ![Main menu](Screenshot%202026-11-25%20200559.png) | ![Advanced Options layout](download%20%2820%29.png) |

### Experimental cheats interface

![Host cheats menu](Screenshot%202026-11-26%20183913.png)

Native menu integration remains in development; the cheats interface shown is experimental.

### Original graphics research

Reference sheets for planned static texture enhancements, not screenshots of completed HD replacement rendering.

**Loading backgrounds**

![Loading backgrounds](WCW_loading_backgrounds.png)

**Wrestler faces**

![Wrestler portraits](download%20%2817%29.png)

The original character-selection portraits are extracted from `FE_MAIN.BIG/portrait.psh`. The PNG filename prefix denotes the extraction sequence; the suffix denotes the portrait resource identifier.

Full portrait filename cross-reference (61 textures). Wrestler names are candidate assignments based on internal IDs unless marked user-confirmed; screenshot numbering and resource IDs should not be treated as interchangeable.

| Original PNG | Description | Status |
| --- | --- | --- |
| `000_WIRE.png` | Wireframe placeholder | Provisional |
| `001_9.png` | David Flair | Provisional |
| `002_1.png` | Bam Bam Bigelow | Provisional |
| `003_10.png` | Diamond Dallas Page | Provisional |
| `004_11.png` | Disco Inferno | Provisional |
| `005_12.png` | Don Harris | Provisional |
| `006_13.png` | Doug Dellinger | Provisional |
| `007_14.png` | Elizabeth | Provisional |
| `008_15.png` | Eric Bischoff | User-confirmed |
| `009_16.png` | Evan Karagias | Provisional |
| `010_17.png` | Goldberg | User-confirmed |
| `011_18.png` | Hulk Hogan | Provisional |
| `012_19.png` | Jeff Jarrett | Provisional |
| `013_20.png` | Jimmy Hart | Provisional |
| `014_21.png` | Johnny the Bull | Provisional |
| `015_22.png` | Kanyon | Provisional |
| `016_23.png` | Kevin Nash | Provisional |
| `017_24.png` | Billy Kidman | Provisional |
| `018_25.png` | Kimberly | Provisional |
| `019_26.png` | Konnan | Provisional |
| `020_27.png` | La Parka | Provisional |
| `021_28.png` | Brian Adams | Provisional |
| `022_29.png` | Cpl. Cajun | Provisional |
| `023_3.png` | Big Vito | Provisional |
| `024_30.png` | Lex Luger | Provisional |
| `025_31.png` | Madusa | Provisional |
| `026_32.png` | Mike Awesome | Provisional |
| `027_33.png` | Mona | Provisional |
| `028_34.png` | Ms. Hancock | Provisional |
| `029_35.png` | Norman Smiley | Provisional |
| `030_36.png` | Brian Clark | Provisional |
| `031_37.png` | Rey Mysterio Jr. | Provisional |
| `032_38.png` | Ric Flair | Provisional |
| `033_39.png` | Ron Harris | Provisional |
| `034_40.png` | Scott Hall | Provisional |
| `035_41.png` | Scott Steiner | Provisional |
| `036_42.png` | Sarge | Provisional |
| `037_43.png` | Shane Douglas | Provisional |
| `038_45.png` | Shannon Moore | Provisional |
| `039_44.png` | Shane Helms | Provisional |
| `040_46.png` | Sid Vicious | Provisional |
| `041_47.png` | Stevie Ray | Provisional |
| `042_48.png` | Sting | Provisional |
| `043_49.png` | Tank Abbott | Provisional |
| `044_5.png` | Bret Hart | Provisional |
| `045_50.png` | The Wall | Provisional |
| `046_51.png` | Torrie Wilson | Provisional |
| `047_52.png` | Vampiro | Provisional |
| `048_53.png` | Vince Russo | Provisional |
| `049_6.png` | Buff Bagwell | Provisional |
| `050_7.png` | Chris Candido | Provisional |
| `051_8.png` | Crowbar | Provisional |
| `052_0.png` | Asya | Provisional |
| `053_LOCF.png` | Locked Female Superstar | User-confirmed |
| `054_LOCM.png` | Locked Male Superstar | User-confirmed |
| `055_4.png` | Booker T | Provisional |
| `056_58.png` | Major Gunns | Provisional |
| `057_54.png` | Daffney | Provisional |
| `058_56.png` | Lance Storm | Provisional |
| `059_57.png` | Lt. Loco | Provisional |
| `060_55.png` | General Rection | Provisional |

The `LOCF` and `LOCM` graphics are displayed until the corresponding superstar is unlocked, at which point the individual character portrait replaces the placeholder.

**Main menu background components**

![Stride-corrected menu background components](male%20%2B%20%20female%20stride%20correction.png)

Corrected background components include the credits screen, crowd and metal textures, and male and female wireframe graphics.

**Frontend texture stride correction — before and after**

![Texture stride comparison](texture_stride_comparison.png)

The comparison shows the original extraction on the left and stride-corrected textures on the right. Correcting the row stride removes diagonal shearing caused by interpreting stored texture rows with the wrong pitch, restoring menu labels, arena previews, buttons and other frontend graphics. These are original PlayStation textures extracted from `FE_MAIN.BIG`, not AI-generated replacements or HD upscales. This demonstrates an extraction correction, not confirmation of in-game texture replacement.

### Additional frontend extraction sheets

| Main frontend | One-time frontend | Pin-up graphics |
| --- | --- | --- |
| ![FE_MAIN extraction](FE_MAIN_contact.png) | ![FE_ONCE extraction](FE_ONCE_contact.png) | ![FE_PINUP extraction](FE_PINUP_contact.png) |

These are reference sheets for frontend asset research. Duplicate copies are omitted from the gallery.

## Future Graphics and Model Enhancements

![AI-generated visual evolution concept from PS1 through hypothetical PS6 and 16K](WCW%20Backstage%20Assault_%20Visual%20Evolution.png)

*AI-generated concept artwork, not actual gameplay or implemented models. Polygon budgets and hypothetical PS6 specifications are illustrative.*

Long-term research explores PS1–PS3-style model quality and potentially higher rendering resolutions. The current F8 utility offers presets from 240p to 2160p; 16K (15,360 × 8,640) is a concept, not a supported preset. Priorities include accurate original textures and palettes, model assembly, skeletal rigging, individual animation repairs, improved collision detection and optional enhanced models. These features remain research and development goals.

### Booker T — original vs. enhanced texture atlases (work in progress)

The original PlayStation wrestler texture atlas is limited to **256 × 256** pixels. The following comparison shows the supplied original red and white costume atlases alongside the latest **1024 × 1024** experimental replacements developed in the [WCW Backstage Assault Save Editor](https://github.com/khant735/WCW-Backstage-Assault-Save-Editor). The higher-resolution artwork provides four times the resolution on each axis (16 times the pixel count) while retaining the original atlas layout and normalized UV mapping.

| Costume | Original PS1 atlas (256 × 256) | Enhanced atlas (1024 × 1024) |
| --- | --- | --- |
| **Red flame attire** | <img src="docs/images/booker-t/original-red-256.png" width="256" alt="Original Booker T red costume texture atlas"> | <a href="https://raw.githubusercontent.com/khant735/WCW-Backstage-Assault-Save-Editor/0a2fa03f7cc52bd5689a5efcf28f76980c142f99/resources/texture-replacements/Booker-T/1024/Booker%20T%20Red.png"><img src="https://raw.githubusercontent.com/khant735/WCW-Backstage-Assault-Save-Editor/0a2fa03f7cc52bd5689a5efcf28f76980c142f99/resources/texture-replacements/Booker-T/1024/Booker%20T%20Red.png" width="256" alt="Enhanced Booker T red costume texture atlas"></a> |
| **White flame attire** | <img src="docs/images/booker-t/original-white-256.png" width="256" alt="Original Booker T white costume texture atlas"> | <a href="https://raw.githubusercontent.com/khant735/WCW-Backstage-Assault-Save-Editor/0a2fa03f7cc52bd5689a5efcf28f76980c142f99/resources/texture-replacements/Booker-T/1024/Booker%20T%20White.png"><img src="https://raw.githubusercontent.com/khant735/WCW-Backstage-Assault-Save-Editor/0a2fa03f7cc52bd5689a5efcf28f76980c142f99/resources/texture-replacements/Booker-T/1024/Booker%20T%20White.png" width="256" alt="Enhanced Booker T white costume texture atlas"></a> |

*Both enhanced atlases are displayed at the same size as the originals for a fair layout comparison. Select an enhanced atlas to view its full-resolution PNG.*

**Costume and facial likeness improvements**

- More accurate-looking red and white spandex/trousers with clearer yellow, red and black flame artwork, improved colour contrast, defined glove and wrist details, and more distinct boot straps and laces. The red attire no longer has the excessive dark red tint of the original atlas.
- More natural skin tones with less of the original orange-brown cast, improved muscular shading, and higher-detail facial features.
- Revised forehead shading, fuller cheek and chin definition, and a fuller, elongated moustache with turned-down ends; the chin remains clean-shaven rather than having a goatee.
- A **white nasal breathing strip (nose tape)** has been added to the face texture to match Booker T's familiar period appearance and the detail in his larger menu graphic. The original 3D texture lacks this distinctive feature; the larger pin-up graphic can be seen in the [FE_PINUP.BIG frontend contact sheet](FE_PINUP_contact.png) (the red/yellow flame-glove portrait visually identified as `47.psh`).

[Latest 1024 × 1024 texture atlases](https://github.com/khant735/WCW-Backstage-Assault-Save-Editor/tree/main/resources/texture-replacements/Booker-T/1024) · [Face close-up comparison](https://raw.githubusercontent.com/khant735/WCW-Backstage-Assault-Save-Editor/0a2fa03f7cc52bd5689a5efcf28f76980c142f99/resources/texture-replacements/Booker-T/face-preview-1024.png) · [Full-body OBJ previews](https://raw.githubusercontent.com/khant735/WCW-Backstage-Assault-Save-Editor/0a2fa03f7cc52bd5689a5efcf28f76980c142f99/resources/texture-replacements/Booker-T/preview-1024.png)

**Additional enhanced red-costume model preview (14 December 2026)**

![Booker T front-facing T-pose with the enhanced red flame costume, full moustache and white nasal tape](docs/images/booker-t/enhanced-red-model-preview.png)

*User-supplied model-preview screenshot showing the revised facial features, skin shading, red and yellow flame artwork, gloves and boot details on the original low-polygon model.*

**Development status:** These are experimental replacement textures, checked against the user-exported original OBJ models with their existing UV coordinates; they are not yet integrated into, or verified in, the native RECOMP game's renderer. The original model geometry is unchanged, so improvements to the physical shape of the head and longer hairstyles would require separate mesh work. Both the original atlases and enhanced replacements are shown for comparison.

### Wrestler visual evolution showcases

**Vampiro**

![Vampiro — AI-generated visual evolution concept](Vampiro%E2%80%99s%20Visual%20Evolution%20Showcase.png)

**Bam Bam Bigelow**

![Bam Bam Bigelow — AI-generated visual evolution concept](Bam%20Bam%20Bigelow%20Visual%20Evolution%20Showcase.png)

**Lance Storm**

![Lance Storm — AI-generated visual evolution concept](Lance%20Storm%20Visual%20Evolution%20Showcase.png)

**Surfer Sting**

![Surfer Sting — AI-generated visual evolution concept](Surfer%20Sting%20Model%20Evolution%20Showcase.png)

**Goldberg — blood effects concept**

![Goldberg — blood effects concept — AI-generated visual evolution concept](Goldberg_%20Model%20Evolution%20Showcase.png)

**Bret Hart**

![Bret Hart — AI-generated visual evolution concept](Bret%20Hart%20Visual%20Evolution%20Showcase.png)

### Expanded Create-A-Superstar (CAW) concepts

AI-generated visual references for potential customisation options, not official roster additions, implemented models or gameplay screenshots.

**The Black Scorpion**

![Black Scorpion CAW concept](Black%20Scorpion%20Visual%20Evolution%20Showcase.png)

**The Shockmaster**

![Shockmaster CAW concept](WCW%20Shockmaster%20CAW%20Visual%20Showcase.png)

**Additional uploaded concept artwork**

![Uploaded concept artwork 1](31da7fca-ee62-48e3-9033-6e42abad9fc0.png)

![Uploaded concept artwork 4](ccfa8767-cee6-4575-8e88-d7705cdfd9d4.png)

![Uploaded concept artwork 5](f405c199-c9e6-4747-b124-e0cbc8f1ddec.png)

![Uploaded concept artwork 6](4960815c-32d1-4564-a43b-7c94039d7ed2.png)

### Officers / Security

AI-generated Create-A-Superstar concepts inspired by classic television characters. These are proposed custom characters, not implemented roster additions.

**Columbo**

![Columbo concept](WCW%20Columbo%20Backstage%20Character%20Card%20%281%29.png)

**Magnum P.I.**

![Magnum P.I. concept](Magnum%20P.I.%20Backstage%20Assault%20Poster.png)

**Knight Rider**

![Knight Rider concept](Knight%20Rider%20Backstage%20Assault.png)

**Kojak**

![Kojak concept](Kojak.png)

These individual concept illustrations are not verified renders of original game assets. Blood effects, model detail and resolution comparisons are illustrative.

### Historical celebrity guests / film crossover characters

Potential guest-character and Create-A-Superstar concepts inspired by actual WCW appearances, not implemented roster additions.

| Character | WCW event | Date | Film promotion |
| --- | --- | --- | --- |
| RoboCop | Capital Combat: The Return of RoboCop | 19 May 1990 | RoboCop 2 |
| Chucky | WCW Monday Nitro | 12 October 1998 | Bride of Chucky |

- **RoboCop:** At the D.C. Armory in Washington, D.C., RoboCop rescued Sting from a ringside cage after the Four Horsemen trapped him inside, tearing away the cage door.
- **Chucky:** Appeared on the video screen during Rick Steiner's interview with Mean Gene Okerlund, taunting Rick and supporting Scott Steiner ahead of Halloween Havoc 1998.

Neither character competed in an official WCW wrestling match. Their inclusion as playable characters would be a proposed fictional extension of the roster.

### Proposed time-limit decisions and video-screen verdicts

Chucky's appearance on the arena video screen during WCW Monday Nitro on 12 October 1998 provides a historical reference for a presentation similar to the TitanTron victory screens in WWF Attitude (1999).

Reference screenshots from WWF Attitude show both singles and tag-team results using the wording **"Wins by decree"**, with the winning wrestler(s) displayed on the TitanTron. Player recollection suggests this occurred when the match timer expired without a conventional victory. The exact trigger and winner-selection algorithm remain unverified.

A proposed WCW Backstage Assault RECOMP equivalent could offer configurable time-limit outcomes:

- Time-limit draw.
- Damage-based decision (least damaged wrestler wins).
- Performance-based decision (most dominant wrestler wins).
- Authority decree from a WCW personality, such as Eric Bischoff, Vince Russo, Ric Flair or Commissioner Cat.
- Random decision.
- No decision (continue the match beyond the time limit).

A WCW Nitro-style video screen could display the winning wrestler(s), dynamic result text and optional prerecorded dialogue. Chucky could make a rare guest appearance to announce a humorous verdict, reflecting his original WCW video-screen appearance rather than requiring a playable 3D model. This concept could complement the project's FMV/MP4 playback research and provide alternative outcomes when pinfalls, submissions and knockouts are disabled.

**Status:** Proposed feature; not implemented. The original WWF Attitude timer-expiry behaviour requires further verification.

### Historical WCW personas — SE7EN (Dustin Rhodes)

![SE7EN — character concept 1](f977c175-a7c9-47c8-b050-ec28cd27ed79.png)

![SE7EN — character concept 2](c4a6b7fb-c25c-45c3-bdec-f5cc06e0dbe0.png)

SE7EN (also known as Seven) was a short-lived supernatural persona portrayed by Dustin Rhodes in late 1999, following his return from the WWF. His entrance attire included a broad black hat, full white face makeup, red eye makeup and an elaborate black leather coat with layered chest panels, sleeve strips and metal fasteners.

**Costume and cinematic influences:** In his 2010 autobiography, *Cross Rhodes: Goldust, Out of the Darkness*, Dustin Rhodes recalled designing the elaborate, thick leather coat himself, estimating its weight at 50 lb (approximately 22.7 kg). He explicitly compared it to Pinhead's coat in the *Hellraiser* films. Rhodes also likened his shaved head, white face paint and red eyes to Uncle Fester. In a 2007 interview he identified *Dark City* (1998) as an inspiration for the wider Seven character. These are useful references for the layered leather costume and supernatural presentation, rather than evidence of an official Hellraiser crossover.

Sources: [Rhodes' autobiography excerpt](https://smarkside.fi/arviot/kirjat/risteyksesta-toiseen-dustin-rhodesin-omaelamakerta/), [2007 In Your Head interview recap](https://www.onlineworldofwrestling.com/recap-of-dustin-rhodes-on-in-your-head/).

| WCW television event | Date | Appearance |
| --- | --- | --- |
| Monday Nitro | 27 September 1999 | Early promotional vignette, as catalogued by Pro Wrestling Only. |
| Monday Nitro | 4 October 1999 | Promotional vignette. |
| Monday Nitro | 11 October 1999 | Promotional vignette. |
| Monday Nitro | 18 October 1999 | Promotional vignette. |
| Monday Nitro — Conseco Fieldhouse, Indianapolis, Indiana | 8 November 1999 | Live debut: Rhodes floated towards the ring using a suspension rig, then abandoned the persona during an in-ring worked-shoot promo, comparing his outfit to Uncle Fester. |

SE7EN did not wrestle a documented match under this persona; Rhodes subsequently competed under his own name. The two AI-generated images are proposed CAW/alternate-attire concepts informed by period photographs and broadcast footage, not implemented game assets. Costume details that are obscured in archival footage are artistic approximations.

**Functional costume attributes — proposed powerhouse and encumbrance mechanics:** Costumes should provide tactical advantages as well as disadvantages, rather than being purely cosmetic. Inspired by Rhodes's estimate of his 50 lb (22.7 kg) coat, SE7EN's heavy leather jacket/cloak could turn him into a slower but more powerful wrestler, dealing greater damage and resisting impacts at the expense of mobility, stamina and recovery.

| Gameplay attribute | Proposed modifier |
| --- | ---: |
| Punch damage | +20% |
| Grapple damage | +15% |
| Running attack damage | +25% |
| Damage resistance | +15% |
| Knockdown resistance | +20% |
| Walking speed | −15% |
| Running speed | −25% |
| Attack speed | −10% |
| Stamina consumption | +25% |
| Stamina recovery rate | −20% |
| Ground recovery speed | −15% |
| Grapple escape speed | −15% |
| Climbing speed | −25% |

These are illustrative balancing targets relative to standard attire, not implemented or tested values. Offensive bonuses are an intentional arcade gameplay abstraction, not a literal physical consequence of clothing weight.

| Costume type | Advantages | Disadvantages |
| --- | --- | --- |
| Heavy leather cloak | Power, protection and impact damage | Reduced speed and stamina |
| Leather jacket | Moderate protection and impact damage | Reduced mobility |
| Lightweight wrestling attire | Speed, agility and recovery | Less protection |
| Heavy boots | Increased kicking damage | Reduced running speed |
| Padded clothing / armour | Damage absorption | Increased fatigue |
| Gloves | Increased punching effectiveness | Potentially reduced grappling ability |
| Straitjacket | Restrains an opponent when applied | Restricted punching, grappling and blocking for wearer |

- Progressive fatigue during sustained activity and slower recovery between exertions.
- Optional mid-match jacket/cloak removal restores mobility and stamina recovery but sacrifices powerhouse and protection bonuses.
- Removable clothing could become usable weapons.
- Individual CAW clothing parts could contribute stackable, bounded modifiers; track equipment weight separately from wrestler body weight.
- Each of a wrestler's four costumes could offer a distinct gameplay style without permanently altering base attributes.
- Greater difficulty climbing ladders, scaffolding and backstage objects.
- CPU wrestlers could adapt their tactics to their own and opponents' attire; identical rules apply to human and CPU wrestlers.
- Optional Match Rules setting: **Costume Attributes / Encumbrance — Off / Arcade / Realistic**, preserving original gameplay when disabled. Arcade could enable offensive bonuses, while Realistic could emphasise weight, protection and movement restrictions.
- Extend the system to CAW clothing, accessories and other character concepts such as RoboCop, and share the restrictive-equipment system with the proposed straitjacket match variants below.

The 50 lb figure is a historical personal estimate rather than an independently measured weight. These mechanics are a future design proposal; no gameplay code has been changed.

**Straitjacket Caged Heat — historical match inspiration:** At WCW Mayhem on 26 November 2000, Scott Steiner defeated Booker T by technical submission with the Steiner Recliner to win the WCW World Heavyweight Championship. A straitjacket was suspended inside the enclosed steel cage as optional equipment; pinfall or submission remained the victory conditions. Booker T put the jacket on Steiner, but Steiner broke free. WCW also staged a dedicated straitjacket match between Steiner and Kevin Nash on Monday Nitro, 31 July 2000.

For RECOMP, this suggests extending costume encumbrance beyond weight to a separate restrictive-equipment state: limited arm-based attacks, blocking, grappling and climbing; reduced escape and recovery capabilities; and an equipment escape mechanic. A proposed Caged Heat variant could feature a retrievable straitjacket, while a separate straitjacket match variant could use equipment application as its objective. These are proposed game mechanics, not implemented features.

Historical references: [Mayhem 2000 match recap](https://wcwin2000.wordpress.com/2014/03/22/mayhem-2000-november-26th-2000/), [Caged Heat rules and match discussion](https://forums.prowrestlingonly.com/topic/45554-2000-11-26-wcw-mayhem-booker-t-vs-scott-steiner-caged-heat/), [WCW Nitro 2000 results](https://thehistoryofwwe.com/wcw-monday-nitro-2000/).

*Unofficial fan theory: Could SE7EN actually be Len Goodman in disguise? After all, nobody delivered a more convincing “SEVEN!”*

Historical references: [September vignette archive](https://forums.prowrestlingonly.com/topic/29373-1999-09-27-wcw-nitro-seven-vignette/), [October promotional footage](https://www.youtube.com/watch?v=SDTbGrq94yk), [8 November 1999 Nitro recap](https://ddtdigest.com/updates/1999111m.htm), [debut recap and venue](https://kbwrestlingreviews.com/2015/04/01/monday-nitro-november-8-1999-holy-sweet-mother-of-goodness/).

## Proposed multi-level cage matches

![WCW multi-level cage variants — Tower of Doom, Doomsday Cage and Triple Cage](WCW%20Multi-Level%20Cage%20Variants%20Compared%20%281%29.png)

AI-generated arena concepts, not implemented gameplay. Backstage Assault already features climbing physics and character climbing animations that could be reused and adapted for cage walls and vertical traversal. Multi-level collision, ladder alignment, trapdoors, cage sway, AI navigation and match-specific rules still require development and testing.

| Cage | Historical event | Rules |
| --- | --- | --- |
| Tower of Doom | NWA Great American Bash — July 10, 1988 | Two teams of five enter the upper cage at intervals. Wrestlers descend through timed trapdoor openings and escape through the bottom cage; the first team to get all members out wins. |
| Doomsday Cage | WCW Uncensored — March 24, 1996 | Hulk Hogan and Randy Savage battle successive groups of opponents in a multi-level handicap gauntlet, progressing from the top down. The original match ultimately ended with a pinfall. |
| Triple Cage | WCW Slamboree — May 7, 2000 | Three-way championship match: climb from the ring through the middle hardcore cage and upper guitar cage to retrieve the suspended championship belt. |
| Triple Cage (WarGames 2000: Russo's Revenge) | WCW Monday Nitro — September 4, 2000 | Modified multi-participant championship match: retrieve the belt from above and escape through the bottom cage with it. |

The Tower of Doom concept uses lightweight tubular framing, angled ladders and visible structural sway inspired by the original footage. The Doomsday Cage uses a rectangular scaffold-like tower with fighting compartments, while the Triple Cage uses progressively smaller heavy-truss enclosures. Historical dimensions and exact access geometry remain approximate.

## Proposed WCW World War 3 — Three-Ring Battle Royal

![WCW World War 3 (1995) — editable Blender arena mockup](WCW_World_War_3_1995_west_arena_mockup.jpg)

*Original 3D arena concept rendered from the revised editable Blender model, inspired by the 1995 event. The three staggered rings, central seating section, short entrance tunnel, open barricaded entrance aisle and clear fighting areas are proposed arena features, not a verified architectural survey or implemented gameplay.*

### Additional World War 3 arena mockups

**Entrance stage and illuminated ramp concept**

![WCW World War 3 — entrance stage and three-ring arena concept](download%20%2837%29.png)

**Arena floor and entrance aisle concept**

![WCW World War 3 — three-ring arena and entrance aisle concept](download%20%2839%29.png)

*Additional concept artwork exploring alternative staging and presentation; not archival photographs or implemented gameplay. Their ring layouts differ from the editable 1995 Blender reconstruction above.*

### Real-life WCW World War 3 events (1995–1998)

World Championship Wrestling held four annual World War 3 pay-per-views in November from 1995 to 1998. The signature match was a **60-man battle royal fought across three wrestling rings**, with **20 wrestlers assigned to each ring** (60 divided by 3). Unlike a Royal Rumble with timed arrivals, the standard World War 3 format began with all competitors already in their assigned rings. As eliminations reduced the field, surviving wrestlers moved into the designated central ring for the final phase. The last remaining wrestler won.

| Event | Date | Venue | Advertised entrants | Starting allocation (standard format) | Winner | Prize |
| --- | --- | --- | ---: | --- | --- | --- |
| World War 3 1995 | 26 November 1995 | Norfolk Scope, Norfolk, Virginia | 60 | 20 / 20 / 20 | Randy Savage | Vacant WCW World Heavyweight Championship |
| World War 3 1996 | 24 November 1996 | Norfolk Scope, Norfolk, Virginia | 60 | 20 / 20 / 20 | The Giant | Future WCW World Heavyweight Championship match |
| World War 3 1997 | 23 November 1997 | The Palace of Auburn Hills, Auburn Hills, Michigan | 60 | 20 / 20 / 20 scheduled; 59 actually started | Scott Hall | Future WCW World Heavyweight Championship match |
| WCW/nWo World War 3 1998 | 22 November 1998 | The Palace of Auburn Hills, Auburn Hills, Michigan | 60 | 20 / 20 / 20 | Kevin Nash | WCW World Heavyweight Championship match at Starrcade 1998 |

**1997 exception:** Kevin Nash was originally scheduled to enter but did not appear at the opening bell. Only 59 wrestlers began the match; Hollywood Hulk Hogan later entered as the surprise 60th participant. Nash subsequently interfered disguised as Sting. The precise ring-by-ring allocation of the 59 opening competitors has not been independently verified, so the table distinguishes the scheduled 20-per-ring format from the actual opening total.

In the original format, elimination involved going over the top rope and touching the arena floor with both feet. The 1997 version permitted eliminations through or beneath the ropes as well, and 1998 also allowed pinfalls and submissions. The 1995 and 1996 formats consolidated the remaining 30 wrestlers into one ring; the 1998 version consolidated at 20 remaining. The 1997 consolidation threshold differs between retrospective accounts, so it is not specified here.

Historical references: [WWE retrospective with William Regal](https://www.wwe.com/inside/wcw/regal-relives-world-war-3), [event dates and venues](https://www.thesmackdownhotel.com/events-results/ppv-history?show=world-war-3), [historical match results](https://www.prowrestlinghistory.com/supercards/usa/wcw/ww3.html), [1995 rules review](https://wrestlingrecaps.com/2011/01/22/wcw-world-war-3-1995-11261995/), [1996 rules review](https://411mania.com/wrestling/leightys-retro-review-wcw-world-war-3-1996/), [1997 review and late entrant](https://itrwrestling.com/features/every-world-war-3-event-ranked/), [1997 broadcast recap](https://www.cagesideseats.com/wwe/2015/10/10/9493401/wcw-world-war-3-1997-results-live-blog-scott-hall), [1998 contemporary report](https://slamwrestling.net/report/nash-dominates-ww3/) and [1998 rules review](https://tjrwrestling.net/review/wcw-world-war-3-1998-review/).

### Proposed gameplay implementation

- Three simultaneously active rings, each initially accommodating up to 20 wrestlers for the authentic full 60-participant format.
- Configurable elimination rules, ring assignment and consolidation thresholds, including historical rule variants.
- Continuous AI navigation, ring-to-ring transfers, ropes, collision and off-ring fighting areas.
- Multi-ring camera coverage and a remaining-wrestlers counter.

**Status:** Arena and match-type concept only. Supporting 60 simultaneous wrestlers, expanded memory/VRAM budgets, AI, collision, camera handling and the match logic require separate implementation and performance verification.

## Proposed WarGames — The Match Beyond

WarGames was devised by Dusty Rhodes for Jim Crockett Promotions and debuted during the NWA Great American Bash tour at The Omni in Atlanta on **4 July 1987**. Its signature arena was a **single roofed steel cage spanning two adjacent wrestling rings**. The classic version was a team elimination-free surrender contest rather than a cage-escape match. The standard opening period was five minutes, followed by alternating team entries typically every two minutes; one side gained the first temporary numbers advantage through a coin toss. Only once all competitors entered did **The Match Beyond** begin, with victory decided by submission or surrender rather than pinfall or escaping the cage.

### Historical WarGames events — NWA/JCP and WCW

| Date | Event | Historical significance |
| --- | --- | --- |
| 4 July 1987 | NWA Great American Bash, Atlanta | First WarGames: Dusty Rhodes, Nikita Koloff, the Road Warriors and Paul Ellering vs. the Four Horsemen and J.J. Dillon. Further 1987 tour matches followed. |
| June–August 1988 | NWA Great American Bash tour | Repeated touring WarGames matches, often involving Dusty Rhodes, the Road Warriors, Sting, Lex Luger, Nikita Koloff and the Horsemen. |
| 23 July 1989 | Great American Bash | Road Warriors, Midnight Express and Steve Williams vs. Fabulous Freebirds and Samoan SWAT Team; additional touring encounters followed. |
| 24 February 1991 | WCW WrestleWar | Sting, Brian Pillman and the Steiner Brothers vs. Ric Flair, Barry Windham, Sid Vicious and Larry Zbyszko. Additional house-show WarGames matches occurred that summer. |
| 17 May 1992 | WCW WrestleWar | Sting's Squadron vs. the Dangerous Alliance, regarded as a classic example of the original format. |
| 19 September 1993 | WCW Fall Brawl | Sting, British Bulldog, Dustin Rhodes and Shockmaster vs. Vader, Sid Vicious and Harlem Heat. |
| 18 September 1994 | WCW Fall Brawl | Dusty and Dustin Rhodes and the Nasty Boys vs. Terry Funk, Arn Anderson, Bunkhouse Buck and Col. Robert Parker. |
| 17 September 1995 | WCW Fall Brawl | Hulkamaniacs vs. Dungeon of Doom. |
| 15 September 1996 | WCW Fall Brawl | Team WCW vs. the nWo during the Sting impersonation storyline. |
| 14 September 1997 | WCW Fall Brawl | Four Horsemen vs. nWo, featuring Curt Hennig's betrayal. |
| 13 September 1998 | WCW Fall Brawl | Three-team version: WCW vs. nWo Hollywood vs. nWo Wolfpac. Unlike the original, pinfalls counted. |
| 4 September 2000 | WCW Monday Nitro — WarGames 2000: Russo's Revenge | Final WCW-branded version. Used a **three-level cage**, not the original double-ring cage; the WCW championship had to be retrieved from above and carried out of the structure. |

**Proposed game implementation (not yet functional):** reuse original Backstage Assault movement, climbing and collision systems where feasible, but build dedicated linked-ring navigation, steel-mesh and roof collision, timed cage-door entry, 4v4 and 5v5 team assignment, entry-order scheduling, starting-side advantage, and submission/surrender victory states. Include distinct historical rule presets for **Classic 1987–1997**, **Three-Team 1998**, and **Triple-Cage 2000**. Multiple AI-controlled wrestlers, camera visibility through cage mesh, roof clearance and simultaneous combat will require additional engine work. These are proposed enhancements, **not content verified to exist on the original PS1 disc**.

Historical references: [WWE's WarGames history](https://www.wwe.com/classics/complete-history-wargames) and [chronology of WCW/NWA WarGames events](https://wrestlingheadlines.com/wcw-wwe-wargames-match-history/). Note that the WWE retrospective mistakenly calls the final 2000 match an October event; the Nitro episode was **4 September 2000**.

### Additional uploaded visual references

The following images were uploaded alongside the latest frontend sheets. Their individual subjects have not yet been independently verified.

| Reference 1 | Reference 2 | Reference 3 |
| --- | --- | --- |
| ![Uploaded reference 1](download%20%2832%29.png) | ![Uploaded reference 2](download%20%2833%29.png) | ![Uploaded reference 3](e61a7b44-3a41-48dc-879d-7698694d2d7c.png) |

## Proposed Scaffold Match

![1991 WCW Scaffold Match — AI-generated arena concept](1991%20WCW%20Scaffold%20Showdown.png)

Unlike a conventional wrestling match or steel cage match, the Scaffold Match takes place on a narrow elevated wooden platform suspended above the ring. The 1991 design features a continuous wooden fighting surface on a shallow steel lattice frame, thin scaffold towers, overhead suspension cables near both ends and small guarded landing platforms. The central fighting surface has no protective railings. Its suspended construction allows the platform to sway and shake, introducing balance, height and environmental movement as unique gameplay challenges.

### Match rule variants

| Variant | Victory condition |
| --- | --- |
| Classic Scaffold Match | Force the opponent off the elevated platform. In tag-team matches, eliminate the opposing team. |
| Capture the Flag | Retrieve the opposing team's flag and return it to your own end of the scaffold. Throwing an opponent off is not required. |

### Historical NWA / WCW events

| Event | Date | Participants | Variant |
| --- | --- | --- | --- |
| NWA Starrcade: Night of the Skywalkers | November 27, 1986 | The Road Warriors vs. The Midnight Express | Classic |
| NWA Starrcade | November 26, 1987 | The Rock 'n' Roll Express vs. The Midnight Express | Classic |
| WCW The Great American Bash | July 14, 1991 | Bobby Eaton & P.N. News vs. Stunning Steve Austin & Terrance Taylor | Capture the Flag |

The 1986 and 1987 events were promoted by Jim Crockett Promotions during its NWA era, before Ted Turner's 1988 acquisition. The 1991 match took place during WCW's NWA-affiliated era. [Historical footage of the 1991 match](https://www.wwe.com/videos/bobby-eaton-pn-news-vs-steve-ausin-terry-taylor-scaffold-match-the-great-american-bash-1991).

### Proposed gameplay physics

Existing Backstage Assault climbing and falling animations could be adapted for scaffold traversal. The wooden deck and steel base would move together as a suspended rigid body, with sway, pitch and roll responding to wrestler movement and impacts. Balance recovery, edge hanging, moving-platform collision, AI navigation and both victory conditions require new development and testing.

The illustration is AI-generated concept artwork inspired by the 1991 footage, not implemented gameplay. Exact historical dimensions and suspension attachment geometry remain approximate.

## Proposed expansion — WCW Mayhem crossover roster

Future research only; not implemented. Combine the 1999 and 2000 PlayStation rosters while preserving the original Backstage Assault roster and saves. References: [WCW Mayhem RECOMP](https://github.com/dotGrx/WCW-Mayhem-RECOMP) (technical reference, no original game data included) and [Mayhem roster reference](https://www.wcwsite.com/video-games/wcw-mayhem). The following is a planning inventory, not a verified extraction of Mayhem's internal roster.

### Candidate additions

- Randy Savage, Rick Steiner, Ernest Miller, Curt Hennig, Barry Windham, Bobby Duncum Jr., Kenny Kaos, Bobby Eaton, Bobby Blaze, Horace Hogan, Scott Norton.
- Arn Anderson, Chris Benoit, Dean Malenko, Steve McMichael, Eddie Guerrero, Juventud Guerrera, Chris Jericho, Psychosis, Chavo Guerrero Jr., Alex Wright, Kaz Hayashi, Lash LeRoux, Lizmark Jr., Prince Iaukea, Raven, Perry Saturn, Mean Gene Okerlund, Sonny Onoo.
- Alternate personas: Wolfpac Sting and Wrath (already represented as Sting and Brian Clark respectively).
- Further Mayhem availability checks: Vincent, Kendall Windham, Scotty Riggs, Meng, The Barbarian, Steven Regal, Lenny Lane, Lodi. Do not assume these are all present until checked against the disc.

Final roster size is undetermined until candidate identities, asset availability, alternate personas and engine limits are verified.

### Factions and historical lineups

| Group | Combined-roster opportunity |
| --- | --- |
| The Radicalz (WWF) | Benoit, Guerrero, Malenko, Saturn |
| The Revolution | Shane Douglas, Asya, Benoit, Malenko, Saturn |
| Filthy Animals | Konnan, Rey Mysterio Jr., Kidman, Guerrero, Juventud, Torrie Wilson, Disco Inferno; Tygress needs separate assets |
| nWo Wolfpac | Nash, Savage, Sting, Luger, Konnan; Hennig for early lineup; Rick Rude needs separate assets |
| nWo Hollywood | Hogan, Hall, Steiner, Bischoff, Bagwell, Norton, Stevie Ray, Horace, Adams, Hennig, Elizabeth; Vincent to verify; The Giant, Rude, The Disciple and other historical members need separate assets |
| nWo B-Team | Stevie Ray, Norton, Adams, Horace, Vincent (verify Vincent) |
| nWo Elite | Hogan, Nash, Hall, Steiner, Luger, Bagwell, Elizabeth; historical variants |
| nWo 2000 | Bret Hart, Jarrett, Nash, Hall, Steiner, Ron and Don Harris (already available) |
| Original nWo | Founders already available; add historical members where available; The Giant, Syxx, Ted DiBiase, nWo Sting and others require separate research |
| Four Horsemen | Ric Flair, Benoit, Malenko, McMichael and Arn Anderson (manager; period-specific lineups) |
| West Texas Rednecks | Hennig, Barry Windham, Duncum Jr.; Kendall Windham to verify |
| Jersey Triad | DDP, Bigelow, Kanyon (already available) |
| Raven's Flock | Raven, Saturn, Kidman; additional members such as Sick Boy and Reese need separate research |
| Dungeon of Doom / Millionaire's Club / First Family | Partial historical lineups; additional members and assets required |

### Tag teams

| Team | Members / requirements |
| --- | --- |
| Outsiders | Hall and Nash |
| Harlem Heat | Booker T and Stevie Ray |
| Steiner Brothers | Rick and Scott Steiner |
| American Males | Bagwell and Scotty Riggs (verify Riggs) |
| Faces of Fear | Meng and The Barbarian (verify both) |
| Blue Bloods | Steven Regal and Bobby Eaton (verify Regal) |
| Dancing Fools | Alex Wright and Disco Inferno |
| West Hollywood Blondes | Lenny Lane and Lodi (verify both) |
| Windham Brothers | Barry and Kendall (verify Kendall) |
| Enforcers | Arn Anderson and Larry Zbyszko (additional assets for Larry) |
| Fire and Ice | Scott Norton and Ice Train (additional assets for Ice Train) |
| KroniK | Brian Adams and Bryan Clark |
| Mamalukes | Big Vito and Johnny the Bull |
| Harris Brothers | Ron and Don Harris |
| Insiders | Nash and DDP |
| Impact Players | Lance Storm and Justin Credible (additional assets for Justin) |
| Thrillseekers | Lance Storm and Chris Jericho |
| Jersey Triad pairings | DDP, Kanyon and Bigelow |
| Hollywood Blonds | Steve Austin and Brian Pillman (separate assets required) |

### Alternate attire and presentation

Explore period-specific WCW, WWF and ECW personas: Hollywood Hogan, Razor Ramon (Hall), Diesel (Nash), Crush (Adams), Adam Bomb/Wrath (Clark), Y2J (Jericho), Latino Heat (Guerrero), Wolfpac Sting, Hitman Bret Hart, and period variants of Raven, Saturn and Lance Storm. Alex Wright (Das Wunderkind/Berlyn) is distinct from Paul Wight (The Giant/Big Show). Consider faction logos, black/white, red/black and silver/black nWo attire, portraits, entrance graphics, music and FMVs where legally available. Alternate attire should not consume new wrestler IDs unnecessarily.

### Engineering and compatibility research

- Compare original Mayhem and Backstage Assault archive formats, wrestler records, resource codes, portraits, model meshes, textures, skeletons, animations, move sets, audio and FMVs. Check actual file names and formats rather than assuming compatibility.
- Audit the existing 64-record roster limit, selection grids, ID widths, unlock bitfields, AI, collision, move assignments, faction/tag-team selection and save serialization before expanding.
- Preserve original IDs, six custom slots and existing memory-card compatibility; consider an opt-in extended roster and versioned save format.
- Prototype one imported character first, verify rendering, animation, gameplay and unlock behavior, then expand incrementally. Test missing resources and fallback paths.
- Use locally extracted assets from the user's own legally obtained discs; do not distribute original Mayhem game data. Mayhem's repository excludes its generated game code and disc assets, so binary-level compatibility is not established.

## Legal / distribution

This fan research project is not affiliated with Sony, WCW, WWE, Kodiak Interactive, or original rights holders. No PlayStation game disc, BIN/CUE or licensed BIOS is distributed here. Selected original graphics reference sheets are included for research; rights remain with their respective owners. The generated C source is derived from analysis of the game executable and may be subject to the game's original copyright; public redistribution requires an independent rights assessment. No licence is asserted over third-party game content. PSXRecomp and its runtime are subject to **PolyForm Noncommercial 1.0.0**. SDL3 and OpenBIOS have their respective licences. The upstream [WCW-Mayhem-RECOMP](https://github.com/dotGrx/WCW-Mayhem-RECOMP) project is credited as a technical reference; this repository does not imply its authors endorse this port.
