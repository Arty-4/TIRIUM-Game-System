//go:build darwin

package main

import (
	"encoding/json"
	"os"
	"path/filepath"
	"strconv"
	"strings"
)

// Characters saved by the older Chrome-window version of the app (and by the plain html file opened in a browser)
// live in that browser's profile. Read-only: look through every profile that could hold them and hand any saved
// characters to the page, which adds the ones it does not already have to the Library. Nothing is moved,
// copied over or deleted.
func findOldCharacters(logPath string) string {
	var lg strings.Builder
	defer func() { _ = os.WriteFile(logPath, []byte(lg.String()), 0644) }()
	lg.WriteString("app: " + os.Args[0] + "\n")
	keep := func(k string) bool {
		return k == "tirium_blackfox1_character_v3" || k == "tirium_library_v1" || strings.HasPrefix(k, "tirium_char_")
	}
	out := map[string]map[string]string{}
	total := 0
	add := func(base string, got map[string]string) {
		for k, v := range got {
			lg.WriteString("    " + k + " (" + strconv.Itoa(len(v)) + " bytes)\n")
			total += len(v)
		}
		if len(got) > 0 && total < 120<<20 {
			out[base] = got
		}
	}
	home, _ := os.UserHomeDir()
	as := filepath.Join(home, "Library", "Application Support")
	var dirs []string
	seen := map[string]bool{}
	addDir := func(p string) {
		if !seen[p] {
			seen[p] = true
			dirs = append(dirs, p)
		}
	}
	// A) the older Chrome-window copy of this app kept its own browser profile
	addDir(filepath.Join(as, "TiriumSheet", "profile", "Default", "Local Storage", "leveldb"))
	// B) the html file opened in an ordinary browser keeps its saves in that browser's profile folders
	for _, ud := range []string{
		filepath.Join(as, "Google", "Chrome"),
		filepath.Join(as, "Microsoft Edge"),
		filepath.Join(as, "BraveSoftware", "Brave-Browser"),
		filepath.Join(as, "Chromium"),
		filepath.Join(as, "Vivaldi"),
		filepath.Join(as, "Arc", "User Data"),
	} {
		ps, err := os.ReadDir(ud)
		if err != nil {
			continue
		}
		for _, p := range ps {
			if p.IsDir() {
				addDir(filepath.Join(ud, p.Name(), "Local Storage", "leveldb"))
			}
		}
	}
	for _, ldbDir := range dirs {
		if st, err := os.Stat(ldbDir); err != nil || !st.IsDir() {
			continue
		}
		ldbErrs = nil
		ls := readLocalStorage(ldbDir)
		got := map[string]string{}
		for k, v := range ls {
			if keep(k) {
				got[k] = v
			}
		}
		lg.WriteString("profile: " + ldbDir + " (" + strconv.Itoa(len(ls)) + " entries")
		if len(ldbErrs) > 0 {
			lg.WriteString(", could not open: " + strings.Join(ldbErrs, "; "))
		}
		lg.WriteString(")\n")
		add(ldbDir, got)
	}
	if len(out) == 0 {
		lg.WriteString("\nno older character data found\n")
	}
	out["_report"] = map[string]string{"text": lg.String()}
	b, err := json.Marshal(out)
	if err != nil {
		return ""
	}
	return string(b)
}
