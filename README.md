# Pastor Cyrus Wanyaga Karuru memorial site

A single static page: `index.html`, with images in `img/` and `gallery/`. No build step.

## Host it (Cloudflare Pages)
1. Push this repo to GitHub.
2. Cloudflare dashboard, Workers & Pages, Create, Pages, Connect to Git, pick the repo.
3. Framework preset: None. Build command: empty. Output directory: `/`.
4. Every push redeploys in about a minute.

## Common edits
- **Livestream:** in `index.html`, find `STREAMS` near the top of the script. For the burial, paste the YouTube video id (the part after `/live/`) between the quotes on the line `{ title: "Burial", ... id: "" }`. Commit and push.
- **Programme and hymns:** the `#programme` section.
- **Tributes:** the `#tributes` section, one `.tribute` block each.
- **Captions:** edit `gallery/gallery.json`.

## Adding photos the quick way
In Drive, open the Photos folder, select all, Download (you get a zip). Unzip it, then:

    python scripts/add_photos.py ~/Downloads/Photos
    git add gallery && git commit -m "Add photos" && git push

Or ask Claude Code: "add the photos in ~/Downloads/Photos to the gallery".

## Gallery from Google Drive (automatic)
The workflow in `.github/workflows/sync-drive.yml` checks the Drive Photos folder every 30 minutes,
resizes new photos and commits them. Set it up once:

1. Google Cloud console: create a project, enable the **Google Drive API**.
2. IAM, Service accounts: create one, then Keys, Add key, JSON. Download the file.
3. In Drive, share the **Photos** folder with the service account's email (it ends in
   `iam.gserviceaccount.com`) as **Viewer**.
4. In GitHub, Settings, Secrets and variables, Actions:
   - Secret `GOOGLE_SERVICE_ACCOUNT_JSON`: paste the whole JSON key file.
   - Variable `DRIVE_FOLDER_ID`: the id at the end of the Photos folder's URL.
5. Actions tab, "Sync gallery from Google Drive", Run workflow, to test.

To add a caption, set the photo's description in Drive before it syncs, or edit `gallery.json` after.
