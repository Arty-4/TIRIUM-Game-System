package main

import (
	"encoding/json"
	"os"
	"os/exec"
	"path/filepath"
	"syscall"
	"time"
	"unsafe"

	"github.com/jchv/go-webview2"
)

// dumpMain runs in a short-lived hidden copy of this program: it opens one old WebView2 profile with the real
// browser engine, so every storage format is understood, and writes the sheet's saved characters to a file.
func dumpMain(profile, out string) {
	p := filepath.Join(os.TempDir(), "tirium_profile_dump.html")
	_ = os.WriteFile(p, []byte("<!doctype html><html><head><meta charset=utf-8></head><body></body></html>"), 0644)
	w := webview2.NewWithOptions(webview2.WebViewOptions{
		DataPath: profile,
		WindowOptions: webview2.WindowOptions{
			Title: "Tirium profile reader", Width: 200, Height: 120, Center: false,
		},
	})
	if w == nil {
		os.Exit(2)
	}
	defer w.Destroy()
	if h := uintptr(w.Window()); h != 0 {
		syscall.NewLazyDLL("user32.dll").NewProc("ShowWindow").Call(h, 0)
	}
	done := false
	w.Bind("__dump", func(s string) {
		if !done {
			done = true
			_ = os.WriteFile(out, []byte(s), 0644)
			w.Terminate()
		}
	})
	w.Init(`document.addEventListener('DOMContentLoaded',function(){var o={};try{for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);if(k==='tirium_blackfox1_character_v3'||k==='tirium_library_v1'||k.indexOf('tirium_char_')===0)o[k]=localStorage.getItem(k);}}catch(e){}window.__dump(JSON.stringify(o));});`)
	w.Navigate("file:///" + filepath.ToSlash(p))
	// safety net: never linger
	go func() { time.Sleep(25 * time.Second); os.Exit(3) }()
	w.Run()
}

// runDump asks a helper copy of this program to read one profile folder. Returns nil when it could not.
func runDump(profile string) map[string]string {
	out := filepath.Join(os.TempDir(), "tirium_dump_"+time.Now().Format("150405.000")+".json")
	defer os.Remove(out)
	cmd := exec.Command(os.Args[0], "--dump", profile, out)
	cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true}
	if err := cmd.Start(); err != nil {
		return nil
	}
	fin := make(chan struct{})
	go func() { _ = cmd.Wait(); close(fin) }()
	select {
	case <-fin:
	case <-time.After(30 * time.Second):
		_ = cmd.Process.Kill()
		return nil
	}
	b, err := os.ReadFile(out)
	if err != nil {
		return nil
	}
	m := map[string]string{}
	if json.Unmarshal(b, &m) != nil {
		return nil
	}
	return m
}

var _ = unsafe.Pointer(nil)
