#!/bin/bash
# Starts the launcher as the app's own process (so the Dock icon, hide and re-open behave normally).
# The launcher leaves a marker file while it runs and removes it when it closes normally. If a marker is left over with
# no program behind it, the last run crashed, so this run opens the launcher in a browser window instead.
D="$(cd "$(dirname "$0")/../Resources" && pwd)"
if [ "$(uname -m)" = "arm64" ]; then B="$D/tirium-darwin-arm64"; else B="$D/tirium-darwin-amd64"; fi
xattr -dr com.apple.quarantine "$D/.." >/dev/null 2>&1
chmod +x "$D/tirium-darwin-arm64" "$D/tirium-darwin-amd64" 2>/dev/null
L="$HOME/Library/Logs/Tirium"; mkdir -p "$L"
MK="$HOME/Library/Application Support/TIRIUM/running.marker"
if [ -f "$MK" ]; then
  P="$(cat "$MK" 2>/dev/null)"
  if [ -z "$P" ] || ! kill -0 "$P" 2>/dev/null; then
    echo "$(date +%T) the last launch did not close normally, using the browser window this time" >>"$L/TIRIUM.log"
    rm -f "$MK"
    export TIRIUM_BROWSER=1
  fi
fi
exec "$B" >>"$L/TIRIUM.out.log" 2>&1
