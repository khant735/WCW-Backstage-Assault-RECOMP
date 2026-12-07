#include "../compat/wcw_heap_stats.h"
#ifdef NDEBUG
#undef NDEBUG
#endif
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static unsigned char ram[0x1000000];
static uint32_t read_word(uint32_t a) {
    assert(a >= 0x80000000u && a <= 0x80fffffcu);
    a -= 0x80000000u;
    return (uint32_t)ram[a] | ((uint32_t)ram[a+1]<<8) |
        ((uint32_t)ram[a+2]<<16) | ((uint32_t)ram[a+3]<<24);
}
static void put(uint32_t a,uint32_t v) {
    a -= 0x80000000u;
    for (int i=0;i<4;++i) ram[a+i]=(unsigned char)(v>>(8*i));
}
static void block(uint32_t a,uint32_t f,uint32_t size,uint32_t next,uint32_t prev) {
    put(a,f);put(a+4,size);put(a+8,next);put(a+12,prev);
}
int main(int argc,char **argv) {
    WcwHeapStats s;
    const uint32_t base=0x80114590, first=base+0x60, high=0x80200000, end=0x807fdfe0;
    put(0x800b0220,base+16);put(base+16,0x4d4152);put(base+24,base);put(base+28,end);
    block(base,0x8000424d,0x40,first,0);
    block(first,0x40004246,high-first-16,high,base);
    block(high,0x424d,4096,end,first);
    block(end,0x8010424d,0,0,high);
    assert(wcw_heap_scan(read_word,0x800000,&s));
    assert(s.above_2m_blocks==1 && s.used_bytes==4096 && s.highest_used_header==high);
    assert(s.used_bytes+s.free_bytes+s.overhead_bytes==s.arena_bytes);
    assert(!wcw_heap_scan(read_word,0x200000,&s));
    put(high+8,high);assert(!wcw_heap_scan(read_word,0x800000,&s));
    const uint32_t end16=0x80ffdfe0, high16=0x80800000;
    put(base+28,end16);
    block(first,0x40004246,high16-first-16,high16,base);
    block(high16,0x424d,8192,end16,first);
    block(end16,0x8010424d,0,0,high16);
    assert(wcw_heap_scan(read_word,0x1000000,&s));
    assert(s.above_2m_blocks==1 && s.used_bytes==8192 && s.highest_used_header==high16);
    assert(s.used_bytes+s.free_bytes+s.overhead_bytes==s.arena_bytes);
    assert(!wcw_heap_scan(read_word,0x800000,&s));
    const uint32_t retail_end=0x801fdfe0;
    put(base+28,retail_end);
    block(first,0x40004246,retail_end-first-16,retail_end,base);
    block(retail_end,0x8010424d,0,0,first);
    assert(wcw_heap_scan(read_word,0x200000,&s));
    const uint32_t stock_arena = s.arena_bytes;
    assert(wcw_heap_scan(read_word,0x800000,&s) && s.arena_bytes==stock_arena);
    assert(wcw_heap_scan(read_word,0x1000000,&s) && s.arena_bytes==stock_arena);
    assert(s.free_blocks==1 && s.used_blocks==0 && s.above_2m_blocks==0);
    put(retail_end+12,0);assert(!wcw_heap_scan(read_word,0x200000,&s));
    for(int i=1;i<argc;i++) {
        FILE *f=fopen(argv[i],"rb");assert(f);
        assert(fread(ram,1,0x200000,f)==0x200000);fclose(f);
        assert(wcw_heap_scan(read_word,0x200000,&s));
        assert(s.above_2m_blocks==0 && s.used_bytes+s.free_bytes+s.overhead_bytes==s.arena_bytes);
        printf("%s: used=%u free=%u overhead=%u blocks=%u\n",argv[i],s.used_bytes,s.free_bytes,s.overhead_bytes,s.used_blocks);
    }
    puts("Heap scanner tests passed.");
}
