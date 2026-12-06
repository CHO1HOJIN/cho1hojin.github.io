"""Prepare phone photos for a blog post.

- Sorts photos by the time they were taken and renames them 01.jpg, 02.jpg, ...
- Applies the camera rotation, resizes (long edge 2000px; thumbs 900px)
- Drops ALL metadata, including GPS location
- Converts HEIC to JPG via macOS `sips` (Pillow can't read HEIC by itself)

usage:
    python3 scripts/prep_photos.py ~/Desktop/photos images/blog/2026-11-new-york
"""
import glob
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageOps

src, out = sys.argv[1], sys.argv[2]
os.makedirs(f"{out}/thumb", exist_ok=True)

files = []
for p in sorted(glob.glob(os.path.join(src, "*"))):
    ext = os.path.splitext(p)[1].lower()
    if ext in (".jpg", ".jpeg", ".png"):
        files.append(p)
    elif ext == ".heic":
        tmp = os.path.join(tempfile.mkdtemp(), os.path.basename(p) + ".jpg")
        subprocess.run(["sips", "-s", "format", "jpeg", p, "--out", tmp],
                       check=True, capture_output=True)
        files.append(tmp)


def taken(p):
    return Image.open(p).getexif().get(306) or os.path.basename(p)  # 306 = DateTime


for i, p in enumerate(sorted(files, key=taken), 1):
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    for sub, edge, quality in (("", 2000, 82), ("thumb/", 900, 78)):
        c = im.copy()
        c.thumbnail((edge, edge), Image.LANCZOS)
        # Saving without exif= writes no metadata at all.
        c.save(f"{out}/{sub}{i:02d}.jpg", "JPEG", quality=quality,
               optimize=True, progressive=True)
    print(f"{i:02d}.jpg  <-  {os.path.basename(p)}  ({taken(p)})")
