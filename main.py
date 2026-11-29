#!/usr/bin/env python3
"""Entrypoint: place the rendered front page where the grader expects it.

The rendered image (entry.png) lives beside this script. The grader runs
this file twice with `python3 -P -s` from an arbitrary working directory,
so the script first makes its own folder importable, then copies the image
byte-for-byte into MAKEFUN_OUTPUT_DIR (default /output).
"""

import os
import sys

# Bootstrap: the grader may run from any cwd with -P -s, so put this
# script's own directory first on sys.path before anything else.
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _SCRIPT_DIR)

import shutil


def _fail(message):
    raise SystemExit("main.py: " + message)


def run():
    folder = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(folder, "entry.png")
    if not os.path.isfile(source):
        _fail("entry.png not found next to main.py in %s" % folder)
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, "entry.png")
    shutil.copyfile(source, target)
    if os.path.getsize(target) != os.path.getsize(source):
        _fail("copied entry.png size mismatch: %s" % target)
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
