#!/bin/bash
# Runs the DM Dashboard tests against a built page. Linux with Google Chrome, Go, and: pip install playwright pillow
#   python3 tools/build_dm.py /tmp/rel && src/dm-workstation/tests/run.sh /tmp/rel/page [test names]
# webkit_mac.py checks the page in WebKit, the engine Macs use:
#   apt-get install gir1.2-webkit2-4.1 python3-gi xvfb imagemagick
#   then, in the printed folder: WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS=1 xvfb-run -s "-screen 0 1500x880x24" /usr/bin/python3.12 webkit_mac.py
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; PAGE="$(cd "${1:?folder with dm.html and base.html}" && pwd)"; shift; T="$(mktemp -d)"
cp "$HERE"/*.py "$PAGE"/dm.html "$PAGE"/base.html "$T"/; mkdir "$T/hubtest"; cp "$HERE"/hub/* "$HERE"/../../dm-exe/{assets,dmfind_sheet,dmnet,dmxfer,hard}.go "$T/hubtest/"
(cd "$T/hubtest" && CGO_ENABLED=0 GOFLAGS=-mod=mod go build -o hub .); echo "working in $T"; cd "$T"
for t in ${@:-upgrade session trader_editor trader_to_player styles sheet_style}; do echo "== $t"; python3 $t.py; done
