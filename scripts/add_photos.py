"""Add photos from a local folder to the gallery.

Usage:  python scripts/add_photos.py path/to/folder
(e.g. the unzipped "Download all" from the Drive Photos folder)

Resizes each photo to 1600px wide, saves it in gallery/ and appends it to gallery.json.
Photos already added (same file name) are skipped. Needs: pip install pillow
"""
import json, os, re, sys
from PIL import Image, ImageOps
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAL = os.path.join(ROOT, "gallery"); MAN = os.path.join(GAL, "gallery.json")
items = json.load(open(MAN)) if os.path.exists(MAN) else []
seen = {i.get("source") for i in items}
src = sys.argv[1]; added = 0
for fn in sorted(os.listdir(src)):
    if not fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".heic")) or fn in seen:
        continue
    try:
        im = ImageOps.exif_transpose(Image.open(os.path.join(src, fn))).convert("RGB")
    except Exception as e:
        print("skip", fn, e); continue
    if im.width > 1600:
        im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
    slug = re.sub(r"[^a-z0-9]+", "-", os.path.splitext(fn)[0].lower()).strip("-")[:40] or "photo"
    out = f"p-{slug}.jpg"
    im.save(os.path.join(GAL, out), "JPEG", quality=82, optimize=True, progressive=True)
    items.append({"src": f"gallery/{out}", "caption": "", "source": fn}); added += 1
json.dump(items, open(MAN, "w"), indent=1, ensure_ascii=False)
print(f"added {added}; {len(items)} photos in gallery")
