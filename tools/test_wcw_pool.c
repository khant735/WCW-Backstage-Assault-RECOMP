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
static void write_ram(uint32_t address,uint32_t value) {
    uint32_t off=address&0x1fffffffu;
    assert(off>=WCW_POOL_LO && off+4<=WCW_POOL_HI);
    memcpy(ram+off,&value,4);
}
static void resident_tests(void) {
    WcwResident *r=calloc(1,sizeof(*r)); assert(r);
    assert(!wcw_resident_start(r,ram,0x800000u,1,10,read_ram,write_ram));
    assert(r->status==WCW_RES_REFUSED);
    assert(!wcw_resident_start(r,ram,0x1000000u,0,10,read_ram,write_ram));
    assert(wcw_resident_start(r,ram,0x1000000u,1,100,read_ram,write_ram));
    assert(r->status==WCW_RES_ACTIVE && r->checks==1);
    assert(wcw_pool_nonzero_pages(ram,WCW_POOL_LO,WCW_POOL_HI)==256);
    assert(wcw_resident_check(r,ram,0x1000000u,1,1100));
    assert(r->elapsed_ms==1000 && r->checks==2);
    assert(!wcw_resident_start(r,ram,0x1000000u,1,1200,read_ram,write_ram));
    assert(wcw_resident_release(r,ram,0x1000000u,1,2100,write_ram,0));
    assert(r->status==WCW_RES_RELEASED);
    assert(wcw_pool_nonzero_pages(ram,WCW_POOL_LO,WCW_POOL_HI)==0);
    assert(wcw_resident_start(r,ram,0x1000000u,1,2200,read_ram,write_ram));
    assert(wcw_resident_release(r,ram,0x1000000u,1,122200,write_ram,1));
    assert(r->status==WCW_RES_EXPIRED);
    assert(wcw_resident_start(r,ram,0x1000000u,1,123000,read_ram,write_ram));
    uint32_t addr=WCW_POOL_LO+123456;
    uint32_t before=read_ram(0x80000000u+WCW_POOL_LO);
    write_ram(0x80000000u+addr,0xdeadbeefu);
    assert(!wcw_resident_release(r,ram,0x1000000u,1,123100,write_ram,0));
    assert(r->status==WCW_RES_CONFLICT && r->bad_offset==addr);
    assert(read_ram(0x80000000u+addr)==0xdeadbeefu);
    assert(read_ram(0x80000000u+WCW_POOL_LO)==before);
    assert(!wcw_resident_start(r,ram,0x1000000u,1,123200,read_ram,write_ram));
    /* Simulate a new cold boot and conflict outside allocated buffers. */
    memset(ram+WCW_POOL_LO,0,WCW_POOL_BYTES); memset(r,0,sizeof(*r));
    assert(wcw_resident_start(r,ram,0x1000000u,1,0,read_ram,write_ram));
    ram[WCW_POOL_LO+WCW_RESIDENT_BYTES+7]=5;
    assert(!wcw_resident_check(r,ram,0x1000000u,1,1000));
    assert(r->status==WCW_RES_CONFLICT);
    assert(ram[WCW_POOL_LO+WCW_RESIDENT_BYTES+7]==5);
    memset(ram+WCW_POOL_LO,0,WCW_POOL_BYTES); memset(r,0,sizeof(*r));
    assert(wcw_resident_start(r,ram,0x1000000u,1,0,read_ram,write_ram));
    wcw_resident_abandon(r);
    assert(!wcw_resident_release(r,ram,0x1000000u,1,1000,write_ram,0));
    assert(wcw_pool_nonzero_pages(ram,WCW_POOL_LO,WCW_POOL_HI)==256);
    free(r);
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
    alias=0; resident_tests(); free(ram); puts("WCW pool and resident tests passed"); return 0;
}
