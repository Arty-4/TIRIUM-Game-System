package main

import (
	"fmt"
	"net"
	"strings"
	"time"
)

// findDM listens for the DM Dashboard's UDP beacon for a few seconds and returns "ip:port" (or "").
func findDM() string {
	pc, err := net.ListenPacket("udp4", fmt.Sprintf(":%d", 47301))
	if err != nil {
		return ""
	}
	defer pc.Close()
	pc.SetReadDeadline(time.Now().Add(3500 * time.Millisecond))
	buf := make([]byte, 512)
	for {
		n, addr, err := pc.ReadFrom(buf)
		if err != nil {
			return ""
		}
		p := strings.Split(string(buf[:n]), "|")
		if len(p) >= 2 && p[0] == "TIRIUMDM" {
			h, _, _ := net.SplitHostPort(addr.String())
			return h + ":" + p[1]
		}
	}
}
