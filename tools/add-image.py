#!/usr/bin/env python3
"""Prepare one image for the site (macOS only; uses the built-in `sips`).

    python3 tools/add-image.py SOURCE PROJECT NAME

  SOURCE   any image macOS can open (JPEG, PNG, TIFF, PDF page, HEIC, CMYK print files...)
  PROJECT  folder under images/, e.g. skyward
  NAME     file name without extension, lower-case with hyphens, e.g. ground-floor-plan

Writes images/PROJECT/NAME.jpg (at most 2400px on the long edge, sRGB, quality 80, all metadata removed,
including phone GPS location) and images/PROJECT/thumbs/NAME.jpg (640px), then prints the line
to add to that project's `images` list in index.html.

The image is never cropped: drawings keep their whole page, white space and borders included.
"""
import os, subprocess, sys, tempfile

SRGB = "/System/Library/ColorSync/Profiles/sRGB Profile.icc"
FULL, THUMB = 2400, 640


def sips(*args):
    subprocess.run(["sips", *args], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def size(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True).stdout
    v = dict(line.strip().split(": ") for line in out.splitlines()[1:])
    return int(float(v["pixelWidth"])), int(float(v["pixelHeight"]))


def main():
    args = sys.argv[1:]
    if len(args) != 3:
        sys.exit(__doc__)
    src, project, name = args
    if not os.path.exists(src):
        sys.exit(f"Not found: {src}")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(root, "images", project)
    os.makedirs(os.path.join(out_dir, "thumbs"), exist_ok=True)
    out = os.path.join(out_dir, name + ".jpg")

    with tempfile.TemporaryDirectory() as tmp:
        work = os.path.join(tmp, "work.jpg")
        # Convert to sRGB (this also converts CMYK print files) and shrink to 2400px. Small images are never enlarged.
        try:
            big = max(size(src)) > FULL
        except (KeyError, ValueError):
            big = True
        shrink = ["-Z", str(FULL)] if big else []
        sips("-s", "format", "jpeg", "-s", "formatOptions", "95", "--matchTo", SRGB, *shrink, src, "--out", work)
        # A round trip through BMP drops all metadata, including GPS location from phone photos.
        bmp = os.path.join(tmp, "clean.bmp")
        sips("-s", "format", "bmp", work, "--out", bmp)
        sips("-s", "format", "jpeg", "-s", "formatOptions", "80", bmp, "--out", out)
    sips("-s", "format", "jpeg", "-s", "formatOptions", "72", "-Z", str(THUMB), out, "--out", os.path.join(out_dir, "thumbs", name + ".jpg"))

    w, h = size(out)
    print(f"images/{project}/{name}.jpg  {w}x{h}", file=sys.stderr)
    print(f'      ["{project}/{name}.jpg", "Caption"],')


if __name__ == "__main__":
    main()
