#ifndef WCW_HEAP_STATS_H
#define WCW_HEAP_STATS_H
#include <stdint.h>
#include <string.h>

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
/* Experimental, not reserved yet: 1 MiB guard at each end of upper 8 MiB.
 * Observe nonzero pages first; zeros are evidence, not proof of ownership. */
#define WCW_POOL_LO 0x00900000u
#define WCW_POOL_HI 0x00f00000u
#define WCW_POOL_BYTES (WCW_POOL_HI-WCW_POOL_LO)
#define WCW_POOL_PAGE 4096u
#define WCW_POOL_TEXTURE_BYTES (256u*256u*2u)
typedef struct { uint32_t cursor; } WcwPool;
static inline uint32_t wcw_pool_alloc(WcwPool *p, uint32_t bytes, uint32_t align)
{
    if (!bytes || !align || align > WCW_POOL_PAGE || (align & (align-1u)) ||
        p->cursor < WCW_POOL_LO || p->cursor > WCW_POOL_HI) return 0;
    const uint32_t start=(p->cursor+align-1u)&~(align-1u);
    if (start > WCW_POOL_HI || bytes > WCW_POOL_HI-start) return 0;
    p->cursor=start+bytes;
    return 0x80000000u+start;
}
static inline uint32_t wcw_pool_nonzero_pages(const uint8_t *ram, uint32_t lo, uint32_t hi)
{
    static const uint8_t zero[WCW_POOL_PAGE]={0};
    uint32_t pages=0;
    for (uint32_t off=lo; off<hi; off+=WCW_POOL_PAGE)
        if (memcmp(ram+off,zero,WCW_POOL_PAGE)) ++pages;
    return pages;
}
/* One emulation-thread safe point only. No persistent claims, no DMA, no
 * guest code executes between temporary marker placement and restoration.
 * Eight independent maximum-size 16-bit texture-size buffers are modeled.
 * Test the first/last word of each via the actual guest read path.
 * 0=not requested, 1=pass, 2=unsafe/unavailable, 3=mapping mismatch. */
static inline unsigned wcw_pool_probe(uint8_t *ram, uint32_t live_bytes,
                                     int stock_heap, WcwHeapRead read)
{
    if (!ram || live_bytes!=0x1000000u || !stock_heap ||
        wcw_pool_nonzero_pages(ram,WCW_POOL_LO,WCW_POOL_HI)) return 2;
    WcwPool p={WCW_POOL_LO};
    uint32_t addr[16], saved[16], marker[16], low[16];
    for (unsigned i=0;i<8;++i) {
        uint32_t base=wcw_pool_alloc(&p,WCW_POOL_TEXTURE_BYTES,64);
        if (!base) return 3;
        addr[2*i]=base; addr[2*i+1]=base+WCW_POOL_TEXTURE_BYTES-4;
    }
    for (unsigned i=0;i<16;++i) {
        uint32_t off=addr[i]-0x80000000u;
        memcpy(&saved[i],ram+off,4);
        marker[i]=0x57c00000u+i*0x101u+1;
        low[i]=read(0x80000000u+(off&0x1fffffu));
    }
    for (unsigned i=0;i<16;++i)
        memcpy(ram+(addr[i]-0x80000000u),&marker[i],4);
    unsigned result=1;
    for (unsigned i=0;i<16;++i) {
        uint32_t off=addr[i]-0x80000000u;
        if (read(addr[i])!=marker[i] || read(addr[i]+0x20000000u)!=marker[i] ||
            read(0x80000000u+(off&0x1fffffu))!=low[i]) result=3;
    }
    for (unsigned i=0;i<16;++i)
        memcpy(ram+(addr[i]-0x80000000u),&saved[i],4);
    return result;
}
/* Persistent synthetic allocation stress test (NOT game-owned asset memory).
 * Eight 128 KiB buffers, full-word deterministic patterns, checked at safe
 * points. Fail closed: a conflict never broad-clears memory. */
#define WCW_RESIDENT_COUNT 8u
#define WCW_RESIDENT_BYTES (WCW_RESIDENT_COUNT*WCW_POOL_TEXTURE_BYTES)
#define WCW_RESIDENT_LIMIT_MS 120000u
enum { WCW_RES_IDLE=0, WCW_RES_ACTIVE=1, WCW_RES_RELEASED=2,
       WCW_RES_REFUSED=3, WCW_RES_CONFLICT=4, WCW_RES_EXPIRED=5 };
