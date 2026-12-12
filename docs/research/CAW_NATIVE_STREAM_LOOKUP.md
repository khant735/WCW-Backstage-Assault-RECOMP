# Native CAW streaming lookup

Verified against original FLUFF.OVR at base 800B1B20 and original CAW_PSX.BIG.
800E91E8 reads count at a0+0, compares two 32-bit words at a1+0/+4 against
records at a0+4+i*16. On match writes record +8 to *a2 and +12 to *a3,
returns 1; on failure zeros both outputs and returns 0 (800E9260–9270).

800E9274 calls 80072320, reads big-endian count at returned header+8,
allocates count*16+4 at 800E92EC, stores count at allocation+0.
All 1622 original CAW_PSX.BIG direct filenames have unique first eight
bytes (case-sensitive raw bytes). Table size for that count is 25956 bytes.

Caller 800E9DC0 passes directory pointer from 801124A8, filename in s2,
offset output 80112284 and size output 80112278. On success calls
800649D8("caw_psx.big",1,100,0) and stores result at 80112270.
Before this fallback, 800E9CE8 searches parent 8011229C, and 800E9D54
searches parent 801124C0 via 80071520; successful lookups call 8007178C
and store returned pointer at 80112280. Existing live trace correlates
these parent pointers with skin and costume archives respectively.
This is static evidence of lookup priority, not proof of individual
runtime selections. The complete downstream read and wrestler.bin
consumer remain unresolved. No additional gameplay capture required
for these findings.
