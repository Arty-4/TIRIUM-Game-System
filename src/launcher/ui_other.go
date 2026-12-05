//go:build !windows

package main

import (
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
)

func hide(c *exec.Cmd) {}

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
						"--window-size=1000,740", "--no-first-run", "--no-default-browser-check").Start()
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