typedef void (*WcwPoolWrite)(uint32_t address, uint32_t value);
typedef struct {
    uint32_t status, checks, bad_offset;
    uint64_t start_ms, elapsed_ms;
    uint32_t expected[WCW_RESIDENT_BYTES/4u];
} WcwResident;

static inline uint32_t wcw_resident_pattern(uint32_t i)
{
    /* Varying deterministic data; every byte nonzero, no real assets. */
    uint32_t x=(i+1u)*0x9e3779b1u;
    return x | 0x01010101u;
}
static inline void wcw_resident_abandon(WcwResident *r)
{
    if (r->status==WCW_RES_ACTIVE) r->status=WCW_RES_CONFLICT;
}
static inline int wcw_resident_check(WcwResident *r, const uint8_t *ram,
                                     uint32_t live, int safe, uint64_t now)
{
    if (r->status!=WCW_RES_ACTIVE) return 0;
    r->elapsed_ms=now>=r->start_ms ? now-r->start_ms : 0;
    if (!safe || !ram || live!=0x1000000u || now<r->start_ms) {
        wcw_resident_abandon(r); return 0;
    }
    ++r->checks;
    if (memcmp(ram+WCW_POOL_LO,r->expected,WCW_RESIDENT_BYTES)) {
        for (uint32_t i=0;i<WCW_RESIDENT_BYTES/4u;++i) {
            uint32_t observed;
            memcpy(&observed,ram+WCW_POOL_LO+4u*i,4);
            if (observed!=r->expected[i]) { r->bad_offset=WCW_POOL_LO+4u*i; break; }
        }
        wcw_resident_abandon(r); return 0;
    }
    if (wcw_pool_nonzero_pages(ram,WCW_POOL_LO+WCW_RESIDENT_BYTES,WCW_POOL_HI)) {
        r->bad_offset=WCW_POOL_LO+WCW_RESIDENT_BYTES;
        wcw_resident_abandon(r); return 0;
    }
    return 1;
}
static inline int wcw_resident_start(WcwResident *r, uint8_t *ram,
    uint32_t live, int safe, uint64_t now, WcwHeapRead read, WcwPoolWrite write)
{
    if (r->status==WCW_RES_ACTIVE || r->status==WCW_RES_CONFLICT) return 0;
    r->status=WCW_RES_REFUSED; r->checks=0; r->bad_offset=0; r->elapsed_ms=0;
    if (!safe || wcw_pool_probe(ram,live,safe,read)!=1) return 0;
    WcwPool pool={WCW_POOL_LO};
    for (uint32_t i=0;i<WCW_RESIDENT_COUNT;++i) {
        uint32_t addr=wcw_pool_alloc(&pool,WCW_POOL_TEXTURE_BYTES,64);
        if (addr!=0x80000000u+WCW_POOL_LO+i*WCW_POOL_TEXTURE_BYTES) return 0;
    }
    for (uint32_t i=0;i<WCW_RESIDENT_BYTES/4u;++i)
        r->expected[i]=wcw_resident_pattern(i);
    r->status=WCW_RES_ACTIVE; r->start_ms=now;
    for (uint32_t i=0;i<WCW_RESIDENT_BYTES/4u;++i)
        write(0x80000000u+WCW_POOL_LO+4u*i,r->expected[i]);
    return wcw_resident_check(r,ram,live,safe,now);
}
static inline int wcw_resident_release(WcwResident *r, uint8_t *ram,
    uint32_t live, int safe, uint64_t now, WcwPoolWrite write, int expired)
{
    if (!wcw_resident_check(r,ram,live,safe,now)) return 0;
    for (uint32_t i=0;i<WCW_RESIDENT_BYTES/4u;++i)
        write(0x80000000u+WCW_POOL_LO+4u*i,0);
    if (wcw_pool_nonzero_pages(ram,WCW_POOL_LO,WCW_POOL_HI)) {
        wcw_resident_abandon(r); return 0;
    }
    r->status=expired ? WCW_RES_EXPIRED : WCW_RES_RELEASED;
    return 1;
}
#endif
