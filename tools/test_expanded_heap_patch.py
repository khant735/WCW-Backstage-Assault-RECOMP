"""Guard and arithmetic tests; optional retail RAM snapshots corroborate the live heap."""
import glob
import hashlib
from pathlib import Path
import struct
import sys
import tomllib
import unittest
from unittest.mock import patch

import expanded_heap_patch as candidate


class HeapPatchTests(unittest.TestCase):
    def test_manifest(self):
        manifest = tomllib.loads(candidate.MANIFEST.read_text())
        self.assertFalse(manifest["feature"][0]["default_enabled"])
        self.assertEqual(manifest["version"], "1.0.1")
        self.assertEqual(manifest["target"][0]["game_id"], "SLUS-01274")
        self.assertNotIn("exe_sha256", manifest["target"][0])  # runtime verifies live disc layout
        self.assertEqual(manifest["requirement"][0]["package"], "psx.enhancement.8mb-ram")
        address, expected, replacement = candidate.patch_spec()
        self.assertEqual(address, 0x800185BC)
        self.assertEqual(len(expected), 36)
        self.assertEqual(len(expected), len(replacement))
        self.assertEqual(expected[1:], replacement[1:])
        self.assertEqual(struct.unpack_from("<I", expected)[0], 0x3C05801F)
        self.assertEqual(struct.unpack_from("<I", replacement)[0], 0x3C05807F)
        self.assertEqual(candidate.HEADER + address - candidate.BASE, 0x8DBC)
        start = (0x80114193 & ~3) + 0x400
        old_end, new_end = 0x801FE000, 0x807FE000
        self.assertEqual(start, 0x80114590)
        self.assertEqual(old_end - start, 957040)
        self.assertEqual(new_end - start, 7248496)
        self.assertEqual(new_end - old_end, 6 * 1024 * 1024)
        self.assertEqual(0x80800000 - new_end, 8192)

    def test_guarded_write(self):
        address, expected, replacement = candidate.patch_spec()
        offset = candidate.HEADER + address - candidate.BASE
        data = bytearray(0x105000)
        data[:8] = b"PS-X EXE"
        struct.pack_into("<I", data, 0x18, candidate.BASE)
        data[offset:offset+len(expected)] = expected
        with self.assertRaisesRegex(ValueError, "Unsupported executable"):
            candidate.patch_executable(data)
        # Test patch mechanics independently of the original game file.
        with patch.object(candidate, "SHA256", hashlib.sha256(data).hexdigest()):
            result = candidate.patch_executable(data)
            self.assertEqual(result[offset:offset+len(replacement)], replacement)
            self.assertEqual([i for i, (a, b) in enumerate(zip(data, result)) if a != b], [offset])

    def test_instruction_guard(self):
        data = bytearray(0x105000)
        data[:8] = b"PS-X EXE"
        struct.pack_into("<I", data, 0x18, candidate.BASE)
        with patch.object(candidate, "SHA256", hashlib.sha256(data).hexdigest()):
            with self.assertRaisesRegex(ValueError, "instruction guard"):
                candidate.patch_executable(data)


def validate_capture(path):
    data = Path(path).read_bytes()
    assert len(data) == 0x200000, "Expected an unmodified retail 2 MiB RAM dump"
    address, expected, _ = candidate.patch_spec()
    offset = address & 0x1FFFFF
    assert data[offset:offset+len(expected)] == expected, f"{path}: call-site mismatch"
    # First two default pool pointers and the live pool's bounds.
    assert struct.unpack_from("<II", data, 0xB0220) == (0x801145A0, 0x801145A0)
    assert struct.unpack_from("<II", data, 0x1145A8) == (0x80114590, 0x801FDFE0)
    assert struct.unpack_from("<I", data, 0x13738)[0] == 0x00800000
    print(f"PASS retail live heap: {Path(path).name}")


if __name__ == "__main__":
    for pattern in sys.argv[1:]:
        for path in glob.glob(pattern):
            validate_capture(path)
    unittest.main(argv=[sys.argv[0]])
