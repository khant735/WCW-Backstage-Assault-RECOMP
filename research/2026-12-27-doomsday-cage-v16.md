# WCW Uncensored 1996 — Doomsday Cage V16 (27 December 2026)

## Assets
- V15 preserved. Its complete original P3O vertex and face arrays are exact prefixes of V16, with unchanged materials, primary/alternate UV packets, PNG maps, HD source maps and native PTL bytes.
- Full arena: the six V15 floor light fixtures retain their geometry and positions; each base and head owns a distinct GLB/OBJ group. Standalone: those same six fixtures are copied from the full arena. Four estimated scaffold fixtures are appended to both models. All ten heads have individual pivots and beam emitters. The two-ring layout, steps, cage, railings, seating, stage and canvases are unchanged.
- Standalone 7,493 vertices / 4,323 quads; arena 10,792 vertices / 6,635 quads. Standard and HD GLB and OBJ/MTL included.
- User photographs and match screenshots show coloured lighting close to the floor and scaffolding. The historical source listing is [official WCW full event](https://www.youtube.com/watch?v=NnTkBOQJ9Co); available image search identifies a multi-colour illuminated cage (https://www.sportskeeda.com/wwe/6-gimmick-some-lovin-the-doomsday-cage-match). Playback was not independently inspected. Fixture counts/positions on the scaffold, fixture depth and exact lighting choreography remain estimates; the four units are adjustable PC additions, not confirmed historical replicas.

## Asset Viewer
Import matching V16 .p3o and .ptl through External Assets / Arenas. Keep same-stem .lights in the same directory as the P3O. Viewer validates face count and FNV-1a-32 asset hash; rig data does not modify the original P3O or PTL.
Use F9 > Graphics > Arena lighting: enable, animate/pause, synchronize, visible beams, RGB cycle/white/blue-gold/red-purple presets, speed, intensity, haze and reset. Beam opacity uses screen-space stippling; RGB surface lighting is an approximate face-centroid cone effect, without real shadow maps or physical volumetric scattering. Preview-only head vertex duplication prevents changing the stationary base; camera bounds use the immutable bind model. Native renderer source changes use shared scene prep for Vulkan, OpenGL, D3D11/12 and software. Tested software and GPU draw stream locally; hardware runtime FPS not measured. Animation timer target 34 ms (~30 FPS).
GitHub: https://github.com/khant735/WCW-Mayhem-Save-Editor/commit/31adc5ea2442089554bb3e3ae8d9a361aca2d97c
Windows workflow: https://github.com/khant735/WCW-Mayhem-Save-Editor/actions/runs/52085688132

## Previews
- v16_native_lighting_30fps.mp4: three-second silent software-rendered animation, 90 frames at 30 FPS (offline render, not live FPS).
- v16_native_software_preview.png: actual C++ software renderer output.
- Three Blender rendered frames and animated_lighting_preview.blend: illustrative true Blender spotlights/volume, keyframed heads and lights, distinct from native stippled preview.

## Verification
P3O/PTL, OBJ/MTL and standard/HD GLBs structurally validated; all four GLBs instantiated in Godot 4.8. Native synthetic and actual asset lighting tests and GPU scene/OBJ/mipmap regressions passed. Archive contains report, logs, source, and preview files. V15 not overwritten. No PS1 runtime animated lighting, PS1 VRAM budget verification, native fixture physics or playable PPF repair claimed.

## Downloads
- [V16 asset ZIP](https://drive.google.com/file/d/1RYl7JTsteGoY6WalTuylsL33o7g4XfgX/view?usp=drivesdk) — SHA-256 `0b29a91496c9219d47ccc07bf19f7a012012ce2d8552450eb1cfa5264be3591e`
- [30 FPS offline native lighting preview](https://drive.google.com/file/d/1k8-e1YtMyqgPQzNs6ghMbTEbfoit8hTc/view?usp=drivesdk)
- [Native software render still](https://drive.google.com/file/d/10Iyz5w9wYUBYSBYMuGGSi_SPUGHq62Zj/view?usp=drivesdk)

## Windows CI result
Windows build and test job and Vulkan shader compilation/validation both passed for commit `31adc5ea2442089554bb3e3ae8d9a361aca2d97c`. [Download WCW-Mayhem-Native-Windows](https://github.com/khant735/WCW-Mayhem-Save-Editor/actions/runs/52085688132) from the workflow artifacts. The CI result does not establish GPU runtime FPS on the user's hardware.
