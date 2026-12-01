#!/usr/bin/env python3
"""Crop terminal screenshots to content only (no window chrome/footer)."""
from pathlib import Path
from PIL import Image

D = Path(__file__).resolve().parent.parent / "deliverables"

# (source, top, bottom)
CROPS = {
    "screenshot-2thread-time.png": (98, 805),
    "screenshot-8thread-long.png": (98, 470),
    "screenshot-addresses.png": (98, 520),
    "screenshot-docker.png": (98, 370),
}

for name, (top, bottom) in CROPS.items():
    p = D / name
    im = Image.open(p)
    w, h = im.size
    bottom = min(bottom, h)
    out = im.crop((0, top, w, bottom))
    out.save(p)
    print(name, f"{w}x{h} -> {out.size[0]}x{out.size[1]}")
