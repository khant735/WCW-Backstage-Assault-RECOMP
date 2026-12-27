# WCW Uncensored 1996 — Doomsday Cage V4 (2026-12-27)

Two independent static exports based on the user's V3 Ground Floor Fix archive. The new step is a historically motivated correction, not an independently measured replica. This is a real-event reconstruction for future game development, not a native Backstage Assault game asset or playable match.

## Evidence and certainty

- **Archival stills inspected:** [Sportskeeda's Doomsday Cage article](https://www.sportskeeda.com/wwe/6-gimmick-some-lovin-the-doomsday-cage-match) includes broadcast stills of the stacked fencing and external scaffolds. They corroborate the broad cage architecture; neither supplied search still clearly reveals the lower entrance step or both rings at once.
- **Two rings corroborated:** [TJR Wrestling, 2020](https://tjrwrestling.net/review/a-collective-review-of-wcw-uncensored-1996-doomsday-cage-by-lance-augustine/) identifies a separate cage ring down the aisle. [411Mania's review](https://411mania.com/wrestling/leightys-retro-review-wcw-uncensored-1996/) distinguishes the main ring and the caged structure; [Wrestling20yrs retrospective](https://www.wrestling20yrs.com/blog/wcw-uncensored-1996-review) also describes the return to the ring below the cage. [WWE Classics](https://www.wwe.com/classics/wcw/favorite-uncensored-matches) provides event context.
- **Entry step:** user observation from the original event footage: a single raised step on one side of the base cage, not conventional multi-tread ringside steps. User identifies Lex Luger's entrance and Hogan/Savage's departure as reference moments. The step count and one-sided requirement are accepted from the user; no independent visual measurement was possible.
- **Footage reference:** [WWE full-event archival video](https://www.youtube.com/watch?v=NnTkBOQJ9Co). The browser returned a YouTube error instead of playback; no independently inspected footage frames or timestamps are claimed.
- **Estimates:** +X doorway selection, step size and material, ring scales, parallel orientation, longitudinal spacing, floor extent, and the prior V3 geometry all remain unmeasured. No architectural floor plan, real-world unit conversion or event-specific arena shell is asserted.

## Changes

| Item | V4 |
| --- | --- |
| Ground entrance | One black steel rectangular step connecting the existing +X cage doorway with the ring apron |
| Step dimensions | X 750..1150, Z -190..190; height 65 model units; floor Y395, step Y460, mat Y525 |
| Other base door | Existing V3 door retained, without an equivalent step; historical door count not confirmed |
| V3 geometry | All 6,160 vertices and 3,356 quads unchanged, including seven static door leaves, 12 flights, upper wooden landings and middle divider |
| Second ring | Exact duplicate of the V3 provisional ring only, at Z+5000; no adjacent cage; mat-edge gap 3500 units |
| Arena floor | Simple rectangular floor proxy (not stage, crowd, barricades, lighting or building) |

Standalone export omits arena floor; the host floor must remain at Y395. The separate two-ring scene includes the shared flat floor. Both P3Os preserve the source coordinate system. The inserted step uses the existing blacksteel texture; amber in previews is diagnostic only.

## Files

- standalone/: doomsday_cage_v4.p3o/.ptl, .obj/.mtl, .glb and six PNG textures.
- arena/: uncensored_1996_two_ring_v4.p3o/.ptl, .obj/.mtl, .glb and six PNG textures.
- previews/: rendered mesh overview, entrance cutaway and side section, two-ring mesh and plan.
- source/: reproducible non-destructive V4 builder and preview renderer; original format helpers.
- preserved_v3/: original archive, byte-for-byte, SHA-256 4755af04a8fa882834b13078d870974cc89213e912811381e7837ad39d088153.
- validation.json: counts, source hashes, estimated dimensions and named GLB nodes.

## Validation

| Format | Standalone | Two-ring |
| --- | ---: | ---: |
| P3O vertices | 6168 | 6312 |
| P3O / OBJ quads | 3362 | 3470 |
| GLB triangles | 6724 | 6940 |
| Named GLB meshes | 9 | 11 |
| PTL materials | 6 | 6 |

P3O independently reread with exact vertex, packet and material comparison; PTL TIM offsets and extents checked; all six PNGs and the complete PTL byte-identical to V3. OBJ vertex/UV indices checked. GLB headers, buffer ranges and indices checked; both scenes independently imported and instantiated in Godot 4.8 headless. The seven doors retain separate nodes and pivots; the step and second ring are separate nodes. No native runtime collision, climbing, rope interaction, door interaction or match rules were tested. V3 had solid mesh decks and this revision makes no change to historical trapdoor assumptions. No claim of functional trapdoors.

## Reproduction

Extract preserved_v3/WCW_Doomsday_Cage_V3_Ground_Floor_Fix.zip to a separate folder, then run:
```
python source/build_v4.py /path/to/extracted-v3 /path/to/new-output
mkdir -p /path/to/new-output/previews
python source/render_v4.py /path/to/new-output
```
Python 3.10+, numpy, matplotlib. Godot 4.8 used for cross-tool validation. Model colours in PNGs are simplified for inspection.

V3 is unchanged. Google Drive and Library searches did not return a V3 result; the original ZIP was recovered from prior local project work. GitHub's earlier public README documents the initial mockup; original V3 ZIP publication there was not established.
