"""Regression tests for the offline resource trace analyzer."""
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from analyze_resource_trace import Analysis, IO_HEADER, RESOURCE_HEADER, analyze, disc_ranges


class TraceTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.resource = self.root / "resource.csv"
        self.io = self.root / "io.csv"
        self.filelist = self.root / "Filelist.txt"
        self.filelist.write_text("Disc index\n===== disc_root.csv =====\npath,lba,size_bytes\n"
                                 "CAW_DATA.BIG,100,2049\nCAW_PSX.BIG,103,2048\n\n"
                                 "===== another.csv =====\nnot,the,root\n")
        self.ranges = disc_ranges(self.filelist)

    def write_resource(self, frames=(0, 2, 4)):
        with self.resource.open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(RESOURCE_HEADER)
            for frame in frames:
                writer.writerow(["80012340"] + ["00000000"]*9 + [frame])

    def write_io(self, events, repeat_header=False):
        with self.io.open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(IO_HEADER)
            for event, frame, values in events:
                writer.writerow([event, frame, "80001234", "0"] +
                                [f"{v:08X}" for v in (list(values)+[0]*8)[:8]])
                if repeat_header:
                    writer.writerow(IO_HEADER)

    def test_merge_extent_boundaries_and_transfer_status(self):
        self.write_resource()
        self.write_io([
            ("CD_SECTOR", 1, [99, 0, 1]),
            ("CD_SECTOR", 1, [100, 2, 1]),
            ("CD_SECTOR", 1, [101, 1, 1]),
            ("CD_SECTOR", 1, [102, 0, 0]),
            ("CD_SECTOR", 2, [103, 2, 1]),
            ("CD_SECTOR", 2, [0xffffffff, 0, 0]),
            ("CD_DMA_BEGIN", 2, [9, 0x1000, 4, 101]),
            ("CD_DMA_END", 3, [9, 0x1000, 0x1010, 4, 103, 0, 1, 4]),
            ("CD_DMA_BEGIN", 3, [10, 0x2000, 4, 103]),
            ("CD_DMA_END", 3, [10, 0x2000, 0x2004, 1, 103, 0, 0, 4]),
            ("CD_DMA_BEGIN", 3, [11, 0x3000, 2, 103]),
            ("CD_HOST_DMA", 3, [100, 0x4000, 8]),
            ("VRAM_READ_BEGIN", 3, [10, 20, 4, 5]),
            ("VRAM_UPLOAD_BEGIN", 3, [30, 40, 2, 3]),
            ("VRAM_UPLOAD_END", 3, [30, 40, 2, 3]),
            ("VRAM_READ_END", 3, [10, 20, 4, 5]),
            ("VRAM_UPLOAD_BEGIN", 4, [32, 40, 4, 3]),
            ("VRAM_UPLOAD_BEGIN", 4, [34, 40, 6, 3]),
            ("VRAM_COPY", 4, [1,2,3,4,8,9]),
            ("CALLBACK_STORE", 4, [0x91c80, 4, 0xabcd, 0]),
            ("CALLBACK_STORE", 4, [0x91c82, 2, 0xef, 0xabcd]),
        ])
        frames = io.StringIO(newline="")
        result = analyze(self.resource, self.io, self.ranges, csv.writer(frames))
        self.assertEqual(result["totals"]["shared_frames"], 2)
        self.assertEqual(result["totals"]["resource_only_frames"], 1)
        self.assertEqual(result["totals"]["io_only_frames"], 2)
        self.assertEqual(result["totals"]["cd_dma_moved_bytes"], 20)
        self.assertEqual(result["totals"]["host_dma_bytes"], 8)
        self.assertEqual(result["totals"]["vram_copy_rect_words"], 72)
        self.assertEqual(result["totals"]["vram_upload_end_rect_words"], 6)
        self.assertEqual(result["totals"]["vram_read_end_rect_words"], 20)
        self.assertEqual(result["sector_observations_by_root"], {
            "(outside indexed root extents)":2,"CAW_DATA.BIG":2,"CAW_PSX.BIG":1,"(unknown LBA)":1})
        self.assertEqual(result["transfer_status"], {
            "cd_dma_paired_completed":1,"cd_dma_paired_incomplete":1,"cd_dma_unpaired_begin":1,
            "vram_upload_paired":1,"vram_read_paired":1,"vram_upload_superseded_begin":1,
            "vram_upload_unpaired_begin":1})
        self.assertEqual(result["callback_store_widths"], {"4":1,"2":1})
        self.assertEqual(result["warnings"], {})
        rows = list(csv.reader(io.StringIO(frames.getvalue())))
        self.assertEqual([int(row[0]) for row in rows], list(range(5)))
        self.assertEqual(json.loads(rows[2][6]), {"begin:CAW_DATA.BIG":1})
        self.assertEqual(json.loads(rows[2][8]), {"00000000":1})

    def test_malformed_or_unpaired(self):
        self.write_resource([1])
        self.write_io([
            ("CD_DMA_END", 1, [5, 0, 0, 0, 0, 0, 0, 1]),
            ("CD_DMA_BEGIN", 2, [6, 0, 2, 0]),
            ("CD_DMA_BEGIN", 2, [6, 0, 2, 0]),
            ("CD_DMA_END", 2, [6, 0, 4, 1, 0, 0, 1, 2]),
            ("VRAM_READ_END", 2, [1,2,3,4]),
            ("VRAM_UPLOAD_BEGIN", 2, [1,2,3,4]),
            ("VRAM_UPLOAD_END", 2, [1,2,3,5]),
            ("CALLBACK_STORE", 2, [0x100, 3]),
        ], repeat_header=True)
        report = analyze(self.resource, self.io, [])
        self.assertEqual(report["transfer_status"], {
            "cd_dma_orphan_end":1,"cd_dma_superseded_begin":1,"cd_dma_mismatch":1,
            "vram_read_orphan_end":1,"vram_upload_mismatch":1})
        self.assertEqual(report["warnings"], {"repeated_header":8, "unexpected_callback_store":1})

    def test_reject_reset_or_unknown_event(self):
        self.write_resource([2,1])
        self.write_io([])
        with self.assertRaisesRegex(ValueError, "frame counter decreased"):
            analyze(self.resource, self.io, [])
        self.write_resource([1])
        self.write_io([("UNRECOGNIZED", 1, [])])
        with self.assertRaisesRegex(ValueError, "unknown I/O event"):
            analyze(self.resource, self.io, [])
        self.io.write_text("bad,header\n")
        with self.assertRaisesRegex(ValueError, "unexpected CSV header"):
            analyze(self.resource, self.io, [])

    def test_empty_files(self):
        self.write_resource([])
        self.write_io([])
        report = analyze(self.resource, self.io, [])
        self.assertEqual(report["warnings"], {"empty_resource_rows":1,"empty_io_rows":1})
        self.assertEqual(report["totals"]["observed_frames"], 0)

    def test_invalid_disc_index(self):
        self.filelist.write_text("path,lba,size_bytes\na,100,2049\nb,101,2048\n")
        with self.assertRaisesRegex(ValueError, "overlapping"):
            disc_ranges(self.filelist)
        self.filelist.write_text("path,lba,size_bytes\na,100\n")
        with self.assertRaisesRegex(ValueError, "malformed"):
            disc_ranges(self.filelist)

    def test_cli_and_same_path_guard(self):
        self.write_resource([4])
        self.write_io([("CD_SECTOR", 4, [103,1,1])])
        script = Path(__file__).with_name("analyze_resource_trace.py")
        args = [sys.executable, str(script), "--resource", str(self.resource), "--io", str(self.io),
                "--filelist", str(self.filelist)]
        out, frames = self.root/"report.json", self.root/"frames.csv"
        subprocess.run(args+["--json", str(out), "--frames", str(frames)], check=True)
        self.assertEqual(json.loads(out.read_text())["totals"]["shared_frames"],1)
        with frames.open() as f:
            self.assertEqual(list(csv.DictReader(f))[0]["frame"], "4")
        before = self.resource.read_bytes()
        rejected = subprocess.run(args+["--json",str(self.resource)],capture_output=True)
        self.assertNotEqual(rejected.returncode,0)
        self.assertEqual(self.resource.read_bytes(),before)
        frames.unlink()
        self.write_resource([4,3])
        rejected = subprocess.run(args+["--frames",str(frames)],capture_output=True)
        self.assertNotEqual(rejected.returncode,0)
        self.assertFalse(frames.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
