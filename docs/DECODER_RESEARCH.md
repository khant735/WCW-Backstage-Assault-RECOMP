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
