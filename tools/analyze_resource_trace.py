#!/usr/bin/env python3
"""Analyze metadata-only WCW diagnostic captures; no game assets are required."""
import argparse
from collections import Counter, defaultdict
import csv
import heapq
import itertools
import json
from pathlib import Path
import sys

RESOURCE_HEADER = "pc,ra,a0,a1,a2,a3,v0,s0,s1,callback,frame".split(",")
IO_HEADER = "event,frame,pc,func,a,b,c,d,e,f,g,h".split(",")
EVENTS = set("CD_SECTOR CD_DMA_BEGIN CD_DMA_END CD_HOST_DMA VRAM_UPLOAD_BEGIN VRAM_UPLOAD_END VRAM_READ_BEGIN VRAM_READ_END VRAM_COPY CALLBACK_STORE".split())


def number(value, base):
    n = int(value, base)
    if n < 0 or (base == 16 and n > 0xffffffff):
        raise ValueError("number out of range: " + value)
    return n


def rows(path, header, warnings):
    with open(path, newline="", encoding="utf-8-sig") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != header:
            raise ValueError(f"{path}: unexpected CSV header")
        last_frame = -1
        for raw in reader:
            if raw == header:
                warnings["repeated_header"] += 1
                continue
            if not raw:
                continue
            try:
                if len(raw) != len(header):
                    raise ValueError("wrong column count")
                row = {key: (value if key == "event" else
                       number(value, 10 if key == "frame" else 16))
                       for key, value in zip(header, raw)}
                if row["frame"] < last_frame:
                    raise ValueError("frame counter decreased; separate sessions before analyzing")
                if "event" in row and row["event"] not in EVENTS:
                    raise ValueError("unknown I/O event: " + row["event"])
            except ValueError as exc:
                raise ValueError(f"{path}:{reader.line_num}: {exc}") from exc
            last_frame = row["frame"]
            yield row


