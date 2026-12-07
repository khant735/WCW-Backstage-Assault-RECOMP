#!/usr/bin/env python3
"""Create a separate, experimental DuckStation EXE patch from an audited USA disc executable."""
import argparse
import hashlib
from pathlib import Path
import struct
import tomllib

MANIFEST = Path(__file__).resolve().parents[1] / "mods/preloaded/packages/wcw.enhancement.expanded-heap/1.0.1/manifest.toml"
SHA256 = "95c493bbe03038b6d876ee510c6977dd67041a196d8b50211380749dfff9ca37"
BASE = 0x80010000
HEADER = 0x800


def patch_spec():
    patch, = tomllib.loads(MANIFEST.read_text())["patch"]
    return patch["address"], bytes.fromhex(patch["expected"]), bytes.fromhex(patch["replace"])


def patch_executable(data):
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("Unsupported executable: expected the verified stock SLUS_012.74 SHA-256.")
    if data[:8] != b"PS-X EXE" or struct.unpack_from("<I", data, 0x18)[0] != BASE:
        raise ValueError("Unexpected executable header.")
    address, expected, replacement = patch_spec()
    offset = HEADER + address - BASE
    if len(expected) != len(replacement) or data[offset:offset+len(expected)] != expected:
        raise ValueError("Heap initialization instruction guard failed.")
    return data[:offset] + replacement + data[offset+len(expected):]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Original extracted SLUS_012.74")
    parser.add_argument("output", type=Path, help="New file (must not already exist)")
    args = parser.parse_args()
    try:
        result = patch_executable(args.source.read_bytes())
        with args.output.open("xb") as fh:
            fh.write(result)
    except (ValueError, OSError) as e:
        parser.exit(1, f"Patch refused: {e}\n")
    print(f"Wrote {args.output}. Use ONLY with 8 MiB main RAM enabled and cold boot.")
    print("Original EXE unchanged. Gameplay validation pending.")


if __name__ == "__main__":
    main()
