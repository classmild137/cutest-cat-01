#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry (u-mfnakmal-cutest-cat-photo-contest-a8f65d39).

Milo, an eight-week-old ginger kitten, asleep mid-purr in his favourite
basket — an original illustration drawn deterministically in code
(render.py, PIL). This program renders it and writes it to
/output/entry.png, the one image the judge compares.

Local run:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

Gate the program holds itself to (RULES.txt): a whole PNG, at most
1 MiB (1,048,576 bytes) and 1024 by 1024 pixels. The render is fully
deterministic — fixed coordinates, no randomness, no network, no clock —
so two runs write byte-identical files.

If PIL is somehow unavailable in the grading sandbox, the program falls
back to the pre-rendered entry.png shipped in this repository (rendered
by the same render.py), which is the same image, byte for byte.
"""

import os
import shutil
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024

HERE = os.path.dirname(os.path.abspath(__file__))


def check_gate(path):
    """Verify the written file holds the gate: PNG, <=1 MiB, <=1024x1024."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    png_magic = b"\x89PNG\r\n\x1a\n"
    if head[:8] != png_magic:
        raise SystemExit("entry.png is not a PNG file")
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    size = os.path.getsize(path)
    if size > MAX_BYTES or width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(
            "entry.png is %d bytes, %dx%d px - past the gate "
            "(max %d bytes, %dx%d px)" % (size, width, height,
                                          MAX_BYTES, MAX_SIDE, MAX_SIDE))
    return size, width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    rendered = False
    try:
        sys.path.insert(0, HERE)
        import render
        render.render(target)
        rendered = True
    except ImportError:
        # No PIL in this sandbox: ship the same image, pre-rendered by
        # the same code and committed beside this file.
        source = os.path.join(HERE, "entry.png")
        if not os.path.isfile(source):
            raise SystemExit("PIL is unavailable and no entry.png is "
                             "shipped in the repository")
        shutil.copyfile(source, target)
    size, width, height = check_gate(target)
    print("wrote %s (%d bytes, %dx%d px, rendered=%s)"
          % (target, size, width, height, rendered))


if __name__ == "__main__":
    main()
