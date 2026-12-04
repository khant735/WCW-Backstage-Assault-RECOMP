# Native asset decoder research checkpoint — 2026-12-04

Purpose: decode every nested asset format and reconstruct wrestler/CAW costumes. Resume from this document rather than repeating completed audits.

## Verified from generated/SLUS_012.74_full_33.c
- 80070980 reads unsigned big-endian integers; 800709B8 completes BE24, 800709C8 completes BE16, 8007099C handles BE32.
- 80071440 detects C0 FB (1), BIGF (2), otherwise 0. BIG4 not established.
- 800714A8 directory boundary: C0FB BE16 at +2 plus 4; BIGF BE32 at +12.
- 80071858 count-like field: C0FB BE16 at +4; BIGF BE32 at +8.
- 80071520 directory lookup by name or zero-based index. C0FB starts +6, entry BE24 offset, BE24 second field (likely stored size), NUL filename. BIGF starts +16, entry BE32 offset, BE32 second field, NUL filename. Advance by filename length +7 or +9 respectively.
- 80071940 ASCII case-insensitive comparison.
- 80071700 offset by name; 8007173C pointer by index; 8007178C pointer by name. Payload address = containing archive base + offset.
- 800717CC resolves comma-separated names to pointer array.
- 800718CC likely filename retrieval by index; verify.
- Names are research labels, not original symbols.

## Recovered prior research (not independently revalidated in this session)
- Five archives investigated, 7,104 entries, 5,955 RefPack resources reported; 13 archives remaining. Recover inventory before treating counts as independently reproducible.
- Jeff Jarrett ID 30, costume archives costu300.big through costu303.big.
- Compression dispatcher 80065AE0; size reader 80065C04; RefPack candidate 80066EF8; alternative decoder candidates 800675C8, 80065FA0, 80065D84, 80066BE0.
- Reported header families 10/11, 18/19, 30/31, 32/33, 34/35, 46/47, 4A/4B. Exact dispatch mapping requires source verification.
- RefPack command ranges 00–7F short, 80–BF medium, C0–DF long, E0–FB literals, FC–FF final literals/stop. Overlapping copy verification outstanding.
- Resource opening 8006A930; descriptor stride 48 bytes, handle high-byte index reported.
- Overlay sources generated/overlays_static_0000.c and _0001.c (~25 MB each). Candidate resource/model functions 800BF390, 800C0E88, 800C6C80, 800E90F4. Callback 80091C80 assignment unresolved. Match definitions, not forward declarations.
- Reference: https://problemkaputt.de/psxspx-cdrom-file-compression-ea-methods.htm

## Resume here
1. Recover existing inventory and decoder work; do not restart signature discovery.
2. Verify dispatcher mapping and RefPack overlapping copies against native instructions; implement and test.
3. Implement remaining compression families, using bounded input/output and synthetic and original asset tests.
4. Recursively inventory remaining archives with Filelist.txt, preserve parent-relative offsets and unknown signatures.
5. Trace PUP/SHPP, geometry, UV, palette and costume resource paths.
6. Integrate validated implementations into Save Editor.

No claim of completed extractor, original asset validation in this session, or verified geometry decoding. Update this checkpoint after each substantial milestone.

## Superseding checkpoint: triple conversation retrieval, latest substantive milestone 22:25 UTC
Earlier resume list above is historical, not the current starting point. Recovered prior assistant reports, not independently rerun tests:
- 7,104 entries, 261 nested BIGs, 11 extensions, 367 standalone PSH. RefPack 5,955/5,955 decoded: 5,879 PUP (all SHPP at +0x310), 64 BIN, 12 PAL. Five archives investigated, 13 remaining reported.
- Inventory artifacts WCW_payload_audit.csv and audit_payloads.py.
- Huffman 30/32/34 FB native algorithms reported recovered; BPE 12/12 native and 7/7 MIPS tests; RLE 16/16 MIPS; DXT1 1000/1000 blocks and 7/7 textures.
- Dispatcher 80065AE0, size 80065C04, RefPack 80066EF8, DXT1 800675C8, Huffman 80065FA0, BPE 80065D84, RLE 80066BE0. Jump table 800130A0, 59 entries/236 bytes, raw entries still pending. Reported signature second byte FB or 32; standalone RLE 31. Exact 18 FB and extended header mapping pending.
- 22:16 universal package ea_universal_decoder.zip, 32/32 synthetic tests reported: ea_universal.py, ea_archive_reference.py, ea_huffman_reference.py, ea_bpe_reference.py, ea_rle_reference.py, ea_dxt_reference.py, test_ea_universal.py. Recover actual bytes; real-disc integration pending.
- 22:18 Save Editor source audit: src/WCWSaveEditor.py already contains decode_refpack (Stage74), BIGF/BIG4 parsing, nested extraction, BIN/CUE, embedded Filelist, SHPP processing, PUP palette and CAW material binding. C0FB not found in inspected implementation; PUP mask runtime order unverified. Existing code must be reused. See https://github.com/khant735/WCW-Backstage-Assault-Save-Editor
- 22:21 V3O geometry reported mapped: 8-byte vertices, 40-byte triangles, 52-byte quads, dual index encodings, half-texel UV correction/vertical inversion, two reference texture pages.
- 22:25 latest unfinished task: scan 57 generated C shards for native V3O loader instruction patterns, candidate offsets 02/04/06/08, 18/1C/24, 38. Scan not executed; no verified loader address. Group-joint assignments, hierarchy, matrices, translations, stationary pose, normals/lighting unresolved.

Current priorities: recover actual prior artifacts; verify raw jump table and real-disc universal decoder; execute V3O scan; reconcile both repos and remaining archive inventory. Do not restart completed work. Conversation retrieval is not exhaustive and reported tests are not fresh validation.

## V3O main executable scan completed
All 57 numbered generated/SLUS_012.74_full_00.c through _56.c inspected across batches. Heuristic: MIPS LH/LHU/LW instructions with offsets 02,04,06,08,18,1C,24,38 on common base register, generally >=4 matches including 18 and 1C, excluding stack pointer in later batches. Early 10–12 used stricter threshold; rescan for consistent ranking if needed. Overlay files not scanned. Candidates (not verified loader): 800448E0 (7), 80046340 (6), 80019FE8 (6), 8007058C (6), 8008220C (6), 8004370C (5), 800457F4 (5), 8006C860 (5). 80019FE8 inspected: signed halfword coordinate comparisons, 8-byte stride, 12-byte descriptor iteration, 40-byte stride, calls 80019AE8/80019BDC/80040C80; likely geometry combination candidate, not proven skeletal loader. Save Editor export_native_v3o_candidate already handles local-space geometry, group descriptors and UVs; third descriptor word unused. Next inspect strongest candidates and callers, then overlay model paths; do not repeat main shard scan except targeted consistency checks. No runtime or editor code changed.
