#!/usr/bin/env python3
"""Prepare one image for the site (macOS only; uses the built-in `sips`).

    python3 tools/add-image.py SOURCE PROJECT NAME [--trim]

  SOURCE   any image macOS can open (JPEG, PNG, TIFF, PDF page, HEIC, CMYK print files...)
  PROJECT  folder under images/, e.g. skyward
  NAME     file name without extension, lower-case with hyphens, e.g. ground-floor-plan
  --trim   cut away big white margins (use for drawings, not for renders or photos)

Writes images/PROJECT/NAME.jpg (at most 2400px on the long edge, sRGB, quality 80, all metadata removed,
including phone GPS location) and images/PROJECT/thumbs/NAME.jpg (640px), then prints the line
to add to that project's `images` list in index.html.
"""
import os, struct, subprocess, sys, tempfile

SRGB = "/System/Library/ColorSync/Profiles/sRGB Profile.icc"
FULL, THUMB = 2400, 640


def sips(*args):
    subprocess.run(["sips", *args], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def size(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True).stdout
    v = dict(line.strip().split(": ") for line in out.splitlines()[1:])
    return int(float(v["pixelWidth"])), int(float(v["pixelHeight"]))


def ink_box(path, tmp):
    """Bounding box of the non-white pixels, as fractions of width and height."""
    bmp = os.path.join(tmp, "ink.bmp")
    sips("-s", "format", "bmp", "-Z", "500", path, "--out", bmp)
    b = open(bmp, "rb").read()
    off, = struct.unpack_from("<I", b, 10)
    w, h = struct.unpack_from("<ii", b, 18)
    bpp, = struct.unpack_from("<H", b, 28)
    topdown = h < 0; h = abs(h); px = bpp // 8; row = (w * px + 3) & ~3
    x0, y0, x1, y1 = w, h, -1, -1
    for r in range(h):
        y = r if topdown else h - 1 - r
        line = b[off + r * row: off + r * row + w * px]
        for x in range(w):
            if min(line[x * px: x * px + 3]) < 232:
                x0, x1, y0, y1 = min(x0, x), max(x1, x), min(y0, y), max(y1, y)
    if x1 < 0:
        return None
    return x0 / w, y0 / h, (x1 + 1) / w, (y1 + 1) / h


def main():
    args = [a for a in sys.argv[1:] if a != "--trim"]
    trim = "--trim" in sys.argv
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
        note = ""
        if trim:
            W, H = size(work)
            box = ink_box(work, tmp)
            if box:
                m = 0.035 * max(W, H)  # keep a small white border
                x0, y0 = max(0, int(box[0] * W - m)), max(0, int(box[1] * H - m))
                # Stop 1px short of the right and bottom edges: sips silently skips a crop that reaches them.
                x1, y1 = min(W - 1, int(box[2] * W + m)), min(H - 1, int(box[3] * H + m))
                if (x1 - x0) * (y1 - y0) < 0.92 * W * H:
                    sips("--cropToHeightWidth", str(y1 - y0), str(x1 - x0), "--cropOffset", str(y0), str(x0), work)
                    note = f" (trimmed {W}x{H} to {x1 - x0}x{y1 - y0})"
        # A round trip through BMP drops all metadata, including GPS location from phone photos.
        bmp = os.path.join(tmp, "clean.bmp")
        sips("-s", "format", "bmp", work, "--out", bmp)
        sips("-s", "format", "jpeg", "-s", "formatOptions", "80", bmp, "--out", out)
    sips("-s", "format", "jpeg", "-s", "formatOptions", "72", "-Z", str(THUMB), out, "--out", os.path.join(out_dir, "thumbs", name + ".jpg"))

    w, h = size(out)
    print(f"images/{project}/{name}.jpg  {w}x{h}{note}", file=sys.stderr)
    print(f'      ["{project}/{name}.jpg", "Caption"],')


if __name__ == "__main__":
    main()