def disc_ranges(filelist):
    if filelist is None:
        return []
    lines = Path(filelist).read_text(encoding="utf-8-sig").splitlines()
    marker = "===== disc_root.csv ====="
    if marker in lines:
        lines = list(itertools.takewhile(lambda s: bool(s.strip()) and not s.startswith("====="),
                                         lines[lines.index(marker)+1:]))
    reader = csv.DictReader(lines)
    if not reader.fieldnames or not {"path", "lba", "size_bytes"}.issubset(reader.fieldnames):
        raise ValueError(f"{filelist}: missing disc_root.csv fields")
    ranges = []
    for row in reader:
        if None in row or any(row.get(k) is None for k in ("path", "lba", "size_bytes")):
            raise ValueError(f"{filelist}: malformed root extent on line {reader.line_num}")
        path, lba, size = row["path"], int(row["lba"]), int(row["size_bytes"])
        if not path or lba < 0 or size < 0:
            raise ValueError("invalid disc root extent")
        if size:
            ranges.append((lba, lba + (size + 2047) // 2048, path))
    ranges.sort()
    if not ranges:
        raise ValueError("empty disc root table")
    for old, new in zip(ranges, ranges[1:]):
        if new[0] < old[1]:
            raise ValueError(f"overlapping root extents: {old[2]} and {new[2]}")
    return ranges


def hex32(n):
    return f"{n:08X}"


class Analysis:
    def __init__(self, ranges):
        self.ranges = ranges
        self.warnings = Counter()
        self.totals = Counter(dict.fromkeys(("resource_rows", "io_rows", "observed_frames",
                                             "shared_frames", "resource_only_frames", "io_only_frames",
                                             "host_dma_bytes", "cd_dma_moved_words", "cd_dma_moved_bytes",
                                             "vram_upload_end_rect_words", "vram_read_end_rect_words",
                                             "vram_copy_rect_words"), 0))
        self.pcs = Counter()
        self.events = Counter()
        self.sectors = Counter()
        self.sector_status = Counter()
        self.dma_candidates = Counter()
        self.host_candidates = Counter()
        self.callback_widths = Counter()
        self.transfer_status = Counter()
        self.dma_pending = {}
        self.gpu_pending = {}
        self.examples = defaultdict(list)

    def root(self, lba):
        if lba == 0xffffffff:
            return "(unknown LBA)"
        if not self.ranges:
            return "(no disc index)"
        for start, end, name in self.ranges:
            if start <= lba < end:
                return name
        return "(outside indexed root extents)"

    def note(self, key, frame, **fields):
        self.transfer_status[key] += 1
        if len(self.examples[key]) < 8:
            self.examples[key].append(dict(frame=frame, **fields))

    def event(self, r):
        kind = r["event"]
        a,b,c,d,e,f,g,h = (r[x] for x in "abcdefgh")
        frame = r["frame"]
        self.events[kind] += 1
        if kind == "CD_SECTOR":
            self.sectors[self.root(a)] += 1
            self.sector_status[f"backing_{b}_delivered_{c}"] += 1
        elif kind == "CD_HOST_DMA":
            self.host_candidates[self.root(a)] += 1
            self.totals["host_dma_bytes"] += c
        elif kind == "CD_DMA_BEGIN":
            self.dma_candidates["begin:" + self.root(d)] += 1
            if a in self.dma_pending:
                self.note("cd_dma_superseded_begin", frame, sequence=a)
            self.dma_pending[a] = r
        elif kind == "CD_DMA_END":
            self.dma_candidates["end:" + self.root(e)] += 1
            self.totals["cd_dma_moved_words"] += d
            self.totals["cd_dma_moved_bytes"] += 4*d
            start = self.dma_pending.pop(a, None)
            if start is None:
                self.note("cd_dma_orphan_end", frame, sequence=a)
            elif (start["b"], start["c"]) != (b, h) or d > h or g not in (0, 1) or (g == 1 and d != h):
                self.note("cd_dma_mismatch", frame, sequence=a, begin_frame=start["frame"],
                          requested=h, moved=d)
            else:
                self.note("cd_dma_paired_completed" if g == 1 else "cd_dma_paired_incomplete",
                          frame, sequence=a, begin_frame=start["frame"], moved_words=d, completed_flag=g)
            if g not in (0, 1):
                self.warnings["unexpected_dma_completed_flag"] += 1
        elif kind.startswith(("VRAM_UPLOAD_", "VRAM_READ_")):
            transfer, phase = kind.rsplit("_", 1)
            rect = [a,b,c,d]
            if phase == "BEGIN":
                # A readback has its own state; a new upload need not end it.
                if transfer in self.gpu_pending:
                    previous = self.gpu_pending[transfer]
                    self.note(transfer.lower()+"_superseded_begin", frame, begin_frame=previous["frame"])
                self.gpu_pending[transfer] = r
            else:
                start = self.gpu_pending.pop(transfer, None)
                if start is None:
                    self.note(transfer.lower()+"_orphan_end", frame, rect=rect)
                elif rect != [start[x] for x in "abcd"]:
                    self.note(transfer.lower()+"_mismatch", frame, rect=rect, begin_frame=start["frame"])
                else:
                    self.note(transfer.lower()+"_paired", frame, rect=rect, begin_frame=start["frame"])
                self.totals[transfer.lower()+"_end_rect_words"] += c*d
        elif kind == "VRAM_COPY":
            self.totals["vram_copy_rect_words"] += e*f
        elif kind == "CALLBACK_STORE":
            self.callback_widths[str(b)] += 1
            if b not in (1, 2, 4) or a >= 0x91c84 or a+b <= 0x91c80:
                self.warnings["unexpected_callback_store"] += 1

    def finish(self):
        for sequence, start in self.dma_pending.items():
            self.note("cd_dma_unpaired_begin", start["frame"], sequence=sequence)
        for kind, start in self.gpu_pending.items():
            self.note(kind.lower()+"_unpaired_begin", start["frame"])
        for key in ("resource_rows", "io_rows"):
            if not self.totals[key]:
                self.warnings["empty_"+key] += 1
        return dict(totals=dict(self.totals), resource_pc_counts=dict(self.pcs),
                    io_event_counts=dict(self.events), sector_observations_by_root=dict(self.sectors),
                    sector_backing_delivery=dict(self.sector_status),
                    dma_boundary_lba_candidates=dict(self.dma_candidates),
                    host_dma_lba_candidates=dict(self.host_candidates),
                    callback_store_widths=dict(self.callback_widths),
                    transfer_status=dict(self.transfer_status), examples=dict(self.examples),
                    warnings=dict(self.warnings),
                    limitations=["Frame overlap is correlation only; no shared sub-frame order.",
                                 "DMA boundary LBA snapshots may be read-ahead; not proven payload ownership.",
                                 "Root extent mapping does not identify nested members.",
                                 "Unpaired operations can be due to capture boundaries or reset.",
                                 "Metadata only; no visual or payload validation."])


def analyze(resource_path, io_path, ranges, frame_writer=None):
    a = Analysis(ranges)
    resource = ((r["frame"], 0, r) for r in rows(resource_path, RESOURCE_HEADER, a.warnings))
    io = ((r["frame"], 1, r) for r in rows(io_path, IO_HEADER, a.warnings))
    for frame, group in itertools.groupby(heapq.merge(resource, io, key=lambda x: x[:2]), key=lambda x: x[0]):
        pcs, events, roots, dma_roots, host_roots, callback_values = (Counter() for _ in range(6))
        a.totals["observed_frames"] += 1
        for _, source, row in group:
            if source == 0:
                a.totals["resource_rows"] += 1
                pc = hex32(row["pc"])
                a.pcs[pc] += 1
                pcs[pc] += 1
                callback_values[hex32(row["callback"])] += 1
            else:
                a.totals["io_rows"] += 1
                events[row["event"]] += 1
                a.event(row)
                if row["event"] == "CD_SECTOR":
                    roots[a.root(row["a"])] += 1
                elif row["event"] == "CD_DMA_BEGIN":
                    dma_roots["begin:" + a.root(row["d"])] += 1
                elif row["event"] == "CD_DMA_END":
                    dma_roots["end:" + a.root(row["e"])] += 1
                elif row["event"] == "CD_HOST_DMA":
                    host_roots[a.root(row["a"])] += 1
        if pcs and events:
            a.totals["shared_frames"] += 1
        elif pcs:
            a.totals["resource_only_frames"] += 1
        else:
            a.totals["io_only_frames"] += 1
        if frame_writer:
            frame_writer.writerow([frame, sum(pcs.values()), sum(events.values()),
                                   *(json.dumps(dict(counts), sort_keys=True) for counts in
                                     (pcs, events, roots, dma_roots, host_roots, callback_values))])
    return a.finish()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resource", default="wcw-resource-trace.csv")
    parser.add_argument("--io", default="wcw-resource-io-trace.csv")
    parser.add_argument("--filelist", help="expanded Filelist.txt or standalone disc_root.csv")
    parser.add_argument("--json", help="save summary JSON (otherwise print)")
    parser.add_argument("--frames", help="save per-frame correlation CSV")
    args = parser.parse_args(argv)
    try:
        paths = [Path(p).resolve() for p in [args.resource, args.io, args.filelist, args.json, args.frames] if p]
        if len(set(paths)) != len(paths):
            raise ValueError("input and output paths must be distinct")
        ranges = disc_ranges(args.filelist)
        # Stage CSV until complete validation to avoid leaving a partial report.
        if args.frames:
            import tempfile
            with tempfile.TemporaryFile(mode="w+", encoding="utf-8", newline="") as tmp:
                writer = csv.writer(tmp)
                writer.writerow(["frame", "resource_rows", "io_rows", "resource_pc_counts", "io_event_counts",
                                 "sector_root_counts", "dma_boundary_root_candidates",
                                 "host_dma_root_candidates", "resource_callback_values"])
                result = analyze(args.resource, args.io, ranges, writer)
                tmp.seek(0)
                with open(args.frames, "w", encoding="utf-8", newline="") as out:
                    import shutil
                    shutil.copyfileobj(tmp, out)
        else:
            result = analyze(args.resource, args.io, ranges)
        formatted = json.dumps(result, indent=2, sort_keys=True) + "\n"
        if args.json:
            Path(args.json).write_text(formatted, encoding="utf-8")
        else:
            print(formatted, end="")
    except (OSError, ValueError, csv.Error) as exc:
        print(f"trace analysis: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
