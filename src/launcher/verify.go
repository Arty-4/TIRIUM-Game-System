package main

import (
	"crypto/sha256"
	"encoding/hex"
	"io"
	"os"
	"path/filepath"
	"strings"
)

// verifyInstall checks that an installed app is complete. On Windows the program file is also checked against the release
// checksum when the installed version is the current one. Anything wrong is listed in plain words.
func verifyInstall(p string, fr *fileRef) []string {
	var issues []string
	fi, err := os.Stat(p)
	if err != nil {
		return []string{"The app file is missing."}
	}
	if fi.IsDir() { // Mac app bundle
		for _, need := range []string{"Contents/Info.plist", "Contents/MacOS"} {
			if _, e := os.Stat(filepath.Join(p, need)); e != nil {
				issues = append(issues, "Part of the app is missing ("+need+").")
			}
		}
		if es, e := os.ReadDir(filepath.Join(p, "Contents", "MacOS")); e == nil && len(es) == 0 {
			issues = append(issues, "The app has no program inside it.")
		}
		return issues
	}
	if fi.Size() < 1<<20 {
		issues = append(issues, "The app file is too small, so it is probably damaged.")
	}
	if fr != nil && fr.SHA256 != "" && !strings.HasSuffix(strings.ToLower(fr.Path), ".zip") {
		f, e := os.Open(p)
		if e != nil {
			return append(issues, "The app file cannot be read.")
		}
		defer f.Close()
		h := sha256.New()
		io.Copy(h, f)
		if !strings.EqualFold(hex.EncodeToString(h.Sum(nil)), fr.SHA256) {
			issues = append(issues, "The app file does not match the release (damaged or changed).")
		}
	}
	return issues
}
