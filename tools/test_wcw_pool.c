#include "wcw_heap_stats.h"
#undef NDEBUG
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
static uint8_t *ram;
static int alias;
static uint32_t read_ram(uint32_t address) {
    uint32_t off=address&0x1fffffffu, value;
    if (alias) off &= 0x1fffffu;
    assert(off<=0x1000000u-4);
    memcpy(&value,ram+off,4);
    return value;
}
int main(void) {
    ram=(uint8_t*)calloc(1,0x1000000u); assert(ram);
    WcwPool p={WCW_POOL_LO};
    assert(!wcw_pool_alloc(&p,0,64));
    assert(!wcw_pool_alloc(&p,32,3));
    assert(!wcw_pool_alloc(&p,UINT32_MAX,64));
    assert(wcw_pool_alloc(&p,1,1)==0x80900000u);
    assert(wcw_pool_alloc(&p,4,64)==0x80900040u);
    p.cursor=WCW_POOL_LO;
    assert(wcw_pool_alloc(&p,WCW_POOL_BYTES,64)==0x80900000u);
    assert(!wcw_pool_alloc(&p,1,64));
    assert(wcw_pool_probe(ram,0x800000u,1,read_ram)==2);
    assert(wcw_pool_probe(ram,0x1000000u,0,read_ram)==2);
    ram[WCW_POOL_LO+123]=42;
    assert(wcw_pool_nonzero_pages(ram,WCW_POOL_LO,WCW_POOL_HI)==1);
    assert(wcw_pool_probe(ram,0x1000000u,1,read_ram)==2);
    assert(ram[WCW_POOL_LO+123]==42);
    ram[WCW_POOL_LO+123]=0;
    ram[0x100000u]=99;
    assert(wcw_pool_probe(ram,0x1000000u,1,read_ram)==1);
    assert(wcw_pool_nonzero_pages(ram,WCW_POOL_LO,WCW_POOL_HI)==0);
    assert(ram[0x100000u]==99);
    alias=1;
    assert(wcw_pool_probe(ram,0x1000000u,1,read_ram)==3);
    assert(wcw_pool_nonzero_pages(ram,WCW_POOL_LO,WCW_POOL_HI)==0);
    free(ram); puts("WCW pool tests passed"); return 0;
}
