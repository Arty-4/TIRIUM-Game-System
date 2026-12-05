//go:build windows

package main

import (
	"os/exec"
	"syscall"

	"github.com/jchv/go-webview2"
)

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
