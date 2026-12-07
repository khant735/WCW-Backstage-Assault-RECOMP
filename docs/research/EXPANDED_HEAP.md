# Experimental 8 MiB main RAM / game heap expansion (SLUS-01274)

**Status:** static patch and framework validation passed; the user reported that OpenBIOS boots to the main menu and gameplay in 8 MiB mode. Full stress testing and measured performance comparison are still pending. Default remains stock retail RAM.

## Identified EA arena allocator

The original USA executable identity is recorded in [SLUS_EXECUTABLE_AUDIT.md](SLUS_EXECUTABLE_AUDIT.md). The generated main executable code and six independent retail 2 MiB RAM captures (four Jeff Jarrett CAW costumes, Kevin Nash/Big Sexy, and in-game Jeff Jarrett/Kevin Nash) agree on the following:

- Main initialization (0x80018588) sets up the EA allocator at 0x800185BC–0x800185DC, calling 0x8006F748 with a0 = base, a1 = size.
- Base is (0x80114193 & ~3) + 0x400 = 0x80114590. This retains the overlay and executable layout; the loaded image ends at 0x80114800, but its zero-initialized tail is reused at runtime.
- Ceiling (exclusive) is 0x801FE000, making the original arena span 957,040 bytes (0xE9A70). The allocator's internal metadata consumes some of this span.
- The allocator wrapper calls 0x8006FC10; it constructs headers and records the pool at 0x800B0220. All six retail captures contain 0x801145A0 at 0x800B0220 and 0x800B0224; the pool header at 0x801145A8 contains 0x80114590 and the end sentinel at 0x801145AC contains 0x801FDFE0.
- The executable header initially specifies stack 0x801FFFF0; early startup then loads 0x00800000 from 0x80013738 and ORs 0x80000000 into SP (0x80800000, an exclusive upper bound). Retail RAM mirrors the top of the fourth bank back to the first bank. With true 8 MiB mapping, the same startup stack is at the top of actual 8 MiB RAM. Preserve 8 KiB between 0x807FE000 and 0x80800000; do not enlarge the arena past this ceiling.
- Another initializer at 0x8006F7BC already uses 0x807FE000 at 0x8006F7D4, but has a different base and is reached by separate wrappers. It is not the observed primary startup allocator; leave it unchanged. Its other call paths are not validated.

| Region (exclusive end) | Start | End |
|---|---:|---:|
| Main executable image | 0x80010000 | 0x80114800 |
| FLUFF.OVR file-backed range | 0x800B1B20 | 0x801137C8 |
| GAME.OVR file-backed range | 0x800B1B20 | 0x8011418C |
| Original initialized game arena | 0x80114590 | 0x801FE000 |
| Proposed expanded arena | 0x80114590 | 0x807FE000 |
| Reserved stack region in expanded mode | 0x807FE000 | 0x80800000 |

The overlays share an address range rather than being simultaneously resident. No relocation or overlay byte edits are proposed.

## Patch

| | Original | Experimental |
|---|---|---|
| Guest instruction address | 0x800185BC | same |
| SLUS file offset (including 0x800-byte PS-X EXE header) | 0x8DBC | same |
| MIPS word | 0x3C05801F | 0x3C05807F |
| Little-endian bytes | 1F 80 05 3C | 7F 80 05 3C |
| Instruction | lui a1, 0x801F | lui a1, 0x807F |
| Following ORI (unchanged) | ori a1, a1, 0xE000 | same |
| Arena span | 957,040 bytes | 7,248,496 bytes |
| Increase | | 6,291,456 bytes (6 MiB) |

A bounded original-instruction guard covers the full argument setup and call. No indiscriminate 2 MiB constant replacement: the scan of generated overlay code finds 0x00200000 used in flag ORs, arithmetic and other contexts; apparent 0x80800000 constants form the arithmetic multiplier 0x80808081. The main executable occurrence of 0x001FFFFF at 0x8006361C is in a routine with exponent/mantissa-style arithmetic, not the startup heap. These hits are not evidence of additional RAM ceilings. This scan cannot prove that all indirect pointer calculations, DMA buffers, subsystems or overlays work in the new map.

## Native RECOMP test

The new default-off package `wcw.enhancement.expanded-heap` declares the pinned framework's `psx.enhancement.8mb-ram/8mb-ram` feature as a requirement. Its main_exe patch is installed before the game entry point; changed instructions execute through the framework's dirty-code path, so no hand edits to generated C are necessary. The native startup gate checks the actual mounted `SLUS_012.74`: exact file size, PS-X EXE header layout, stack setup and stack table, full 36-byte allocator call site, and both allocator entry sequences. All guarded instruction words match six retail RAM captures. A differing full-file SHA-256 is logged but no longer rejects an otherwise matching heap layout. Package version 1.0.1 replaces 1.0.0, preserving existing feature selections; pinned 1.0.0 selections are migrated when the corrected bundled package is present. Startup logs report the selected manifest origin, path and target constraints, and Windows packaging checks that the shipped manifest matches the source. A missing executable or any guarded difference is refused before RAM activation; the normal runtime patch guard remains in place.

For a package-enabled build, quit the game. In `mods/state.toml` (beside the EXE), add this section to the existing **format_version = 2** state, or change the existing feature entry if already present. Do not overwrite other selections or duplicate entries. If no state file exists, create it with `format_version = 2` on its first line.

