package main

import (
	"fmt"
	"net"
	"strings"
	"sync"
	"time"
)

// The DM Dashboard announces itself with a UDP beacon. A background listener remembers the latest one,
// so asking for it from the page is instant and never freezes the window.
var (
	dmMu   sync.Mutex
	dmAddr string
	dmSeen time.Time
)

func startDMListener() {
	go func() {
		for {
			pc, err := net.ListenPacket("udp4", fmt.Sprintf(":%d", 47301))
			if err != nil {
				time.Sleep(10 * time.Second)
				continue
			}
			buf := make([]byte, 512)
			for {
				_ = pc.SetReadDeadline(time.Now().Add(30 * time.Second))
				n, addr, err := pc.ReadFrom(buf)
				if err != nil {
					if ne, ok := err.(net.Error); ok && ne.Timeout() {
						continue
					}
					break
				}
				p := strings.Split(string(buf[:n]), "|")
				if len(p) >= 2 && p[0] == "TIRIUMDM" {
					h, _, _ := net.SplitHostPort(addr.String())
					dmMu.Lock()
					dmAddr, dmSeen = h+":"+p[1], time.Now()
					dmMu.Unlock()
				}
			}
			pc.Close()
			time.Sleep(5 * time.Second)
		}
	}()
}

// findDM returns the last DM address heard in the past two minutes, or "".
func findDM() string {
	dmMu.Lock()
	defer dmMu.Unlock()
	if dmAddr != "" && time.Since(dmSeen) < 2*time.Minute {
		return dmAddr
	}
	return ""
}
