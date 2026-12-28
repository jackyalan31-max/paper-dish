# Paper Dish · 论文培养皿

Some papers sit unread long enough to start a civilization.

[中文说明](README.zh-CN.md) · [Download standalone HTML](https://github.com/jackyalan31-max/paper-dish/raw/refs/heads/main/Paper-Dish.html) · [Release history](https://github.com/jackyalan31-max/paper-dish/releases)

![Pixel lab concept preview with four aging dishes](docs/screenshots/preview.webp)

Open the downloaded **Paper-Dish.html** in desktop Chrome or Edge. No Python, account or server required. Switch to English with the header button. The four sample papers are fictional. Try **+90d**, then **Rescue one**.

- **Remember folder** adds a directory including subfolders. Repeat for other folders. Allow read access only. On startup each available folder is rescanned. Use **Folders & help** to restore access, rescan or forget a folder.
- **Open folder once** or **Select PDFs** replaces only the current view. Use **Scan all** to return to saved folders. Browser support for persistent access varies, especially on file URLs. Use the same browser profile and file location.
- Click a dish to open a trusted PDF in your browser. Requesting the PDF resets its timer, even if the viewer later fails. Mark it finished separately. Rescue prioritizes unfinished papers at least three days old in the current filter.
- Spots appear at 3 days, mold at 14 and civilization at 90. Before the first open, age uses file modification time. These stages are playful illustrations.

## Privacy and limits

The page sends no files or filenames to a server. It keeps handles and path lists in IndexedDB and reading state in localStorage. Forgetting a folder does not erase reading history or revoke browser permissions. Clear site data and permissions to reset both. Local and hosted copies do not sync. Browser storage may be lost. Use trusted PDF files only.

New means a new relative path since the last successful scan of that folder. Renames and moves may appear new. Reading records use relative path, size and modification time. Changed files can reset history and identical keys can share history. No content deduplication. The old Python JSON is not imported.

## Development

Run `python3 build.py` to embed the local artwork, styles and scripts into both HTML entry points. Run `node tests/local.cjs` for simulation checks. For browser checks install Playwright, run `npx playwright install chromium` and `node tests/browser.cjs`. Set CHANNEL=msedge with Edge installed to check Edge. For static hosting serve docs/ over HTTPS. Open #demo to skip automatic scanning.

[Legacy Python app](legacy/README.md) · [Changes](CHANGELOG.md) · [MIT](LICENSE). The pixel lab is AI-generated artwork made for this project.
