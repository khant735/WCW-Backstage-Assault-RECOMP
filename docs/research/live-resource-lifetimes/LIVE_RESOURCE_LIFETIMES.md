# Live resource lifetime correlation — 2026-12-12

Evidence: user-provided paired resource/device CSV capture from RECOMP build
#313 (run 48918974180), 63,863 resource rows, 628,190 I/O rows, frames 14–56,868.
Raw captures and original game payloads are not committed. SHA-256 fingerprints
of the inputs are in `live-caw-sessions.json`. The tool analyzes metadata only.

## Method and confidence

`tools/correlate_archive_lifetimes.py` pairs 80071E80 (entry), 80071EDC
(after allocator returns), and 80071F08 (after read) in trace order, requiring
V0 at allocation to equal S0 at post-read. The generated C for 80071E80 shows
A2 loaded from descriptor +8 at 80071ED0, then the call to 8006FFF8; the
return is stored in S0 at 80071EDC and passed to the read at 80071EF4.
248 complete pairs, no pairing warnings. The callback at 80091C80 remains
zero in the captured resource observations; 80071F2C was not observed.

Compare allocation size with indexed stored member size and require every
intersecting 2048-byte logical sector to have a successful backing read
and delivery during the inclusive allocation-to-post frame window. This is a
**candidate**, even if unique: frame ordering is shared but sub-frame ordering
is not; delivered reads may include read-ahead. The direct-member index covers
3,041 entries. Nested members are not treated as direct physical extents.
The 5, 1622 and 399 direct directory rows for CAW_DATA, CAW_PSX and DATA
respectively were separately compared to the supplied original binary directories
and all matched. Other metadata follows the repository's previously audited index.

Source allocation release is the first subsequent observed 80070268 call with
A0 equal to the allocation address, unless the address is seen reused first.
A free call is not proof of the lifetime of a copied/decoded model, pose,
texture or animation. Neither the successful return of every directory
lookup nor arbitrary untraced heap allocation returns are recorded.

## Results across all indexed archives

- 234/248 loads match size and complete delivered sector coverage; 229 have
  exactly one candidate, 5 have multiple candidates, 14 have none.
- 228 of the 234 matched loads have an observed matching free call; 6 do not.
- Unique candidates by extension: PSH 146, CAT 21, BSE 19, BIG 18, V3O 11,
  PFN 7, PCH 5, BIN 2. Counts are load occurrences, not distinct names.
- See `live-member-candidates.csv` for each candidate, RAM pointer, byte size,
  frame interval, exact indexed LBA span, release and child lookup counts.
  Multiple rows for one allocation mean ambiguity, not multiple loads.
- Existing `analyze_resource_trace.py` reports 60,705 paired completed CD
  DMAs, 48,323,384 bytes moved, 176,407 paired GPU uploads, one superseded
  upload begin, 22,966 rectangle copies and 6,999 shared frames.
  Correct actual disc-root sector counts: DATA.BIG 4,569 (not 11,022);
  FLUFF.OVR 588 (not 637); CAW_PSX.BIG 10,308, CAW_DATA.BIG 177,
  COSTUMES.BIG 74, GAME.OVR 407. Earlier hand-selected ranges included
  adjacent files; the full index uses actual end-exclusive extents.

## Filename-verified CAW path

Raw FLUFF.OVR SHA-256 and CAW_DATA.BIG SHA-256 match the indexed originals.
Using the verified raw overlay base 800B1B20, the strings at 800BA388,
800BA394, 800BA3A0, 800BA3B0 and 800BA3D8 are respectively cawbin.big,
cawhead.bin, cawgroup.bin, cawcolor.bin and cawcobin.big. The actual raw
CAW_DATA directory places cawbin.big at +0x1B560, length 16,214.
Its cawcobin.big child is at parent +0x1CE0. The combined wrestler.bin
is a different top-level member at +0xA2E8 length 70,260.
The initial 80071FB8 call from 800ED5B4 explicitly names cawbin.big,
the allocation has the corresponding 16,214-byte descriptor, and all five
sessions have the four named lookups using that exact allocated pointer.
The nested ordinal lookup from 800EDA5C uses the expected parent+0x1CE0
pointer and the actual ordinal directory. The cleanup call 800ED614 uses
the same pointer. This verifies the native CAW path, not just an LBA collision.

