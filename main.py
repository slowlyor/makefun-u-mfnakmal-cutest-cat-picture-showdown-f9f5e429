#!/usr/bin/env python3
"""Cutest Cat Picture Showdown — entrypoint.

Writes one AI-generated cat picture to /output/entry.png.

The picture is an original AI-generated image made for this entry: a tiny
fluffy ginger kitten wedged into a cardboard box, caught mid-yawn in warm
golden-hour light. It ships in this repository as assets/cat.png (1024x1024
PNG, under the 1 MiB gate limit) and is copied byte-for-byte to the output
path, so the run is fully deterministic: same input bytes, same output bytes,
no network, no randomness, standard library only.
"""

import hashlib
import os
import shutil
import sys

ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "cat.png")
OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def png_dimensions(path):
    """Read width/height from a PNG header (stdlib only)."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("asset is not a PNG file")
    width = int.from_bytes(header[16:20], "big")
    height = int.from_bytes(header[20:24], "big")
    return width, height


def main():
    if not os.path.isfile(ASSET):
        print(f"missing asset: {ASSET}", file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    shutil.copyfile(ASSET, OUTPUT)

    # The output must be byte-identical to the shipped asset: any drift
    # would mean the run was not deterministic.
    with open(ASSET, "rb") as source, open(OUTPUT, "rb") as written:
        if source.read() != written.read():
            print("gate fail: output differs from shipped asset", file=sys.stderr)
            return 1

    size = os.path.getsize(OUTPUT)
    width, height = png_dimensions(OUTPUT)
    if size > MAX_BYTES:
        print(f"gate fail: {size} bytes exceeds {MAX_BYTES}", file=sys.stderr)
        return 1
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print(f"gate fail: {width}x{height} exceeds {MAX_DIMENSION}", file=sys.stderr)
        return 1

    digest = hashlib.sha256(open(OUTPUT, "rb").read()).hexdigest()
    print(f"wrote {OUTPUT}: {width}x{height} PNG, {size} bytes, sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
