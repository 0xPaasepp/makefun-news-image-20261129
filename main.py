#!/usr/bin/env python3
"""Entrypoint: drop the rendered front page where the grader looks for it.

The finished image (entry.png) sits next to this script. The grader runs
this file twice with `python3 -P -s` from an arbitrary working directory,
so the script first puts its own folder at the front of sys.path, then
copies the image byte-for-byte into MAKEFUN_OUTPUT_DIR (or /output).
"""

import hashlib
import os
import shutil
import sys

# The grader may start from any cwd with -P -s, so resolve this file's own
# folder first and make it importable before anything else runs.
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import shutil


def _die(msg):
    raise SystemExit("main.py: " + msg)


def run():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        _die("entry.png missing next to main.py in %s" % here)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != os.path.getsize(src):
        _die("copied entry.png size mismatch at %s" % dst)
    with open(src, "rb") as f:
        want = hashlib.sha256(f.read()).hexdigest()
    with open(dst, "rb") as f:
        got = hashlib.sha256(f.read()).hexdigest()
    if want != got:
        _die("copied entry.png bytes differ at %s" % dst)
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
