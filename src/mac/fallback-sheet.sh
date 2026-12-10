#!/bin/bash
# Opens the Tirium sheet in its own app-style window (Chrome, Edge, Brave or Chromium),
# with its own saved-data folder. Falls back to your default browser.
DIR="$(cd "$(dirname "$0")" && pwd)"
SHEET="$DIR/sheet.html"
DATA="$HOME/Library/Application Support/TiriumSheet/profile"
mkdir -p "$DATA"
# First run: open at a default size. After that the browser remembers the size you dragged the window to.
SIZE="--window-size=1400,900"
[ -f "$DATA/.has-run" ] && SIZE=""
touch "$DATA/.has-run"
for B in "Google Chrome" "Microsoft Edge" "Brave Browser" "Chromium"; do
  for P in "/Applications/$B.app" "$HOME/Applications/$B.app"; do
    if [ -d "$P" ]; then
      # Already running with this sheet's profile? Just bring that window forward instead of opening another.
      PID=$(pgrep -f -- "--user-data-dir=$DATA" | sort -n | head -1)
      if [ -n "$PID" ]; then
        # Bring that window forward. Un-minimize is best effort (needs Accessibility permission); the raise itself needs none.
        osascript -e "tell application \"System Events\"
try
set p to first process whose unix id is $PID
set value of attribute \"AXMinimized\" of every window of p to false
end try
end tell" >/dev/null 2>&1
        osascript -l JavaScript -e "ObjC.import('AppKit'); var a = $.NSRunningApplication.runningApplicationWithProcessIdentifier($PID); if (a) { a.activateWithOptions(3); }" >/dev/null 2>&1
        exit 0
      fi
      exec "$P/Contents/MacOS/$B" --app="file://$SHEET" --user-data-dir="$DATA" $SIZE --no-first-run --no-default-browser-check
    fi
  done
done
open "$SHEET"
