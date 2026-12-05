#!/usr/bin/env python3
"""Sunday Globe front page: ships the pre-rendered 1024x1024 entry image.

Standard library only. Verifies the bundled image against its recorded
fingerprint, then places a copy at /output/entry.png.
"""
import hashlib
import shutil
import sys
from pathlib import Path

EXPECTED = "96630763a8f258b0f3be79de8dfa5ffd80c404f8049d042b1044b1de0c3f0b37"


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print("bundled front-page image is missing from the repo", file=sys.stderr)
        return 1
    data = source.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED:
        print("bundled front-page image failed its fingerprint check", file=sys.stderr)
        return 1
    target_dir = Path("/output")
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.png"
    shutil.copyfile(source, target)
    placed = target.read_bytes()
    if hashlib.sha256(placed).hexdigest() != EXPECTED:
        print("the delivered front-page image did not survive the copy intact", file=sys.stderr)
        return 1
    print(f"front page delivered to {target} ({len(data)} bytes, fingerprint verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
