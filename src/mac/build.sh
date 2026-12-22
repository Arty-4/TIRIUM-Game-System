#!/bin/bash
# Builds the two native Mac apps (Tirium Character Sheet and Tirium DM Dashboard) into $OUT (default ./out).
# Needs Go. Works from Linux, Windows or a Mac: no C compiler or macOS SDK needed.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$HERE/../.."
OUT="${OUT:-$HERE/out}"; SHEET_HTML="${SHEET_HTML:?path to sheet.html}"; DM_HTML="${DM_HTML:?path to dm.html}"
VER="${VER:-1.0}"
export CGO_ENABLED=0
cd "$HERE"
GOOS=darwin GOARCH=arm64 go build -trimpath -ldflags "-s -w" -o "$OUT/tmp/tirium-arm64" .
GOOS=darwin GOARCH=amd64 go build -trimpath -ldflags "-s -w" -o "$OUT/tmp/tirium-amd64" .
python3 "$ROOT/tools/macfat.py" "$OUT/tmp/tirium" "$OUT/tmp/tirium-arm64" "$OUT/tmp/tirium-amd64"
MOD="$(go list -m -f '{{.Dir}}' github.com/abemedia/go-webview)"
python3 "$ROOT/tools/macfat.py" "$OUT/tmp/libwebview.dylib" "$MOD/embedded/darwin_arm64/libwebview.dylib" "$MOD/embedded/darwin_amd64/libwebview.dylib"
mk() { # name id html icon fallback
  A="$OUT/$1.app/Contents"; rm -rf "$OUT/$1.app"; mkdir -p "$A/MacOS" "$A/Resources" "$A/Frameworks"
  cp "$OUT/tmp/tirium" "$A/MacOS/tirium-bin"; chmod +x "$A/MacOS/tirium-bin"
  cat > "$A/MacOS/tirium" <<'LA'
#!/bin/bash
# Starts the native window. If it crashes or fails, the older browser-window way opens instead, so the app always opens.
D="$(cd "$(dirname "$0")" && pwd)"; R="$D/../Resources"
L="$HOME/Library/Logs/Tirium"; mkdir -p "$L"
N="$(basename "$(cd "$D/../.." && pwd)" .app)"
"$D/tirium-bin" "$@" >>"$L/$N.out.log" 2>&1
rc=$?
if [ "$rc" -ne 0 ]; then
  echo "$(date +%T) native exited with code $rc, using the fallback" >>"$L/$N.log"
  exec /bin/bash "$R/fallback.sh"
fi
LA
  chmod +x "$A/MacOS/tirium"; cp "$OUT/tmp/libwebview.dylib" "$A/Frameworks/libwebview.dylib"; chmod 644 "$A/Frameworks/libwebview.dylib"
  cp "$3" "$A/Resources/$6"; cp "$4" "$A/Resources/app.icns"; cp "$5" "$A/Resources/fallback.sh"; chmod +x "$A/Resources/fallback.sh"
  cat > "$A/Info.plist" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleName</key><string>$1</string>
<key>CFBundleDisplayName</key><string>$1</string>
<key>CFBundleIdentifier</key><string>$2</string>
<key>CFBundleVersion</key><string>$VER</string>
<key>CFBundleShortVersionString</key><string>$VER</string>
<key>CFBundleExecutable</key><string>tirium</string>
<key>CFBundleIconFile</key><string>app</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>NSPrincipalClass</key><string>NSApplication</string>
<key>NSHighResolutionCapable</key><true/>
<key>LSMinimumSystemVersion</key><string>11.0</string>
<key>NSAppTransportSecurity</key><dict><key>NSAllowsArbitraryLoads</key><true/><key>NSAllowsLocalNetworking</key><true/></dict>
<key>NSLocalNetworkUsageDescription</key><string>Finds your game master's computer on the local network so messages, money and live status can reach you.</string>
</dict></plist>
PL
}
mk "Tirium Character Sheet" com.artygames.tirium.sheet "$SHEET_HTML" "${SHEET_ICNS:?}" "${SHEET_FALLBACK:?}" sheet.html
mk "Tirium DM Dashboard" com.artygames.tirium.dm "$DM_HTML" "${DM_ICNS:?}" "${DM_FALLBACK:?}" dm.html
rm -rf "$OUT/tmp"
