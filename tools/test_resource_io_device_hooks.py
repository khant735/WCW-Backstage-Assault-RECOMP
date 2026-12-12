"""Local device-level validation using the pinned framework's test harnesses."""
import csv
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import shutil
import shlex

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
    print("PASS: actual RAM 32/16/8-bit callback writes via aliased addresses; adjacent write excluded; identical RAM results with trace on/off")
