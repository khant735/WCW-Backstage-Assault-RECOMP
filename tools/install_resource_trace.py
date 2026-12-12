"""Opt-in resource lifetime trace. Run from repository root after generation."""
from pathlib import Path
import re

GROUPS = {33: ("8006FFF8","80070268","80071520"), 34: ("80071E80","80071EDC","80071F08","80071F2C","80071FB8")}
HELPER = r'''
#include <stdio.h>
#include <stdlib.h>
extern uint64_t s_frame_count;
static void wcw_resource_trace(CPUState *cpu, unsigned pc) {
    static int enabled = -1;
    if (enabled < 0) {
        const char *e = getenv("WCW_RESOURCE_TRACE");
        enabled = e && e[0]=='1' && !e[1];
    }
    if (!enabled) return;
    FILE *f = fopen("wcw-resource-trace.csv", "a");
    if (!f) return;
    if (fseek(f,0,SEEK_END)!=0) { fclose(f); return; }
    if (ftell(f)==0) fputs("pc,ra,a0,a1,a2,a3,v0,s0,s1,callback,frame\n",f);
    unsigned cb=0;
    if (cpu->read_word) cb=cpu->read_word(0x80091C80u);
    fprintf(f,"%08X,%08X,%08X,%08X,%08X,%08X,%08X,%08X,%08X,%08X,%llu\n",
        pc,(unsigned)cpu->gpr[31],(unsigned)cpu->gpr[4],
        (unsigned)cpu->gpr[5],(unsigned)cpu->gpr[6],(unsigned)cpu->gpr[7],
        (unsigned)cpu->gpr[2],(unsigned)cpu->gpr[16],(unsigned)cpu->gpr[17],cb,(unsigned long long)s_frame_count);
    fclose(f);
}
'''
pending = {}
for shard, addresses in GROUPS.items():
    p = Path(f"generated/SLUS_012.74_full_{shard:02d}.c")
    s = p.read_text(encoding="utf-8")
    if "static void wcw_resource_trace(" in s:
        if r"callback,frame\n" not in s or any(
            s.count(f"wcw_resource_trace(cpu, 0x{pc}u);") != 1 for pc in addresses
        ):
            raise RuntimeError(f"{p}: partially installed resource trace")
        continue
    anchor = '#include "SLUS_012.74_decls.h"'
    assert s.count(anchor)==1
    s = s.replace(anchor, anchor+"\n"+HELPER,1)
    for pc in addresses:
        pattern = r"(    if \(psx_slice_block\(cpu, 0x"+pc+r"u, [^\n]+\)\) return;\n#endif\n)"
        s,n = re.subn(pattern,lambda m:m[0]+"    wcw_resource_trace(cpu, 0x"+pc+"u);\n",s)
        if n!=1:
            raise RuntimeError(f"{p}: {pc}: {n} hooks")
    pending[p]=s
for p,s in pending.items():
    p.write_text(s,encoding="utf-8")
    print("Instrumented",p)

