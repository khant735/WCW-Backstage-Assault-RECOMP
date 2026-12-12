#!/usr/bin/env python3
"""Validate WCW USA body-selector conversion and native body cheat paths.

Inputs are user-owned GAME.OVR, FLUFF.OVR and either SLUS_012.74 or the
PSXRECOMP generated C translation containing func_8001476C.
No assets are embedded. This is a bounded instruction-level audit.
"""
import argparse
import pathlib
import re
import struct

BASE = 0x800B1B20
MASK = 0xFFFFFFFF
CHEAT = 0x80095EB4
BODY = 0x80095998 + 0x481
SECOND = 0x80095998 + 0x485

def word(data, pc, base=BASE):
    off = pc - base
    if off < 0 or off + 4 > len(data):
        raise ValueError(f"address outside file: {pc:08X}")
    return struct.unpack_from("<I", data, off)[0]

def walk(code, start, stop, regs, memory=None):
    """Execute only the opcodes needed by these two bounded routines."""
    r = [0]*32
    for k, v in regs.items():
        r[k] = v
    mem = dict(memory or {})
    pc = start
    pending = None
    for _ in range(150):
        if pc == stop:
            return r, mem
        w = code(pc)
        op, rs, rt, rd = w >> 26, (w >> 21)&31, (w >> 16)&31, (w >> 11)&31
        imm = w&65535
        signed = imm - (65536 if imm&32768 else 0)
        fn = w&63
        target = None
        if w == 0:
            pass
        elif op == 0 and fn == 0x21:
            r[rd] = (r[rs]+r[rt])&MASK
        elif op == 0 and fn == 0x24:
            r[rd] = r[rs]&r[rt]
        elif op == 0 and fn == 8:
            target = r[rs]
        elif op == 2:
            target = ((pc+4)&0xF0000000)|((w&0x03FFFFFF)<<2)
        elif op in (4,5):
            target = pc+4+4*signed if (r[rs]==r[rt]) == (op==4) else pc+8
        elif op == 9:
            r[rt] = (r[rs]+signed)&MASK
        elif op == 11:
            r[rt] = int(r[rs] < (signed&MASK))
        elif op == 12:
            r[rt] = r[rs]&imm
        elif op == 15:
            r[rt] = imm<<16
        elif op in (32,35,36):
            value = mem[(r[rs]+signed)&MASK]
            r[rt] = ((value-256)&MASK) if op==32 and value&128 else value
        elif op == 40:
            mem[(r[rs]+signed)&MASK] = r[rt]&255
        else:
            raise ValueError(f"unsupported word {w:08X} at {pc:08X}")
        r[0] = 0
        if pending is not None and target is not None:
            raise ValueError("control flow in delay slot")
        pc, pending = (pending if pending is not None else pc+4), target
    raise ValueError("bounded routine did not terminate")

