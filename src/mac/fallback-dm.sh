#!/bin/bash
# Opens the Tirium DM dashboard in its own app-style window (Chrome, Edge, Brave or Chromium),
# with its own saved-data folder. Falls back to your default browser.
DIR="$(cd "$(dirname "$0")" && pwd)"
PAGE="$DIR/dm.html"
DATA="$HOME/Library/Application Support/TiriumDM/profile"
mkdir -p "$DATA"
# First run: open at a default size. After that the browser remembers the size you dragged the window to.
SIZE="--window-size=1400,900"
[ -f "$DATA/.has-run" ] && SIZE=""
touch "$DATA/.has-run"
for B in "Google Chrome" "Microsoft Edge" "Brave Browser" "Chromium"; do
  for P in "/Applications/$B.app" "$HOME/Applications/$B.app"; do
    if [ -d "$P" ]; then
      exec "$P/Contents/MacOS/$B" --app="file://$PAGE" --user-data-dir="$DATA" $SIZE --no-first-run --no-default-browser-check
    fi
  done
done
open "$PAGE"
