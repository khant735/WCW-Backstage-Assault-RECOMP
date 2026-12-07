#ifndef WCW_HEAP_STATS_H
#define WCW_HEAP_STATS_H
#include <stdint.h>

/* SLUS-01274 primary EA RAM pool; verified against retail RAM captures. */
typedef struct {
    uint32_t arena_bytes, used_bytes, free_bytes, overhead_bytes;
    uint32_t used_blocks, free_blocks, largest_free, above_2m_blocks;
    uint32_t highest_used_header;
} WcwHeapStats;

typedef uint32_t (*WcwHeapRead)(uint32_t address);

/* Read only, at an emulator-thread safe point. Never trust guest pointers. */
static inline int wcw_heap_scan(WcwHeapRead read, uint32_t ram, WcwHeapStats *out)
{
    const uint32_t base = 0x80114590u;
    if (ram != 0x200000u && ram != 0x800000u && ram != 0x1000000u) return 0;
    const uint32_t limit = 0x80000000u + ram - 0x2020u;
    WcwHeapStats s = {0};
    if (read(0x800B0220u) != base + 16 ||
        read(base + 16) != 0x004D4152u ||
        read(base + 24) != base) return 0;
    /* The primary heap may deliberately remain at the stock 2 MiB ceiling
       even when the machine exposes more RAM. Validate its actual sentinel. */
    const uint32_t end = read(base + 28);
    if (end <= base || end > limit || (end & 3u)) return 0;
    s.arena_bytes = end + 32 - base;
    uint32_t p = base, prev = 0;
    for (uint32_t n = 0; n < 100000u; ++n) {
        uint32_t flags = read(p), size = read(p+4), next = read(p+8);
        if (read(p+12) != prev) return 0;
        if (p == end) {
            if (flags != 0x8010424Du || size || next) return 0;
            s.overhead_bytes = s.arena_bytes - s.used_bytes - s.free_bytes;
            *out = s;
            return 1;
        }
        if (next <= p || next > end || (next & 3) ||
            next - p < 16 || size > next - p - 16) return 0;
        uint32_t magic = flags & 0xffffu;
        if (p == base) {
            if (flags != 0x8000424Du || size != 0x40u) return 0;
        } else if (magic == 0x4246u) {
            s.free_bytes += size;
            ++s.free_blocks;
            if (size > s.largest_free) s.largest_free = size;
        } else if (magic == 0x424Du) {
            s.used_bytes += size;
            ++s.used_blocks;
            s.highest_used_header = p;
            if (p >= 0x80200000u) ++s.above_2m_blocks;
        } else return 0;
        prev = p;
        p = next;
    }
    return 0;
}
#endif