def resident_words(path):
    data=path.read_bytes()
    if data.startswith(b"PS-X EXE"):
        base=struct.unpack_from("<I",data,0x18)[0]
        return lambda pc: word(data[0x800:],pc,base)
    text=data.decode()
    words={int(a,16):int(b,16) for a,b in re.findall(
        r"/\* 0x([0-9A-Fa-f]{8}): 0x([0-9A-Fa-f]{8}) \*/",text)}
    # The C translator emits conditions/targets instead of raw branch comments.
    for pc in (0x80014880,0x80014898):
        assert f"int _bc_{pc:08X} = (cpu->gpr[2] == cpu->gpr[0]);" in text
        branch = text.split(f"if (_bc_{pc:08X}) {{",1)[1]
        assert "goto block_800148AC;  /* taken */" in branch.split("} else {",1)[0]
        words[pc]=(4<<26)|(2<<21)|((0x800148AC-pc-4)//4&65535)
    return words.__getitem__

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("fluff",type=pathlib.Path)
    p.add_argument("game",type=pathlib.Path)
    p.add_argument("resident",type=pathlib.Path)
    p.add_argument("--presets",type=pathlib.Path,help="Optional extracted 256 x 246-byte costume preset table")
    a=p.parse_args()
    fluff,game=a.fluff.read_bytes(),a.game.read_bytes()
    fw=lambda pc:word(fluff,pc)
    gw=lambda pc:word(game,pc)
    rw=resident_words(a.resident)
    labels=[]
    for i in range(8):
        ptr=fw(0x8010329C+4*i)
        labels.append(fluff[ptr-BASE:].split(b"\0",1)[0].decode())
    assert labels==["NONE","LIGHTWEIGHT","CRUISERWEIGHT","AVERAGE","HEAVYWEIGHT","SUPER HEAVY","FEMALE","LARGE FEMALE"]
    remap=[]
    for i in range(1,8):
        regs,_=walk(fw,0x800BD76C,0xDEAD0000,{4:i,31:0xDEAD0000})
        remap.append(regs[2])
        print(f"{i}: {labels[i]} -> native {regs[2]}")
    assert remap==[5,3,1,2,4,7,6]
    # Secondary field is a hair ID, not the lookup table classification.
    hair_label=fw(0x801034A4)
    assert fluff[hair_label-BASE:].split(b"\0",1)[0]==b"HAIR STYLE"
    hair_mem={0x8010FB50+i:fluff[0x8010FB50-BASE+i] for i in range(31)}
    hair_ids=[walk(fw,0x800E89F4,0xDEAD0000,{4:i,31:0xDEAD0000},hair_mem)[0][2]
              for i in range(32)]
    assert hair_ids==[0,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,0,2,0,0,0,20,21,22,23,24,25,26,27,28,29,20]
    long_hair=fw(0x801034A8+7*4)
    assert fluff[long_hair-BASE:].split(b"\0",1)[0]==b"LONG"
    assert rw(0x80014864)==0x92040174 and rw(0x80014870)==0xA2220485
    print("Secondary field: hair selector conversion (32 cases); native ID 6 = menu LONG PASS")
    if a.presets:
        from collections import Counter
        presets=a.presets.read_bytes()
        assert len(presets)==256*246
        counts=Counter(presets[::246])
        eligible=counts[6]+counts[7]
        print(f"Preset coverage: {eligible}/256 female body selectors ({counts[6]} normal, {counts[7]} large)")
    # Demonstrate the global structure base is loaded before the flag read.
    for pc,expected in {0x80014778:0x3C028009,0x8001477C:0x24445998,
                        0x80014790:0x00409821,0x800147DC:0x26635998,
                        0x800147F0:0x0060A021,0x800147F4:0x00608821,
                        0x80014874:0x8E82051C,0x80014878:0x3C034000}.items():
        assert rw(pc)==expected, f"resident mismatch at {pc:08X}"
    # Exhaustively test every runtime selector, with clear/set cheat bit.
    for body in range(256):
        for flag in (0,0x40000000,0x20000000,0x60000000):
            _,out=walk(rw,0x80014874,0x800148AC,{17:0x80095998,20:0x80095998},
                       {CHEAT:flag,BODY:body,SECOND:0xAB})
            expected=(4,6) if flag&0x40000000 and body in (6,7) else (body,0xAB)
            assert (out[BODY],out[SECOND])==expected,(body,flag,out)
    print("Large Women: 1,024 instruction-slice cases PASS")
    for pc,expected in {0x800B2CA0:0x8C425EB4,0x800B2CA4:0x3C032000,
                        0x800B2CA8:0x00431024,0x800B2CBC:0x8C4401D0,
                        0x800B2CC0:0x0C01BA20,0x800B2CC4:0x34058000,
                        0x800B2CD0:0xAC6201D0}.items():
        assert gw(pc)==expected, f"GAME mismatch at {pc:08X}"
    print("Tiny Mode: original GAME.OVR load/mask/scale/store sequence PASS")

if __name__=="__main__":
    main()
