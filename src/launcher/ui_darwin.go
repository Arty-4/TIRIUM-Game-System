//go:build darwin

package main

import (
	"encoding/json"
	"os"
	"os/exec"
	"path/filepath"
	"strconv"
	"sync"

	"github.com/abemedia/go-webview"
	"github.com/ebitengine/purego"
	"github.com/ebitengine/purego/objc"
)

// The launcher is a standalone Mac window (WebKit), not a browser. If the native window cannot start
// (the wrapper script re-runs us with TIRIUM_BROWSER=1 after a crash), the old browser-window way is used.

var uiWinMu sync.Mutex
var uiWin webview.WebView

func useBrowser() bool { return os.Getenv("TIRIUM_BROWSER") != "" }

func sizeFile(name string) string { return filepath.Join(dataDir(), name+"-window.json") }

func loadSize(name string, dw, dh int) (int, int) {
	if b, err := os.ReadFile(sizeFile(name)); err == nil {
		var sz struct{ W, H float64 }
		if json.Unmarshal(b, &sz) == nil && sz.W >= 500 && sz.H >= 400 && sz.W < 8000 && sz.H < 6000 {
			return int(sz.W), int(sz.H)
		}
	}
	return dw, dh
}

const sizeJS = `(function(){try{var t=null;
var fit=function(){try{var sw=screen.availWidth,sh=screen.availHeight;if(sw>0&&sh>0&&(window.innerWidth>sw||window.innerHeight>sh)){window.__fitSize(Math.min(window.innerWidth,Math.floor(sw*0.96)),Math.min(window.innerHeight,Math.floor(sh*0.9)));return true;}}catch(e){}return false;};
window.addEventListener('load',function(){setTimeout(fit,300);});
window.addEventListener('resize',function(){clearTimeout(t);t=setTimeout(function(){if(fit())return;try{window.__saveSize(window.innerWidth,window.innerHeight);}catch(e){}},700);});
}catch(e){}})();`

func openWindow(title, name, url string, dw, dh int, done <-chan struct{}) {
	_ = os.MkdirAll(dataDir(), 0755)
	w := webview.New(false)
	if w == nil {
		_ = exec.Command("open", url).Start()
		if done != nil {
			<-done
		}
		return
	}
	defer w.Destroy()
	uiWinMu.Lock()
	uiWin = w
	uiWinMu.Unlock()
	w.SetTitle(title)
	ww, wh := loadSize(name, dw, dh)
	w.SetSize(ww, wh, webview.HintNone)
	_ = w.Bind("__saveSize", func(sw, sh float64) {
		if sw < 500 || sh < 400 {
			return
		}
		b, _ := json.Marshal(map[string]float64{"W": sw, "H": sh})
		_ = os.WriteFile(sizeFile(name), b, 0644)
	})
	_ = w.Bind("__fitSize", func(sw, sh float64) {
		w.Dispatch(func() { w.SetSize(int(sw), int(sh), webview.HintNone) })
	})
	_ = w.Bind("__openURL", func(u string) bool { return exec.Command("open", u).Start() == nil })
	w.Init(sizeJS)
	w.Dispatch(func() { installMenu(title) })
	if done != nil {
		go func() { <-done; w.Dispatch(func() { w.Terminate() }) }()
	}
	w.Navigate(url)
	w.Run()
}

func runUI(url string, done <-chan struct{}) {
	if useBrowser() {
		runUIBrowser(url, done)
		return
	}
	// if the native window cannot start for any reason, fall back to a browser window served by this same process
	func() {
		defer func() {
			if r := recover(); r != nil {
				macLog("native window failed, using the browser: %v", r)
				runUIBrowser(url, done)
			}
		}()
		openWindow("TIRIUM", "launcher", url, 1000, 740, done)
	}()
}

// hides the whole launcher app (the Mac way of getting it out of the way)
func minimizeUI() {
	if useBrowser() {
		minimizeBrowser()
		return
	}
	uiWinMu.Lock()
	w := uiWin
	uiWinMu.Unlock()
	if w == nil {
		return
	}
	w.Dispatch(func() {
		defer func() { _ = recover() }()
		_, _ = purego.Dlopen("/System/Library/Frameworks/AppKit.framework/AppKit", purego.RTLD_LAZY|purego.RTLD_GLOBAL)
		app := objc.ID(objc.GetClass("NSApplication")).Send(objc.RegisterName("sharedApplication"))
		app.Send(objc.RegisterName("hide:"), 0)
	})
}

// The handbook opens as a second copy of this program in handbook mode (one window per process).
func openHandbookWindow(url string) error {
	if useBrowser() {
		return openHandbookBrowser(url)
	}
	exe, err := os.Executable()
	if err != nil {
		return err
	}
	return exec.Command(exe, "--handbook", url).Start()
}

func runHandbookWindow(url string) {
	openWindow("Tirium Field Handbook", "handbook-"+strconv.Itoa(0), url, 1100, 820, nil)
}
