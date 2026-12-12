"""Synthetic trace/metadata regressions; does not require game files."""
import csv
import tempfile
import unittest
from pathlib import Path
from correlate_archive_lifetimes import load_pairs, observed_release, candidate_matches, read_index, big_entries


def row(pc, frame, **fields):
    return dict(pc=pc, frame=frame, a0=0, a1=0, a2=0, v0=0, s0=0, ra=0) | fields


class LifetimeTests(unittest.TestCase):
    def test_lookup_windows_and_free(self):
        r=[row(0x80071E80,1),row(0x80071EDC,2,a2=2049,v0=0x80100000),
           row(0x80071F08,4,s0=0x80100000),row(0x80070268,4,a0=0x80100000,ra=0x80001234)]
        p,w=load_pairs(r)
        self.assertEqual(len(p),1)
        self.assertFalse(w)
        c=dict(path="TEST.BIG/one.dat",ordinal=0,offset=1,lba_first=10,lba_last=11)
        second=dict(c,path="TEST.BIG/two.dat",ordinal=1)
        other=dict(c,path="TEST.BIG/three.dat",lba_first=12,lba_last=13)
        seen={1:{13},2:{10},4:{11},5:{12}}
        report=candidate_matches(p,r,seen,{2049:[c,other]})
        self.assertEqual(report[0]["candidates"],[c])
        self.assertEqual(report[0]["match_status"],"unique_index_candidate")
        self.assertEqual(report[0]["free_frame"],4)
        self.assertEqual(report[0]["free_ra"],"80001234")
        self.assertEqual(candidate_matches(p,r,seen,{2049:[c,second]})[0]["match_status"],"ambiguous_candidates")
        self.assertEqual(candidate_matches(p,r,{2:{10}},{2049:[c]}),[])

    def test_same_frame_free_before_post(self):
        r=[row(0x80071E80,1),row(0x80071EDC,1,v0=0x100),
           row(0x80070268,2,a0=0x100),row(0x80071F08,2,s0=0x100)]
        p,w=load_pairs(r)
        self.assertEqual(observed_release(r,p[0])["release_status"],"release_before_post")

    def test_reuse_and_unpaired(self):
        r=[row(0x80071E80,1),row(0x80071EDC,1,v0=0x100),
           row(0x80071F08,1,s0=0x100),row(0x80071E80,2),
           row(0x80071EDC,2,v0=0x100),row(0x80071F08,2,s0=0x200)]
        p,w=load_pairs(r)
        self.assertEqual(len(p),1)
        self.assertEqual(w["unpaired_post_read"],1)
        self.assertEqual(observed_release(r,p[0])["release_status"],"same_address_reused_before_observed_free")
        self.assertEqual(observed_release(r[:3],p[0])["release_status"],"no_matching_free_in_capture")
        self.assertEqual(load_pairs([row(0x80071EDC,1)])[1]["orphan_alloc_block"],1)
        self.assertEqual(load_pairs([row(0x80071E80,1)])[1]["unfinished_loader"],1)

    def test_direct_index_only(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td)
            (d/"disc_root.csv").write_text("path,lba,size_bytes,sha256\nTEST.BIG,10,4096,x\n")
            header="root,ordinal_path,path,offset_relative_to_parent,size_bytes,magic_hex,kind\n"
            file=d/"TEST.BIG.csv"
            file.write_text(header+"TEST.BIG,0,TEST.BIG/one,2047,2,00,member\n"
                            "TEST.BIG,0/0,TEST.BIG/one/two,0,1,00,member\n")
            _,sizes,n=read_index(d)
            self.assertEqual(n,1)
            self.assertEqual((sizes[2][0]["lba_first"],sizes[2][0]["lba_last"]),(10,11))
            file.write_text(header+"TEST.BIG,0,TEST.BIG/one,4095,2,00,member\n")
            with self.assertRaisesRegex(ValueError,"bad extent"):
                read_index(d)

    def test_big_truncation(self):
        with self.assertRaisesRegex(ValueError,"invalid BIGF"):
            big_entries(b"invalid")


if __name__=="__main__":
    unittest.main(verbosity=2)
