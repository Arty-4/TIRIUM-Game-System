# TIRIUM

Tools for the Tirium Milsim TTRPG.

## Get started
Download the launcher for your system from `dist/`:
- **Windows:** `dist/windows/TIRIUM.exe`
- **Mac:** `dist/mac/TIRIUM-Mac.zip` (unzip, right-click `TIRIUM.app` → Open the first time)

The launcher installs and updates the **Tirium Character Sheet** and **Tirium DM Dashboard** for your system, and can put a desktop shortcut for either one. In the launcher footer, enter this repository as `owner/name` once.

First run on Windows: SmartScreen may warn about an unknown publisher. Choose **More info → Run anyway**.

## Layout
- `manifest.json` – versions, file paths, checksums. The launcher reads this.
- `dist/` – built apps. Files over 20 MB are split into `.partN` pieces; the launcher joins and verifies them.
- `src/` – sheet html (split), DM dashboard html, launcher source.
- `tools/pack.py` – packs a folder of whole release files into `dist/` and rewrites `manifest.json`.

## Publishing an update
1. Put the new whole files in a folder (names listed at the top of `tools/pack.py`).
2. From the repo root: `python3 tools/pack.py <folder> --sheet-version 1.1.0`
3. Commit and push `dist/` and `manifest.json`. Launchers see the new version on their next check.
