#!/usr/bin/env python3
"""Copy the rendered front page (entry.png) to the output directory.

The grader runs this file. It is pure standard library and deterministic:
the output is a byte-for-byte copy of entry.png, which sits next to this
file in the repository.
"""
import os
import shutil
import sys

# Bootstrap: make the script directory importable even when the grader
# runs python3 -P -s from another working directory.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.exists(src):
        raise SystemExit("entry.png not found next to main.py: %s" % src)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != os.path.getsize(src):
        raise SystemExit("copy size mismatch: %s" % dst)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
