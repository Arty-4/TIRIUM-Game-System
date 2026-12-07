//go:build !windows

package main

import (
	"encoding/json"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"time"
)

func hide(c *exec.Cmd) {}

// isBlankTab reports whether a page is the blank new-tab page Chrome-family browsers open.
func isBlankTab(u string) bool {
	for _, p := range []string{"chrome://newtab", "chrome://new-tab-page", "chrome-search://", "edge://newtab", "brave://newtab", "https://www.google.com/_/chrome/newtab", "https://www.google.com/webhp"} {
		if strings.HasPrefix(u, p) {
			return true
		}
	}
	return u == "https://www.google.com" || u == "https://www.google.com/" || strings.HasPrefix(u, "https://www.google.com/?")
}

// watchBlankTabs: clicking the Dock icon of a running --app window makes Chrome open a blank new-tab
// window. This closes that window and puts our own window (the one whose address starts with keep)
// back in front. It reads the browser's local debugging port from the profile folder and ends when
// stop closes or the browser has gone away.
func watchBlankTabs(prof, keep string, stop <-chan struct{}) {
	port := ""
	for i := 0; i < 100 && port == ""; i++ {
		if b, err := os.ReadFile(filepath.Join(prof, "DevToolsActivePort")); err == nil {
			port = strings.TrimSpace(strings.SplitN(string(b), "\n", 2)[0])
		}
		if port == "" {
			select {
			case <-stop:
				return
			case <-time.After(200 * time.Millisecond):
			}
		}
	}
	if port == "" {
		return
	}
	base := "http://127.0.0.1:" + port
	cl := &http.Client{Timeout: 2 * time.Second}
	fails := 0
	for {
		select {
		case <-stop:
			return
		case <-time.After(300 * time.Millisecond):
		}
		resp, err := cl.Get(base + "/json/list")
		if err != nil {
			if fails++; fails > 20 {
				return
			}
			continue
		}
		fails = 0
		var ts []struct {
			ID   string `json:"id"`
			Type string `json:"type"`
			URL  string `json:"url"`
		}
		err = json.NewDecoder(resp.Body).Decode(&ts)
		resp.Body.Close()
		if err != nil {
			continue
		}
		sid, closed := "", false
		for _, t := range ts {
			if t.Type != "page" {
				continue
			}
			if keep != "" && strings.HasPrefix(t.URL, keep) {
				if sid == "" {
					sid = t.ID
				}
			} else if isBlankTab(t.URL) {
				if r, e := cl.Get(base + "/json/close/" + t.ID); e == nil {
					r.Body.Close()
				}
				closed = true
			}
		}
		if closed && sid != "" {
			if r, e := cl.Get(base + "/json/activate/" + sid); e == nil {
				r.Body.Close()
			}
		}
	}
}

func runUI(url string, done <-chan struct{}) {
	h, _ := os.UserHomeDir()
	prof := filepath.Join(dataDir(), "profile")
	_ = os.RemoveAll(prof) // launcher-only browser data, wiped on every start
	_ = os.MkdirAll(prof, 0755)
	if runtime.GOOS == "darwin" {
		for _, b := range []string{"Google Chrome", "Microsoft Edge", "Brave Browser", "Chromium"} {
			for _, p := range []string{"/Applications/" + b + ".app", filepath.Join(h, "Applications", b+".app")} {
				if _, err := os.Stat(p); err == nil {
					_ = exec.Command(filepath.Join(p, "Contents", "MacOS", b), "--app="+url, "--user-data-dir="+prof,
						"--window-size=1000,740", "--remote-debugging-port=0", "--no-first-run", "--no-default-browser-check").Start()
					go watchBlankTabs(prof, url, done)
					<-done
					return
				}
			}
		}
		_ = exec.Command("open", url).Start()
	} else {
		_ = exec.Command("xdg-open", url).Start()
	}
	<-done
}

func minimizeUI() {
	if runtime.GOOS != "darwin" {
		return
	}
	for _, b := range []string{"Google Chrome", "Microsoft Edge", "Brave Browser", "Chromium"} {
		_ = exec.Command("osascript", "-e", `if application "`+b+`" is running then tell application "`+b+`" to set miniaturized of (every window whose title is "TIRIUM") to true`).Run()
	}
}

func runHandbookWindow(url string) {}

// openHandbookWindow opens the handbook in its own app-style window (Chrome-family --app window on
// a Mac), not a browser tab.
func openHandbookWindow(url string) error {
	if runtime.GOOS == "darwin" {
		h, _ := os.UserHomeDir()
		prof := filepath.Join(dataDir(), "profile-hb")
		_ = os.MkdirAll(prof, 0755)
		_ = os.Remove(filepath.Join(prof, "DevToolsActivePort"))
		for _, b := range []string{"Google Chrome", "Microsoft Edge", "Brave Browser", "Chromium"} {
			for _, p := range []string{"/Applications/" + b + ".app", filepath.Join(h, "Applications", b+".app")} {
				if _, err := os.Stat(p); err == nil {
					err := exec.Command(filepath.Join(p, "Contents", "MacOS", b), "--app="+url, "--user-data-dir="+prof,
						"--window-size=1100,820", "--remote-debugging-port=0", "--no-first-run", "--no-default-browser-check").Start()
					if err == nil {
						go watchBlankTabs(prof, url, nil)
					}
					return err
				}
			}
		}
	}
	return openInBrowser(url)
}
