package main

import (
	_ "embed"
	"fmt"
	"strings"
	"syscall"
	"unsafe"

	"github.com/jchv/go-webview2"
)

//go:embed titlebar.js
var titleBarJS string

var (
	u32           = syscall.NewLazyDLL("user32.dll")
	pGetWindowRect = u32.NewProc("GetWindowRect")
	pSetWindowPos  = u32.NewProc("SetWindowPos")
	pShowWindow    = u32.NewProc("ShowWindow")
	pReleaseCap    = u32.NewProc("ReleaseCapture")
	pSendMessage   = u32.NewProc("SendMessageW")
	pGetLong       = u32.NewProc("GetWindowLongPtrW")
	pSetLong       = u32.NewProc("SetWindowLongPtrW")
	pMonFromWin    = u32.NewProc("MonitorFromWindow")
	pGetMonInfo    = u32.NewProc("GetMonitorInfoW")
)

type rect struct{ L, T, R, B int32 }
type monInfo struct {
	Size    uint32
	Monitor rect
	Work    rect
	Flags   uint32
}

const (
	wsCaption    = 0x00C00000
	wsThickFrame = 0x00040000
	swpNoZ       = 0x0004
	swpNoMove    = 0x0002
	swpNoSize    = 0x0001
	swpFrame     = 0x0020
	swpNoAct     = 0x0010
)

var (
	zoomed   bool
	restoreR rect
)

// installFrame removes the Windows title bar and wires the in-page title bar buttons and resize edges.
func installFrame(w webview2.WebView) {
	hwnd := uintptr(w.Window())
	if hwnd == 0 {
		return
	}
	st, _, _ := pGetLong.Call(hwnd, ^uintptr(15)) // GWL_STYLE = -16
	st &^= wsCaption | wsThickFrame
	idx := ^uintptr(15)
	pSetLong.Call(hwnd, idx, st)
	pSetWindowPos.Call(hwnd, 0, 0, 0, 0, 0, swpNoMove|swpNoSize|swpNoZ|swpNoAct|swpFrame)
	getRect := func() rect { var r rect; pGetWindowRect.Call(hwnd, uintptr(unsafe.Pointer(&r))); return r }
	setRect := func(r rect) {
		pSetWindowPos.Call(hwnd, 0, uintptr(r.L), uintptr(r.T), uintptr(r.R-r.L), uintptr(r.B-r.T), swpNoZ|swpNoAct)
	}
	// Fit the window on the screen: small or scaled displays are shorter than 1500x950, which pushed the top bar off the screen.
	fit := func() {
		h, _, _ := pMonFromWin.Call(hwnd, 2)
		mi := monInfo{Size: uint32(unsafe.Sizeof(monInfo{}))}
		if ok, _, _ := pGetMonInfo.Call(h, uintptr(unsafe.Pointer(&mi))); ok == 0 {
			return
		}
		r := getRect()
		ww, hh := r.R-r.L, r.B-r.T
		aw, ah := mi.Work.R-mi.Work.L, mi.Work.B-mi.Work.T
		if ww > aw {
			ww = aw
		}
		if hh > ah {
			hh = ah
		}
		x, y := r.L, r.T
		if x < mi.Work.L || x+ww > mi.Work.R {
			x = mi.Work.L + (aw-ww)/2
		}
		if y < mi.Work.T || y+hh > mi.Work.B {
			y = mi.Work.T + (ah-hh)/2
		}
		if x != r.L || y != r.T || ww != r.R-r.L || hh != r.B-r.T {
			setRect(rect{x, y, x + ww, y + hh})
		}
	}
	fit()
	toggleMax := func() {
		if zoomed {
			setRect(restoreR)
			zoomed = false
			return
		}
		restoreR = getRect()
		h, _, _ := pMonFromWin.Call(hwnd, 2) // MONITOR_DEFAULTTONEAREST
		mi := monInfo{Size: uint32(unsafe.Sizeof(monInfo{}))}
		pGetMonInfo.Call(h, uintptr(unsafe.Pointer(&mi)))
		setRect(mi.Work)
		zoomed = true
	}
	w.Bind("__win", func(cmd string) {
		switch cmd {
		case "min":
			pShowWindow.Call(hwnd, 6)
		case "max":
			toggleMax()
		case "close":
			pSendMessage.Call(hwnd, 0x0010, 0, 0) // WM_CLOSE
		case "drag":
			if zoomed {
				r := getRect()
				rr := restoreR
				ww, hh := rr.R-rr.L, rr.B-rr.T
				setRect(rect{r.L, r.T, r.L + ww, r.T + hh})
				zoomed = false
			}
			pReleaseCap.Call()
			pSendMessage.Call(hwnd, 0x00A1, 2, 0) // WM_NCLBUTTONDOWN, HTCAPTION
		}
	})
	w.Bind("__getRect", func() string {
		r := getRect()
		return fmt.Sprintf("%d,%d,%d,%d", r.L, r.T, r.R, r.B)
	})
	w.Bind("__setRect", func(x, y, ww, hh int) {
		if ww < 900 {
			ww = 900
		}
		if hh < 600 {
			hh = 600
		}
		zoomed = false
		setRect(rect{int32(x), int32(y), int32(x + ww), int32(y + hh)})
	})
	w.Bind("__fitWin", func() { fit() })
	w.Init(strings.TrimSpace(titleBarJS))
}
