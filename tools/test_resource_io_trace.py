"""Compile and execute independent synthetic tests for opt-in trace emitters."""
import csv
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
groups = {33: ("8006FFF8", "80070268", "80071520", "800716B4"),
          34: ("80071E80", "80071EDC", "80071F08", "80071F2C", "80071FB8")}
framework = Path(sys.argv[1]).resolve()
compiler = sys.argv[2] if len(sys.argv) > 2 else "clang"
header = framework / "runtime/src/wcw_resource_io_trace.h"
if not header.is_file():
    raise SystemExit("Apply the resource I/O runtime patch first")


def check():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        generated = root / "generated"
        generated.mkdir()
        (generated / "SLUS_012.74_decls.h").write_text(
            "#include <stdint.h>\n"
            "typedef struct { uint32_t gpr[32]; uint32_t (*read_word)(uint32_t); uint8_t (*read_byte)(uint32_t); } CPUState;\n",
            encoding="utf-8",
        )
        shards = []
        prototypes = []
        calls = []
        for shard, addresses in groups.items():
            p = generated / f"SLUS_012.74_full_{shard:02d}.c"
            body = '#include "SLUS_012.74_decls.h"\n'
            for pc in addresses:
                signature = f"void test_{pc}(CPUState *cpu)"
                prototypes.append(signature + ";")
                calls.append(("cpu.gpr[20]=0x80001000u; cpu.gpr[21]=0x80001004u; " if pc == "800716B4" else "") + f"test_{pc}(&cpu);")
                body += f"""{signature} {{
#ifdef PSX_ENABLE_BLOCK_CYCLES
    if (psx_slice_block(cpu, 0x{pc}u, 2u, 0)) return;
#endif
}}
"""
            p.write_text(body, encoding="utf-8")
            shards.append(p)
        installer = ROOT / "install_resource_trace.py"
        subprocess.run([sys.executable, str(installer)], cwd=root, check=True)
        installed = [p.read_bytes() for p in shards]
        subprocess.run([sys.executable, str(installer)], cwd=root, check=True)
        assert installed == [p.read_bytes() for p in shards], "installer not idempotent"

        harness = root / "harness.c"
        harness.write_text(
            '#include "SLUS_012.74_decls.h"\n#include "wcw_resource_io_trace.h"\n'
            'uint64_t s_frame_count = 123;\n'
            'uint32_t g_debug_last_store_pc = 0x12345678;\n'
            'uint32_t g_debug_current_func_addr = 0x87654321;\n'
            'static uint32_t read_word(uint32_t addr) { return addr == 0x80091C80u ? 0xABCDEFFFu : 0; }\n'
            + "\n".join(prototypes)
            + "\nint main(void) { CPUState cpu = {0}; cpu.read_word = read_word; "
            + "cpu.gpr[31] = 0x80001234u;\n"
            + "\n".join(calls)
            + '\nwcw_io_trace("CD_SECTOR", g_debug_last_store_pc, 1,2,3,4,5,6,7,8);\n'
            + 'wcw_io_trace("VRAM_COPY", 0xAABBCCDDu, 9,10,11,12,13,14,15,16);\n'
            + 'return 0; }\n',
            encoding="utf-8",
        )
        exe = root / "trace-test.exe"
        subprocess.run([compiler, "-std=c11", "-I", str(generated), "-I", str(header.parent),
                        str(harness), *(str(p) for p in shards), "-o", str(exe)], check=True)
        resource = root / "wcw-resource-trace.csv"
        io = root / "wcw-resource-io-trace.csv"

        for value in (None, "0", "10", "01"):
            env = os.environ.copy()
            if value is None:
                env.pop("WCW_RESOURCE_TRACE", None)
            else:
                env["WCW_RESOURCE_TRACE"] = value
            subprocess.run([str(exe)], cwd=root, env=env, check=True)
            assert not resource.exists() and not io.exists() and not (root / "wcw-member-trace.csv").exists(), f"unexpected logs with {value!r}"

        env = os.environ.copy()
        env["WCW_RESOURCE_TRACE"] = "1"
        # Append two independent runs to verify header is written only once.
        for _ in range(2):
            subprocess.run([str(exe)], cwd=root, env=env, check=True)
        with resource.open(newline="") as f:
            rows = list(csv.DictReader(f))
        expected = [pc for group in groups.values() for pc in group if pc != "800716B4"] * 2
        assert [r["pc"] for r in rows] == expected, rows
        assert all(r["ra"] == "80001234" and r["callback"] == "ABCDEFFF"
                   and r["frame"] == "123" and None not in r for r in rows)
        with (root / "wcw-member-trace.csv").open(newline="") as f:
            members = list(csv.DictReader(f))
        assert len(members) == 2, members
        assert all(r["caller"] == "80001234" and r["frame"] == "123"
                   and r["offset"] == "0" and r["size"] == "0" and None not in r for r in members)
        with io.open(newline="") as f:
            rows = list(csv.DictReader(f))
        assert [r["event"] for r in rows] == ["CD_SECTOR", "VRAM_COPY"] * 2, rows
        assert all(r["frame"] == "123" and r["func"] == "87654321"
                   and None not in r for r in rows)
        assert rows[0]["pc"] == "12345678" and rows[0]["a"] == "00000001"
        assert rows[1]["pc"] == "AABBCCDD" and rows[1]["h"] == "00000010"
        # A source mismatch must fail before any target shard is modified.
        for p in shards:
            p.write_bytes(b'#include "SLUS_012.74_decls.h"\n')
        before = [p.read_bytes() for p in shards]
        proc = subprocess.run([sys.executable, str(installer)], cwd=root, capture_output=True)
        assert proc.returncode != 0 and before == [p.read_bytes() for p in shards]
        print("Resource trace tests PASS: disabled, enabled, CSV schema, nine sites, member CSV, idempotence, mismatch guard")


if __name__ == "__main__":
    check()
