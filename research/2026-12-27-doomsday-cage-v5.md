# WCW Uncensored 1996 — Doomsday Cage V5 arena-layout reconstruction (2026-12-27)

V5 is an original static layout reconstruction of the historical wrestling event, building on the user's existing V4 geometry. It is not a copy of a game level or a native Backstage Assault V3O asset. Both a standalone updated cage and a separate expanded arena proxy are included.

## Historical evidence and assumptions

The user's additional frontal archival photograph shows the cage at the end of a straight grey walkway, silver metal crowd-control barricades on both sides, yellow ring ropes, blue ring apron, lighting fixtures in front of the cage, mesh walls/decks and exterior scaffold landings. The user indicates that the conventional ring was at the other end of the walkway, nearer the entrance stage and TitanTron, and that entrants walked past the conventional ring on their way to the cage.

The separate ring arrangement was independently corroborated during V4 research in [TJR Wrestling](https://tjrwrestling.net/review/a-collective-review-of-wcw-uncensored-1996-doomsday-cage-by-lance-augustine/) and [411Mania](https://411mania.com/wrestling/leightys-retro-review-wcw-uncensored-1996/). The additional photograph corroborates the central aisle and rail appearance but does not itself show the other ring or stage; the precise stage appearance, approach side, seating positions, ring distance, lighting placement, cage dimensions and walkway width remain provisional. A blank, unbranded generic screen stands in for the TitanTron; we do not claim that its actual appearance is established.

The V4 cage structure and stair proportions are retained instead of inventing unmeasured changes from one perspective. The V4 side doorway and single step are also retained; the photographs do not establish their precise position. The arena proxy includes simplified empty seating tiers and a floor, not the actual venue shell, crowd, event graphics or complete lighting rig.

## New features

- Ring 1: conventional ring at Z5000, between the stage and cage.
- Ring 2: Doomsday Cage at Z0, V4 geometry preserved.
- Entrance stage: Z7950, open entrance portal, generic overhead screen, ramp to floor.
- Dark walkway passes the +X side of Ring 1, turns into the central aisle, and continues around the side of the cage to the retained +X single entry step.
- Silver physical modeled crowd-control barricades: X +/-810, Z1550..3550; five panels per side with individual vertical bars, rails and feet.
- Yellow ropes and blue apron on both rings. Colours are visible on the cage in the reference; applying the same scheme to Ring 1 is an estimate.
- Six simplified lighting fixtures in front of the cage; their dimensions and exact count are estimates.
- Two five-row empty spectator seating proxies. No crowd textures or venue-specific architecture claimed.

## Geometry and validation

| Export | Vertices | Quad faces | GLB triangles | GLB meshes |
|---|---:|---:|---:|---:|
| Standalone cage | 6168 | 3362 | 6724 | 10 |
| Complete arena proxy | 8120 | 4702 | 9404 | 20 |

Both packs contain 13 PTL slots; the original six embedded TIM payloads and PNGs are byte-identical to V4. Seven new 8-bit 64x64 TIM/PNG materials support yellow ropes, blue apron, grey floor, stage, blank display, seating and barriers. The standalone retains the common palette even when some slots are unused. No cage vertices, stair geometry or step faces were changed. Ring apron and rope face packets were retextured without changing topology.

P3O structural reread, embedded PTL offsets and original TIM byte comparison, OBJ/MTL references, and GLB header, buffers, index and triangle counts passed. Both GLBs independently imported and instantiated in Godot 4.8. The arena GLB was rendered in Blender 4.3.2, and the walkway plan is generated from the recorded layout. A 607-sample coarse face-AABB route clearance proxy (140 unit footprint; Y475..735; excludes the step and actual walking surfaces) found zero overlaps. This is not a collision or gameplay test.

The expanded arena is an estimated 10,400 x 12,500 unit floor proxy. The two ring centres remain separated by 5,000 model units, not measured real-world distance. All direction and scale assumptions are editable and documented in validation.json.

## Reproduce

Extract the unchanged nested V4 ZIP into V4_DIR. From this V5 archive, run:
```
python source/build_v5.py V4_DIR V5_DIR
python source/check_route.py V5_DIR
python source/render_plan.py V5_DIR
blender -b --factory-startup --python source/render_blender.py -- V5_DIR
```
Python 3.10+, numpy, Pillow and matplotlib. Blender is used for mesh-based previews; the Godot check script can run in a project containing both GLBs.

V4 is included as an unchanged ZIP (SHA-256 5427c6d1a09b3bc8af2cd896f113c52c7fa82c1178e353e741e9095750c31bd7). V3 is also preserved inside that archive. No native game collision, animated TitanTron, match rules, arena loading, crowd or actual wrestler traversal has been implemented or verified.
