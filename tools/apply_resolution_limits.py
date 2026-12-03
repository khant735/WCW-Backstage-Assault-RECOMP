"""Apply WCW 240p window-width compatibility to a pinned PSXRecomp checkout.

Idempotent and deliberately exact: abort if upstream's implementation changes.
This avoids brittle unified-diff hunk matching on Windows runners.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "psxrecomp")
replacements = {
    "recompiler/src/config_loader.cpp": [
        ("if (n < 640 || n > 7680) {", "if (n < 320 || n > 7680) {"),
        ('"[video] window_width out of range (640..7680): {}"', '"[video] window_width out of range (320..7680): {}"'),
        ("if (n >= 640 && n <= 7680) { s.window_width", "if (n >= 320 && n <= 7680) { s.window_width"),
    ],
    "runtime/include/window_size.h": [
        ("#define PSX_WINDOW_MIN_WIDTH 640", "#define PSX_WINDOW_MIN_WIDTH 320"),
    ],
}
for relative, changes in replacements.items():
    target = root / relative
    if not target.is_file():
        raise SystemExit(f"Missing pinned framework source: {target}")
    original = target.read_bytes()
    result = original
    for old, new in changes:
        old_bytes, new_bytes = old.encode("utf-8"), new.encode("utf-8")
        if result.count(old_bytes) == 1:
            result = result.replace(old_bytes, new_bytes, 1)
        elif result.count(new_bytes) == 1 and result.count(old_bytes) == 0:
            pass  # Already patched (local, repeat builds).
        else:
            raise SystemExit(f"Unsupported framework source layout in {target}: {old}")
    if result != original:
        target.write_bytes(result)
    print(f"Validated 240p resolution limits: {target}")
