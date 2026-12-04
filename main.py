#!/usr/bin/env python3
"""Copy the entry image to the output directory.

Standard library only. The entry image (entry.png) sits beside this
program; the grader runs it as `python3 -P -s /bot/main.py` and expects
the image at /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""

import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, dest)
    os.chmod(dest, 0o644)
    size = os.path.getsize(dest)
    print("wrote %s (%d bytes)" % (dest, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