| Load | Post-read | RAM | Preset ordinal(s) | Matching free |
|---:|---:|---|---|---:|
| 2962 | 2966 | 8016E678 | 30 (frame 2973) | 8743 |
| 9033 | 9038 | 8016E678 | 17 (9355) | 9451 |
| 14809 | 14814 | 8016E678 | none observed | 15037 |
| 16662 | 16667 | 80165EC8 | 30 (16675) | 16806 |
| 41541 | 41546 | 80166118 | 30 (41554) | 41617 |

The direct ordinal records are cawco030.bin and cawco017.bin. The trace
does not include the subsequent slot argument; unique size/sector
candidates for COSTUMES.BIG in four sessions are costu300.big,
costu172.big, costu301.big and costu301.big, consistent with ordinal
and the previously established 10*group+slot formula. These slot identities
remain candidates. This evidence **does not** establish any native use of
wrestler.bin; its overlapping disc sector reads can arise from read-ahead.
The active named consumer uses the split preset resources instead.

## Animation/source lifetime and model examples

Fourteen consecutive unique CAT candidates during frames 9655–14786 have
the same matching free caller 800BCEB8; each except the last is freed in
the same frame as the next catalogue's allocation. The last is freed at
14786. This is strong evidence of move-preview catalogue replacement, not
proof of the packed animation decoder or pose state lifetime.

| Candidate | Allocation | Post-read | RAM | Free |
|---|---:|---:|---|---:|
| USOS0.cat | 9655 | 9660 | 801EFFE0 | 9840 |
| GRP2GRP0.cat | 9840 | 9851 | 801E93B0 | 10159 |
| TAUNT4.cat | 13978 | 13983 | 801F04C0 | 14322 |
| GRP2GRP7.cat | 14322 | 14332 | 801EA448 | 14786 |
| BASE.cat | 16808 | 16842 | 801BC070 | 16844 |
| JJ.cat | 16852 | 16878 | 801C6C88 | 16879 |
| caw31.v3o | 17113 | 17128 | 801902F8 | 22722 |
| caw31.v3o | 41926 | 41941 | 80190338 | 54894 |
| hair11.v3o | 41941 | 41944 | 801A11F0 | 41944 |

The two caw31.v3o source allocations survive substantially longer than
the neighbouring hair allocations. The original 800234D0 caller releases
both model candidates, while 8001A87C releases the hair candidates.
IDLE, BASE and JJ catalogue source allocations can be released quickly after
reading; that does not mean animation data is absent from other buffers.

## PUP and graphics follow-up

The exact archive-parent pointer makes 1,080 named lookup attempts from
800E9D5C attributable to four candidate COSTUMES.BIG/costu*.big allocations;
760 from 800E9CF0 point into the four candidate CAW_DATA/skint_01.big
allocations. These are attempts, not successful PUP resolutions.
The held parent arcs are released at session cleanup as detailed in the CSV.
The 1,622 CAW_PSX PUP extents include 680 members overlapping any delivered
sector in the capture, 650 with all extent sectors observed at some point.
Neither statistic counts actual selected PUP files. Filename buffer values,
resolved member offsets/sizes and the native streaming lookup at 800E91E8
are not in the existing logs. A further opt-in hook at that lookup's return
and at the post-lookup block of 80071520 would resolve those ambiguities.
VRAM rectangles alone do not identify texture source pixels or formats.

## Reproduce

From repository root with Python 3.9+ (no third-party dependencies):

```sh
python tools/correlate_archive_lifetimes.py --resource /path/to/wcw-resource-trace.csv --io /path/to/wcw-resource-io-trace.csv --caw-data /path/to/CAW_DATA.BIG --fluff /path/to/FLUFF.OVR > member-lifetime-report.json
python tools/test_archive_lifetime_correlation.py
```

Without the two original CAW/FLUFF files, the tool reports size/sector
candidates but omits filename-verified CAW sessions. Five synthetic regression
tests passed, plus the actual paired capture and original directory comparisons.
No executable or GUI modifications in this checkpoint.
