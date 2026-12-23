#!/bin/bash
# Starts the launcher as the app's own process (so the Dock icon, hide and re-open behave normally).
# It never opens a browser by itself: the native window is the launcher. (An older version treated a Cmd+Q quit as a
# crash and opened a blank browser window on the next start.)
D="$(cd "$(dirname "$0")/../Resources" && pwd)"
if [ "$(uname -m)" = "arm64" ]; then B="$D/tirium-darwin-arm64"; else B="$D/tirium-darwin-amd64"; fi
xattr -dr com.apple.quarantine "$D/.." >/dev/null 2>&1
chmod +x "$D/tirium-darwin-arm64" "$D/tirium-darwin-amd64" 2>/dev/null
L="$HOME/Library/Logs/Tirium"; mkdir -p "$L"
export WEBVIEW_PATH="$D/../Frameworks"
rm -f "$HOME/Library/Application Support/TIRIUM/running.marker"
exec "$B" >>"$L/TIRIUM.out.log" 2>&1
