#!/usr/bin/env python3
"""Check that every image listed in index.html exists, with its thumbnail.

    python3 tools/check-images.py

Also lists image files in images/ that no project uses.
"""
import os, re, sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = open(os.path.join(root, "index.html"), encoding="utf-8").read()
listed = re.findall(r'\[\s*"([a-z0-9-]+/[^"/]+\.jpg)"\s*,', html)

missing = []
for f in listed:
    for p in (os.path.join(root, "images", f), os.path.join(root, "images", os.path.dirname(f), "thumbs", os.path.basename(f))):
        if not os.path.exists(p):
            missing.append(os.path.relpath(p, root))

used = set(listed)
unused = []
for d, _, files in os.walk(os.path.join(root, "images")):
    if os.path.basename(d) == "thumbs":
        continue
    for name in files:
        if name.endswith(".jpg"):
            rel = os.path.relpath(os.path.join(d, name), os.path.join(root, "images"))
            if rel not in used:
                unused.append("images/" + rel)

print(f"{len(listed)} images listed in index.html")
for m in missing:
    print("MISSING  " + m)
for u in sorted(unused):
    print("unused   " + u)
if not missing:
    print("All listed images and thumbnails are present.")
sys.exit(1 if missing else 0)
