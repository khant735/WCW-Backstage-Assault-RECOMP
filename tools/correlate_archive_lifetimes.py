#!/usr/bin/env python3
"""Correlate existing resource traces with the disc index, without exporting assets."""
import argparse
import csv
import hashlib
import json
import re
import struct
from collections import Counter, defaultdict
from pathlib import Path
from bisect import bisect_left, bisect_right
from analyze_resource_trace import rows, RESOURCE_HEADER, IO_HEADER


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def hx(n):
    return f"{n:08X}"


def big_entries(blob):
    if len(blob) < 16 or blob[:4] != b"BIGF":
        raise ValueError("invalid BIGF")
    _, count, end = struct.unpack_from(">III", blob, 4)
    if not 16 <= end <= len(blob):
        raise ValueError("invalid BIGF directory end")
    result = []
    p = 16
    for _ in range(count):
        if p+8 >= end:
            raise ValueError("truncated BIGF entry")
        offset, length = struct.unpack_from(">II", blob, p)
        q = blob.index(0, p+8, end)
        if offset < end or offset+length > len(blob):
            raise ValueError("invalid BIGF extent")
        result.append((blob[p+8:q].decode("ascii"), offset, length))
        p = q+1
    return result


def read_index(directory):
    directory = Path(directory)
    with (directory/"disc_root.csv").open(newline="", encoding="utf-8-sig") as f:
        roots = {r["path"]:r for r in csv.DictReader(f)}
    by_size = defaultdict(list)
    seen = set()
    for file in sorted(directory.glob("*.csv")):
        if not re.fullmatch(r".+\.BIG(?:\.part\d+)?\.csv", file.name):
            continue
        with file.open(newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                # Nested/decoded extents are intentionally not assumed to be disc extents.
                if not row["ordinal_path"].isdigit():
                    continue
                root = row["root"]
                ordinal = int(row["ordinal_path"])
                offset, size = int(row["offset_relative_to_parent"]), int(row["size_bytes"])
                if root not in roots or offset < 0 or size < 0 or offset+size > int(roots[root]["size_bytes"]):
                    raise ValueError(f"bad extent: {row['path']}")
                if (root, ordinal) in seen:
                    raise ValueError(f"duplicate ordinal: {root} {ordinal}")
                seen.add((root, ordinal))
                if size:
                    lba = int(roots[root]["lba"])
                    by_size[size].append(dict(path=row["path"], ordinal=ordinal, offset=offset,
                                              lba_first=lba+offset//2048,
                                              lba_last=lba+(offset+size-1)//2048))
    if not seen:
        raise ValueError("empty member index")
    return roots, by_size, len(seen)


def load_pairs(r):
    """Pair function entry, allocation return, and post-read block in trace order."""
    current = None
    pairs = []
    warnings = Counter()
    for idx, x in enumerate(r):
        if x["pc"] == 0x80071E80:
            if current is not None:
                warnings["interrupted_loader"] += 1
            current = {"entry":x}
        elif x["pc"] == 0x80071EDC:
            if current is None or "alloc" in current:
                warnings["orphan_alloc_block"] += 1
                current = None
            else:
                current.update(alloc=x, alloc_index=idx)
        elif x["pc"] == 0x80071F08:
            if current is None or "alloc" not in current or not current["alloc"]["v0"] or x["s0"] != current["alloc"]["v0"]:
                warnings["unpaired_post_read"] += 1
            else:
                current.update(post=x, post_index=idx)
                pairs.append(current)
            current = None
    if current is not None:
        warnings["unfinished_loader"] += 1
    return pairs, warnings


def observed_release(r, p):
    """A matching free call of the source buffer, not proof of derived residency."""
    ptr = p["alloc"]["v0"]
    for index in range(p["alloc_index"]+1, len(r)):
        x = r[index]
        if x["pc"] == 0x80070268 and x["a0"] == ptr:
            # If release precedes the post-read observation, pairing is ambiguous.
            if index < p["post_index"]:
                return {"release_status":"release_before_post"}
            return {"release_status":"matching_free_call","free_frame":x["frame"],"free_ra":hx(x["ra"])}
        if x["pc"] == 0x80071EDC and x["v0"] == ptr:
            return {"release_status":"same_address_reused_before_observed_free"}
    return {"release_status":"no_matching_free_in_capture"}


def candidate_matches(pairs, r, sectors, by_size):
    frames = sorted(sectors)
    results = []
    for p in pairs:
        a, post = p["alloc"], p["post"]
        candidates = by_size.get(a["a2"], ())
        if not candidates:
            continue
        start, end = a["frame"], post["frame"]
        seen = set()
        for frame in frames[bisect_left(frames,start):bisect_right(frames,end)]:
            seen.update(sectors[frame])
        matches = [c for c in candidates if all(k in seen for k in range(c["lba_first"],c["lba_last"]+1))]
        if not matches:
            continue
        match=dict(alloc_frame=start, post_frame=end, ram=hx(a["v0"]), size_bytes=a["a2"],
                   match_status="unique_index_candidate" if len(matches)==1 else "ambiguous_candidates",
                   candidates=matches, **observed_release(r,p))
        # Count lookups while this allocation is still visible, not successful
        # resolutions; caller-specific name buffers are not present in the log.
        if len(matches)==1 and matches[0]["path"].lower().endswith(".big"):
            lookup=Counter()
            for x in r[p["post_index"]+1:]:
                if (x["pc"]==0x80070268 and x["a0"]==a["v0"]) or (x["pc"]==0x80071EDC and x["v0"]==a["v0"]):
                    break
                if x["pc"]==0x80071520 and x["a0"]==a["v0"]:
                    lookup[hx(x["ra"])]+=1
            if lookup:
                match["child_lookup_attempts_by_ra"]=dict(lookup)
        results.append(match)
    return results


def checked_blob(path, root):
    if sha(path) != root["sha256"].lower() or Path(path).stat().st_size != int(root["size_bytes"]):
        raise ValueError(f"archive hash or size mismatch: {path}")
    return Path(path).read_bytes()


def caw_sessions(r, pairs, roots, caw_path, fluff_path):
    b = checked_blob(caw_path, roots["CAW_DATA.BIG"])
    overlay = checked_blob(fluff_path, roots["FLUFF.OVR"])
    def name(addr):
        o=addr-0x800b1b20
        if not 0<=o<len(overlay):
            raise ValueError("name pointer outside FLUFF")
        return overlay[o:overlay.index(0,o)].decode("ascii")
    name_refs = {0x800ba388:"cawbin.big",0x800ba394:"cawhead.bin",0x800ba3a0:"cawgroup.bin",
                 0x800ba3b0:"cawcolor.bin",0x800ba3d8:"cawcobin.big"}
    for addr, expected in name_refs.items():
        if name(addr) != expected:
            raise ValueError(f"unexpected filename at {hx(addr)}")
    root_entries = {n:(o,s) for n,o,s in big_entries(b)}
    off,size=root_entries["cawbin.big"]
    sub=b[off:off+size]
    nested={n:(o,s) for n,o,s in big_entries(sub)}
    cost_off,cost_size=nested["cawcobin.big"]
    costumes=big_entries(sub[cost_off:cost_off+cost_size])
    if len(costumes)!=64:
        raise ValueError("unexpected preset count")
    named_calls={0x800ed7a8:0x800ba394,0x800ed7f8:0x800ba3a0,
                 0x800ed820:0x800ba3b0,0x800ed958:0x800ba3d8}
    results=[]
    for p in pairs:
        a=p["alloc"]
        if a["a1"]!=0x800ba388 or a["a2"]!=size:
            continue
        # Verify wrapper call, name pointer, size, post-read pointer, four named
        # lookups, nested pointer arithmetic and matching free call.
        preceding=r[:p["alloc_index"]]
        wrapper=next((x for x in reversed(preceding) if x["pc"]==0x80071fb8),None)
        if not wrapper or wrapper["ra"]!=0x800ed5b4 or wrapper["a0"]!=0x800ba388:
            continue
        ptr=a["v0"]
        lookups=[]; presets=[]; free=None
        for x in r[p["post_index"]+1:]:
            if x["pc"]==0x80070268 and x["a0"]==ptr:
                free=x
                break
            if x["pc"]==0x80071EDC and x["v0"]==ptr:
                break
            if x["pc"]!=0x80071520:
                continue
            if x["ra"] in named_calls and x["a0"]==ptr and x["a1"]==named_calls[x["ra"]]:
                lookups.append(dict(frame=x["frame"],name=name(x["a1"]),parent_ram=hx(ptr)))
            if x["ra"]==0x800eda5c and x["a0"]==ptr+cost_off and x["a1"]==0 and x["a2"]<len(costumes):
                n,o,s=costumes[x["a2"]]
                presets.append(dict(frame=x["frame"],ordinal=x["a2"],name=n,archive_ram=hx(x["a0"]),stored_bytes=s))
        results.append(dict(load_frame=a["frame"],post_frame=p["post"]["frame"],ram=hx(ptr),
                            stored_bytes=size,all_four_named_lookups=len(lookups)==4 and {x["name"] for x in lookups}==set(nested),
                            lookups=lookups,preset_lookups=presets,
                            free_frame=free["frame"] if free else None,
                            free_ra=hx(free["ra"]) if free else None))
    return {"root_member_offset":off,"root_member_size":size,"nested_costume_offset":cost_off,
            "filename_addresses":{hx(a):n for a,n in name_refs.items()},"sessions":results}


def report(args):
    roots, by_size, count=read_index(args.index_dir)
    warnings=Counter()
    r=list(rows(args.resource,RESOURCE_HEADER,warnings))
    sectors=defaultdict(set)
    io_count=0
    for x in rows(args.io,IO_HEADER,warnings):
        io_count+=1
        if x["event"]=="CD_SECTOR" and x["c"]==1 and x["b"] in (1,2):
            sectors[x["frame"]].add(x["a"])
    pairs,pair_warnings=load_pairs(r)
    warnings.update(pair_warnings)
    matches=candidate_matches(pairs,r,sectors,by_size)
    caw_psx = [c for candidates in by_size.values() for c in candidates
               if c["path"].lower().startswith("caw_psx.big/") and c["path"].lower().endswith(".pup")]
    observed = set().union(*sectors.values()) if sectors else set()
    # The index permits a whole-capture overlap check, not member selection.
    pup_coverage = dict(indexed_members=len(caw_psx),
        members_with_any_delivered_sector_overlap=sum(any(k in observed for k in range(c["lba_first"],c["lba_last"]+1)) for c in caw_psx),
        members_with_all_extent_sectors_observed=sum(all(k in observed for k in range(c["lba_first"],c["lba_last"]+1)) for c in caw_psx))
    result=dict(input_sha256={"resource":sha(args.resource),"io":sha(args.io)},resource_rows=len(r),
                io_rows=io_count,indexed_direct_members=count,paired_loads=len(pairs),warnings=dict(warnings),
                size_sector_matches=matches,caw_psx_sector_overlap_only=pup_coverage,
                limitations=["Unique candidate among indexed direct members, not proof of payload identity.",
                             "Delivered sector reads may include read-ahead; only same-frame windows, not exact cross-log order.",
                             "Matching free call concerns source allocation, not residency of copied/decoded resources.",
                             "Nested and packed data offsets require separate native evidence."])
    if args.caw_data and args.fluff:
        result["verified_caw"]=caw_sessions(r,pairs,roots,args.caw_data,args.fluff)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--resource",required=True)
    p.add_argument("--io",required=True)
    p.add_argument("--index-dir",default="docs/research/disc-index")
    p.add_argument("--caw-data")
    p.add_argument("--fluff")
    args=p.parse_args()
    if bool(args.caw_data)!=bool(args.fluff):
        p.error("--caw-data and --fluff must be specified together")
    print(json.dumps(report(args),indent=2,sort_keys=True))


if __name__=="__main__":
    main()
