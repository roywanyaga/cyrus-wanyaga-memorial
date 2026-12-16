"""Pull new photos from the Google Drive Photos folder into gallery/.

Resizes each photo to 1600px wide (about 200 KB) and updates gallery/gallery.json.
Photos already in gallery.json are skipped, so captions you edit by hand are kept.
A photo's caption comes from its Drive description, if it has one.

Needs:  GOOGLE_SERVICE_ACCOUNT_JSON  (the service account key, as text)
        DRIVE_FOLDER_ID              (the Photos folder id)
"""
import io, json, os, re
from PIL import Image, ImageOps
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAL = os.path.join(ROOT, "gallery")
MANIFEST = os.path.join(GAL, "gallery.json")

creds = service_account.Credentials.from_service_account_info(
    json.loads(os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"]),
    scopes=["https://www.googleapis.com/auth/drive.readonly"])
drive = build("drive", "v3", credentials=creds)
folder = os.environ["DRIVE_FOLDER_ID"]

items = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else []
known = {i.get("drive_id") for i in items}

files, token = [], None
while True:
    r = drive.files().list(
        q=f"'{folder}' in parents and mimeType contains 'image/' and trashed=false",
        fields="nextPageToken, files(id,name,description,createdTime)",
        orderBy="createdTime", pageSize=200, pageToken=token).execute()
    files += r["files"]; token = r.get("nextPageToken")
    if not token: break

added = 0
for f in files:
    if f["id"] in known:
        continue
    buf = io.BytesIO()
    dl = MediaIoBaseDownload(buf, drive.files().get_media(fileId=f["id"]))
    done = False
    while not done:
        _, done = dl.next_chunk()
    im = ImageOps.exif_transpose(Image.open(buf)).convert("RGB")
    if im.width > 1600:
        im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
    slug = re.sub(r"[^a-z0-9]+", "-", os.path.splitext(f["name"])[0].lower()).strip("-")[:40] or "photo"
    name = f"drive-{f['id'][:8]}-{slug}.jpg"
    im.save(os.path.join(GAL, name), "JPEG", quality=82, optimize=True, progressive=True)
    items.append({"src": f"gallery/{name}", "caption": (f.get("description") or "").strip(), "drive_id": f["id"]})
    added += 1
    print("added", name)

json.dump(items, open(MANIFEST, "w"), indent=1, ensure_ascii=False)
print(f"{added} new photo(s); {len(items)} in gallery")
