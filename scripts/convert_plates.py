#!/usr/bin/env python3
"""Convert rendered skill plates (PNG) to optimized 16:10 WebP pairs."""
from pathlib import Path
import tempfile
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(tempfile.gettempdir()) / "atlas-skill-png"
OUT = ROOT / "assets" / "skills"
OUT.mkdir(parents=True, exist_ok=True)

count = 0
for png in sorted(SRC.glob("*.png")):
    im = Image.open(png).convert("RGB")
    if im.size != (1600, 1000):
        im = im.resize((1600, 1000), Image.LANCZOS)
    slug = png.stem
    im.save(OUT / f"{slug}.webp", "WEBP", quality=88, method=6)
    im.resize((800, 500), Image.LANCZOS).save(OUT / f"{slug}.800.webp", "WEBP", quality=86, method=6)
    count += 1
print(f"converted {count} plates -> {OUT}")
