#!/bin/bash
export PATH=$PATH:/usr/local/go/bin:/root/go/bin NO_PROXY= no_proxy= GOPROXY=direct GOSUMDB=off GOFLAGS=-mod=mod
cd /tmp/gow/sheetexe && python3 -c "open('sheet.html','wb').write(open('/tmp/rel2/sheet.html','rb').read().rstrip(b' '))" && GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -ldflags "-H=windowsgui" -o "/tmp/w/out2/TIRIUM Character Sheet.exe" . && ls -la "/tmp/w/out2/TIRIUM Character Sheet.exe"
