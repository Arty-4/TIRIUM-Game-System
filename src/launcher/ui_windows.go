//go:build windows

package main

import (
	"os"
	"os/exec"
	"path/filepath"
	"syscall"
	"unsafe"

	"github.com/jchv/go-webview2"
)

var (
	user32   = syscall.NewLazyDLL("user32.dll")
	pFindWin = user32.NewProc("FindWindowW")
	pShowWin = user32.NewProc("ShowWindow")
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
	// The launcher keeps its own browser data in its own folder and wipes it on every start.
	// (The Character Sheet and DM Dashboard have their own, separate folders and are never touched.)
	wvDir := filepath.Join(dataDir(), "webview")
	_ = os.RemoveAll(wvDir)
	_ = os.MkdirAll(wvDir, 0755)
	w := webview2.NewWithOptions(webview2.WebViewOptions{
		DataPath:  wvDir,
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
	installFrame(w)
	w.Navigate(url)
	go func() { <-done; w.Terminate() }()
	w.Run()
}
