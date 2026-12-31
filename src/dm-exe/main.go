package main

import (
	_ "embed"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"

	"github.com/jchv/go-webview2"
)

//go:embed dm.html
var page []byte

const titleJS = `(function(){if(window.top!==window)return;function s(){try{window.__setTitle(document.title||'Tirium DM Dashboard')}catch(e){}}
s();window.addEventListener('DOMContentLoaded',s);setInterval(s,2000);})();`

func main() {
	p := filepath.Join(os.TempDir(), "tirium_dm_dashboard.html")
	if err := os.WriteFile(p, page, 0644); err != nil {
		os.Exit(1)
	}
	w := webview2.NewWithOptions(webview2.WebViewOptions{
		AutoFocus: true,
		WindowOptions: webview2.WindowOptions{
			Title: "Tirium DM Dashboard", Width: 1500, Height: 950, IconId: 1, Center: true,
		},
	})
	if w == nil {
		// No WebView2 runtime: open the page in the default browser instead.
		_ = exec.Command("rundll32", "url.dll,FileProtocolHandler", p).Start()
		return
	}
	defer w.Destroy()
	w.SetSize(1500, 950, webview2.HintNone)
	w.Bind("__setTitle", func(t string) { w.SetTitle(t) })
	w.Bind("__saveAs", func(name, b64 string) string { return saveAsDialog(uintptr(w.Window()), name, b64) })
	go func() { _ = startHub(dmHostName()) }()
	w.Init(fmt.Sprintf("window.__ASSET_BASE=%q;", startAssets(47310)))
	w.Init(titleJS)
	installFrame(w)
	w.Navigate("file:///" + filepath.ToSlash(p))
	w.Run()
}
