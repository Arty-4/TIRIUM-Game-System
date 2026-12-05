//go:build windows

package main

import (
	"os/exec"
	"syscall"
	"unsafe"

	"github.com/jchv/go-webview2"
)

var (
	user32     = syscall.NewLazyDLL("user32.dll")
	pFindWin   = user32.NewProc("FindWindowW")
	pShowWin   = user32.NewProc("ShowWindow")
)

func minimizeUI() {
	t, _ := syscall.UTF16PtrFromString("TIRIUM")
	h, _, _ := pFindWin.Call(0, uintptr(unsafe.Pointer(t)))
	if h != 0 {
		pShowWin.Call(h, 6)
	}
}

func hide(c *exec.Cmd) { c.SysProcAttr = &syscall.SysProcAttr{HideWindow: true} }

func runUI(url string, done <-chan struct{}) {
	w := webview2.NewWithOptions(webview2.WebViewOptions{
		AutoFocus: true,
		WindowOptions: webview2.WindowOptions{
			Title: "TIRIUM", Width: 1000, Height: 740, IconId: 1, Center: true,
		},
	})
	if w == nil {
		_ = exec.Command("rundll32", "url.dll,FileProtocolHandler", url).Start()
		<-done
		return
	}
	defer w.Destroy()
	w.SetSize(1000, 740, webview2.HintNone)
	w.Navigate(url)
	go func() { <-done; w.Terminate() }()
	w.Run()
}
