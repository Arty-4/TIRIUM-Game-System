# TIRIUM

Tools for the Tirium Milsim TTRPG: the **Character Sheet**, the **DM Dashboard**, and the **TIRIUM launcher** that installs and updates them.

## Install the launcher

[![Download for Windows](https://img.shields.io/badge/Download%20for-Windows-2aaf83?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/Arty-4/TIRIUM-Game-System/raw/main/dist/windows/TIRIUM.exe)
[![Download for Mac](https://img.shields.io/badge/Download%20for-Mac-2aaf83?style=for-the-badge&logo=apple&logoColor=white)](https://github.com/Arty-4/TIRIUM-Game-System/raw/main/dist/mac/TIRIUM-Mac.zip)

1. Click the button for your system and open the file.
2. **Windows:** if SmartScreen warns about an unknown publisher, choose **More info → Run anyway**.
   **Mac:** unzip, then right-click `TIRIUM.app` → **Open** the first time.
3. In the launcher, press **Install** on the Character Sheet and/or DM Dashboard. It downloads the right version for your system, and shows what's new when an update is ready.

**Updating the launcher:** click the same button again. It always downloads the newest launcher straight from this repo's `dist` folder. Replace your old copy with the new one. (The launcher shows a banner when a newer version is out. Updates for the Character Sheet and DM Dashboard happen inside the launcher.)

The launcher also makes desktop shortcuts, can minimize or close itself after launching an app, and has the **Field Handbook** built in so you can read the rules without opening anything else.

## Layout
- `manifest.json` – versions, file paths, checksums. The launcher reads this.
- `changelog.json` – the changelog history shown in the launcher.
- `dist/` – built apps. Files over 20 MB are split into `.partN` pieces; the launcher joins and verifies them.
- `src/` – sheet html (split), DM dashboard html, handbook, launcher source.
- `tools/pack.py` – packs a folder of whole release files into `dist/` and rewrites `manifest.json`.

- `src/dm-workstation/` – the DM Dashboard's desktop, styles and live trader editor. `tools/build_dm.py` builds the finished DM apps from it and `src/dm`.
- `CLAUDE.md` – how the pieces fit together, for whoever works on this next.

## Publishing an update
1. Put the new whole files in a folder (names are listed at the top of `tools/pack.py`).
2. From the repo root: `python3 tools/pack.py <folder> --sheet-version 1.1.0 --sheet-log "What changed"`
3. Commit and push `dist/`, `manifest.json` and `changelog.json`. Launchers see the update on their next check.
