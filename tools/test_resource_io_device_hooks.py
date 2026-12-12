"""Local device-level validation using the pinned framework's test harnesses."""
import csv
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import shutil
import shlex
import subprocess
from analyze_resource_trace import analyze, RESOURCE_HEADER

root = Path(sys.argv[1]).resolve()
selected = sys.argv[2] if len(sys.argv) > 2 else "gcc"
cc = shutil.which(selected)
if cc is None:
    raise SystemExit(f"Compiler not found: {selected}")
# The upstream harness uses a Windows-style linker setup; Linux needs libm.
wrapper_dir = tempfile.TemporaryDirectory(prefix="wcw-device-test-")
if sys.platform.startswith("linux"):
    wrapper = Path(wrapper_dir.name) / "cc-with-libm"
    wrapper.write_text("#!/bin/sh\nexec " + shlex.quote(cc) + ' "$@" -lm\n')
    wrapper.chmod(0o700)
    cc = str(wrapper)

def load(name):
    spec = importlib.util.spec_from_file_location(name, root / "runtime/tests" / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
def read_rows(work):
    with (work / "wcw-resource-io-trace.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    assert rows and all(None not in r for r in rows)
    return rows

def analyze_device_capture(work):
    # The standalone device harness has no guest resource hooks. A header-only
    # resource stream tests the production I/O rows independently.
    resource = work / "synthetic-empty-resource.csv"
    resource.write_text(",".join(RESOURCE_HEADER) + "\n", encoding="utf-8")
    return analyze(resource, work / "wcw-resource-io-trace.csv", [])

gpu = load("test_gpu_gp0_history_guard")
# Add a synthetic C0 readback to the real GP0 command regression driver.
marker = "    return 0;\n}\n"
extra = """
    gpu_write_gp0(0xC0000000u); gpu_write_gp0((100u<<16)|32u);
    gpu_write_gp0((1u<<16)|2u);
    if (gpu_read_gpuread() != 0x80028001u) return 7;
"""
gpu.DRIVER_C = gpu.DRIVER_C.rsplit(marker, 1)[0] + extra + marker
with tempfile.TemporaryDirectory() as td:
    work = Path(td)
    gpu.write_sources(work)
    exe = gpu.build(cc, work, "debug", prod=False)
    os.environ.pop("WCW_RESOURCE_TRACE", None)
    off = gpu.run(exe)
    state = exe.with_suffix(".state").read_bytes()
    assert not (work / "wcw-resource-io-trace.csv").exists()
    os.environ["WCW_RESOURCE_TRACE"] = "1"
    on = gpu.run(exe)
    assert off == on and state == exe.with_suffix(".state").read_bytes()
    rows = read_rows(work)
    events = [r["event"] for r in rows]
    assert events.count("VRAM_UPLOAD_BEGIN")==4 and events.count("VRAM_UPLOAD_END")==3
    assert events.count("VRAM_COPY")==1 and events[-2:]==["VRAM_READ_BEGIN","VRAM_READ_END"]
    assert all(int(r["c"],16)==2 and int(r["d"],16)==1 for r in rows[-2:])
    copy = next(r for r in rows if r["event"]=="VRAM_COPY")
    assert [int(copy[k],16) for k in "abcdef"]==[40,9,42,10,2,1]
    report = analyze_device_capture(work)
    assert report["transfer_status"] == {"vram_upload_paired":3,
                                         "vram_upload_superseded_begin":1, "vram_read_paired":1}
    assert report["totals"]["vram_copy_rect_words"] == 2
    print("PASS: actual GP0 upload, aborted upload, copy, readback; identical GPU snapshot/VRAM with trace on/off")
mem = load("test_memory_debug_trace_guard")
extra = """
    psx_write_word(0x80091C80u, 0x12345678u);
    psx_write_half(0xA0091C82u, 0xABCDu);
    psx_write_byte(0x00091C81u, 0x99u);
    psx_write_word(0x80091C84u, 0xFFFFFFFFu);
    uint8_t *ram = memory_get_ram_ptr();
    if (ram[0x91C80] != 0x78 || ram[0x91C81] != 0x99 ||
        ram[0x91C82] != 0xCD || ram[0x91C83] != 0xAB) return 2;
"""
mem.DRIVER_C = mem.DRIVER_C.rsplit(marker, 1)[0] + extra + marker
with tempfile.TemporaryDirectory() as td:
    work = Path(td)
    exe = mem.build(cc, work, mem.MEMORY_C, "debug", (), "trace_counting.c")
    os.environ.pop("WCW_RESOURCE_TRACE", None)
    off = mem.run(exe)
    assert not (work / "wcw-resource-io-trace.csv").exists()
    os.environ["WCW_RESOURCE_TRACE"] = "1"
    on = mem.run(exe)
    assert off==on
    rows = read_rows(work)
    assert len(rows)==3 and all(r["event"]=="CALLBACK_STORE" for r in rows)
    assert [int(r["b"],16) for r in rows]==[4,2,1]
    assert [int(r["d"],16) for r in rows]==[0,0x12345678,0xABCD5678]
    report = analyze_device_capture(work)
    assert report["callback_store_widths"] == {"4":1,"2":1,"1":1}
    print("PASS: actual RAM 32/16/8-bit callback writes via aliased addresses; adjacent write excluded; identical RAM results with trace on/off")

# Exercise the actual CD-ROM and DMA capture functions with a synthetic backing.
CD_WRAPPER = r"""
#include "cdrom.c"
int wcw_test_read(int min,int sec,int sect,int mounted) {
    iso_handle = mounted ? (void*)1 : NULL;
    return read_sector_at(min,sec,sect);
}
uint8_t wcw_test_sector_byte(void) { return last_sector_buffer[0]; }
"""
DMA_WRAPPER = r"""
#include "dma.c"
void wcw_test_dma(void) {
    channels[3].madr=0x12340;
    channels[3].bcr=2;
    channels[3].chcr=0;
    start_cdrom_dma_capture(2);
    record_cdrom_dma_word(0x12345678);
    record_cdrom_dma_word(0xABCDEFFF);
    finish_cdrom_dma_capture(0x12348,1);
    channels[3].madr=0x12400;
    start_cdrom_dma_capture(3);
    record_cdrom_dma_word(0x12345678);
    finish_cdrom_dma_capture(0x12404,0);
}
"""
CD_DRIVER = r"""
#include <stdint.h>
#include <assert.h>
#include <string.h>
#include <stdio.h>
uint64_t s_frame_count=10;
uint64_t psx_cycle_count=20;
void audio_trace_event(uint16_t kind,uint32_t a,uint32_t b){(void)kind;(void)a;(void)b;}
uint32_t g_debug_last_store_pc=0x11112222;
uint32_t g_debug_current_func_addr=0x33334444;
uint32_t i_stat=0;
static int raw, backing;
int iso_read_raw_sector(void* handle, uint32_t lba, uint8_t* buffer, int size) {
    (void)handle;(void)lba;
    memset(buffer,0x00,size);
    if(raw) buffer[15]=2;
    return raw;
}
int iso_read_sector(void* handle,uint32_t lba,uint8_t* buffer,int size) {
    (void)handle;(void)lba;memset(buffer,0x5A,size);return backing;
}
int iso_read_subq(void* h,uint32_t lba,uint8_t* b,int size,int* valid) {(void)h;(void)lba;(void)b;(void)size;*valid=0;return 0;}
void spu_cd_audio_push(const int16_t* p,int n){(void)p;(void)n;}
extern int wcw_test_read(int,int,int,int);
extern uint8_t wcw_test_sector_byte(void);
extern void wcw_test_dma(void);
extern int dma_host_cdrom_write(uint32_t dest,const uint8_t *src,uint32_t bytes,int lba);
static uint8_t ram[0x200000];
uint8_t *memory_get_ram_ptr(void){return ram;}
void psx_write_word(uint32_t addr,uint32_t val){memcpy(ram+addr,&val,4);}
void dirty_ram_mark_executable_range(uint32_t addr,uint32_t len){(void)addr;(void)len;}
void overlay_capture_before_dma(uint32_t a,uint32_t s){(void)a;(void)s;}
void overlay_capture_on_dma(uint32_t a,uint32_t s,const uint8_t *p){(void)a;(void)s;(void)p;}

int main(void) {
    raw=1;backing=1;assert(wcw_test_read(0,2,0,1)); assert(wcw_test_sector_byte()==0);
    raw=0;backing=1;assert(wcw_test_read(0,2,1,1)); assert(wcw_test_sector_byte()==0x5A);
    backing=0;assert(wcw_test_read(0,2,2,1)); assert(wcw_test_sector_byte()==0);
    assert(wcw_test_read(0,2,3,0));
    wcw_test_dma();
    const uint8_t bytes[8]={1,2,3,4,5,6,7,8};
    assert(dma_host_cdrom_write(0x1C0000u,bytes,sizeof bytes,55));
    assert(!dma_host_cdrom_write(0x1C0001u,bytes,sizeof bytes,55));
    assert(!memcmp(ram+0x1C0000u,bytes,sizeof bytes));
    puts("CD sector/dma harness completed");
    return 0;
}
"""
with tempfile.TemporaryDirectory() as td:
    work = Path(td)
    runtime = root / "runtime"
    src = runtime / "src"
    for name, content in (("cd_wrap.c", CD_WRAPPER), ("dma_wrap.c", DMA_WRAPPER),
                          ("driver.c", CD_DRIVER)):
        (work / name).write_text(content, encoding="utf-8")
    exe = work / "cdtest.exe"
    linker_gc = "-Wl,-dead_strip" if sys.platform == "darwin" else "-Wl,--gc-sections"
    subprocess.run([cc, "-std=gnu11", "-O2", "-ffunction-sections", "-fdata-sections",
                    "-I", str(runtime / "include"), "-I", str(src),
                    *(str(work / n) for n in ("cd_wrap.c", "dma_wrap.c", "driver.c")),
                    str(src / "psx_ram_geometry.c"), linker_gc, "-o", str(exe)], check=True)
    os.environ.pop("WCW_RESOURCE_TRACE", None)
    off = subprocess.check_output([str(exe)], cwd=work)
    assert not (work / "wcw-resource-io-trace.csv").exists()
    os.environ["WCW_RESOURCE_TRACE"] = "1"
    on = subprocess.check_output([str(exe)], cwd=work)
    assert off == on
    rows = read_rows(work)
    assert [r["event"] for r in rows] == ["CD_SECTOR"]*4 + ["CD_DMA_BEGIN", "CD_DMA_END"]*2 + ["CD_HOST_DMA"]
    assert [int(r["a"],16) for r in rows[:4]] == [0,1,2,3]
    assert [int(r["b"],16) for r in rows[:4]] == [2,1,0,0]
    assert all(int(r["c"],16)==1 and int(r["d"],16)==2048 for r in rows[:4])
    assert [int(rows[5][k],16) for k in "abcdefgh"] == [0,0x12340,0x12348,2,3,0,1,2]
    assert [int(rows[7][k],16) for k in "abcdefgh"] == [1,0x12400,0x12404,1,3,0,0,3]
    assert [int(rows[8][k],16) for k in "abc"] == [55,0x1C0000,8]
    report = analyze_device_capture(work)
    assert report["transfer_status"] == {"cd_dma_paired_completed":1,"cd_dma_paired_incomplete":1}
    assert report["totals"]["cd_dma_moved_bytes"] == 12
    assert report["totals"]["host_dma_bytes"] == 8
    print("PASS: actual CD sector paths, complete/cancelled DMA observations and valid host DMA; invalid host DMA excluded")