```toml
[[feature]]
package_id = "wcw.enhancement.expanded-heap"
id = "expanded-heap"
enabled = true
```

A fresh start is required. If startup fails, run `Launch_Heap_Diagnostic.cmd` and inspect or send `wcw-heap-boot.log` (including the exit code). Try with the feature disabled too to distinguish a general startup failure from the experimental memory mode. Use original, unpatched disc files (do not also apply the DuckStation binary patch to the RECOMP disc). Set enabled = false or remove only the feature entry to return to the default. Do not load 2 MiB save states into 8 MiB mode, or vice versa; keep independent states and back up memory cards. An Advanced Options GUI toggle is not implemented in this prototype.

## DuckStation test

Use only your original, legally obtained USA disc file. With Python 3.11 or newer from the repository root:

```sh
python tools/expanded_heap_patch.py path/to/SLUS_012.74 path/to/SLUS_012.74.8mb
```

Unlike the native disc-layout gate, the standalone DuckStation tool still checks the prior audited SHA-256 and the exact 36-byte instruction sequence, writes a separate output (refuses to overwrite), and leaves the original untouched. Replace the executable with the output in a separate test copy of your disc image, retaining its original filename and layout. Enable DuckStation's 8 MB RAM/development console option before booting, and start from a cold boot rather than a save state. Never use the modified executable with retail 2 MiB mirroring.

## Verification

- `python tools/test_expanded_heap_patch.py`: three tests passed, including the single-byte change, full context guard, rejection of unexpected executables, arithmetic and stack reserve. Passing retail snapshots as arguments confirmed their live header and call-site bytes (six passed).
- Pinned PSXRecomp revision 8077e71098ce0347d7d41d267630bc856816cf77: compiled and ran `test_psx_ram_runtime_map.c` with real memory, DMA and savestate code; 2 and 8 MiB map tests passed, including state-size mismatch rejection.
- Isolated framework manifest resolver exercised disabled/enabled/disabled, implicit activation of the 8 MiB package, patch address and byte, mismatched game ID and the original hash-based target rejection.
- Native startup preflight regression tests cover an ISO without a loose EXE, an unrelated byte change, modified allocator instruction, changed stack header and disabled mode. The uncompressed ISO runtime test suite uses real ISO parsing; CHD decoding is stubbed in the local test.
- Full in-game test still required. Full original executable/overlay binaries were not mounted during this audit; the instruction bytes were independently corroborated by RAM dumps and committed generated code.

During play testing, verify the same pool pointer and new sentinel (expected 0x807FDFE0 at 0x801145AC). Verify real allocations above 0x80200000 and their contents, nonaliasing of the four banks, cold boot, menus, CAW, loading each overlay, entrances, match transitions and returning to the menu. Exercise repeated allocate/free, memory-card save/load, GPU DMA, audio/streaming, and save states. Check both 2 MiB and 8 MiB modes for regressions. If allocation metadata or pointers are wrong, switch off and diagnose rather than enlarge further.

Expanded main RAM does not expand PS1 VRAM/SPU RAM, fixed player arrays, the CPU budget, or the game's original match limits.

## OpenBIOS-only A/B benchmark

In the Windows build, start the game normally with OpenBIOS. Press F8, then
**RAM / Heap Benchmark** in Advanced Options (or open AdvancedOptions.exe
alongside the running game). The read-only monitor polls once per second on
localhost:4370. It rejects a non-OpenBIOS backend and an uninitialized or
inconsistent allocator chain. The live RAM size is measured, not inferred
from the checkbox or a requested configuration.

1. Cold boot with the expanded-heap feature disabled; verify **2 MiB** on the
   monitor. Start CSV at the menu. Use the stage selector to mark menu, CAW,
   match loading, gameplay and returning to menu. Use the same wrestlers,
   arena, costumes, settings and sequence of actions and run for the same time.
2. Stop CSV, quit the game, enable the expanded-heap feature (see state.toml
   above), then cold boot again. Verify **8 MiB**. Start a new CSV and repeat.
   Keep save states separate, and do not change BIOS, renderer or speed settings.
3. Compare per-stage peak allocated payload, minimum free payload, largest
   free block and peak count of allocated headers beyond 0x80200000. A
   nonzero above-boundary count is direct evidence of real allocation in
   expanded RAM; additional free capacity alone does not mean the game used it.
   Also compare observed loading time, stability and emulated frames/sec.
   Emulated frames/sec is not renderer FPS. Loading time is approximate from
   stage marks; samples are periodic, not per-allocation high-water marks.

CSV files are timestamped and saved alongside the executable. Gaps are
recorded when a sample cannot be verified; no memory values are fabricated.
The monitor stops recording on a detected RAM-mode change or frame counter
reset. Close the benchmark before restarting the game. The metric is for the
primary EA allocator, excluding stack, static data, VRAM and SPU RAM.
Header-address counts do not count allocations whose payload crosses the
2 MiB boundary while the header remains below it.

Local scanner verification: synthetic 8 MiB chain with an allocated block
at 0x80200000, incorrect RAM size and cyclic chain rejection; all six retail
RAM dumps accepted. CAW free payload was 61,912–77,448 bytes; in-game capture
free payload was 80,024 bytes. Live expanded-heap samples still need to be
collected on Windows.
