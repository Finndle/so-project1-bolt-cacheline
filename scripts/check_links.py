#!/usr/bin/env python3
"""Check local Markdown links used by the project docs."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
missing = []

for md in sorted(ROOT.rglob("*.md")):
    text = md.read_text(encoding="utf-8", errors="replace")
    for target in LINK.findall(text):
        target = target.strip().split("#", 1)[0]
        if not target or target.startswith(("http://", "https://", "mailto:")):
            continue
        path = (md.parent / target).resolve()
        if not path.exists():
            missing.append((str(md.relative_to(ROOT)), target))

if missing:
    print("MISSING LINKS:")
    for md, target in missing:
        print(f"  {md}: {target}")
    sys.exit(1)
print("all local Markdown links OK")
