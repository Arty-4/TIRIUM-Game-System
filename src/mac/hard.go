package main

import (
	"encoding/json"
	"io"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"runtime"
	"sort"
	"strings"
	"sync"
	"time"
)

// Hard copy of the DM Dashboard's data. The page sends its saved state here (through the same small loopback server
// that hands out sounds) and this keeps it as plain files on the computer: a "latest" copy per part, plus a history
// of older versions, so nothing depends on the web view's own storage surviving an update.
//
//	hardcopy/latest/dm-main.json   NPCs, squads, settings and traders
//	hardcopy/latest/dm-maps.json   GM maps and weather
//	hardcopy/latest/dm-cine.json   cinematic pictures
//	hardcopy/history/<part>_<yyyymmdd-HHMMSS>.json   older versions
func hardRoot() string {
	if v := os.Getenv("TIRIUM_HOME"); v != "" {
		return filepath.Join(v, "dm-hardcopy")
	}
	h, _ := os.UserHomeDir()
	switch runtime.GOOS {
	case "windows":
		if l := os.Getenv("LOCALAPPDATA"); l != "" {
			return filepath.Join(l, "TIRIUM", "DM Hard Copy")
		}
		return filepath.Join(h, "TIRIUM", "DM Hard Copy")
	case "darwin":
		return filepath.Join(h, "Library", "Application Support", "TiriumDM", "hardcopy")
	}
	return filepath.Join(h, ".tirium", "dm-hardcopy")
}

var (
	hardMu    sync.Mutex
	hardPart  = regexp.MustCompile(`^dm-(main|maps|cine)\.json$`)
	hardHist  = regexp.MustCompile(`^dm-(main|maps|cine)_\d{8}-\d{6}[ox]?\.json$`)
	hardLast  = map[string]time.Time{}
	hardLimit = int64(400 << 20)
)

// only the app's own page (or a plain file page) may talk to this; a web site in a browser cannot
func hardOK(w http.ResponseWriter, r *http.Request) bool {
	o := r.Header.Get("Origin")
	if o != "" && o != "null" && !strings.HasPrefix(o, "http://127.0.0.1:") && !strings.HasPrefix(o, "http://localhost:") {
		http.Error(w, "no", http.StatusForbidden)
		return false
	}
	if o != "" {
		w.Header().Set("Access-Control-Allow-Origin", o)
		w.Header().Set("Vary", "Origin")
		w.Header().Set("Access-Control-Allow-Headers", "X-Tirium, Content-Type")
		w.Header().Set("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
	}
	w.Header().Set("Cache-Control", "no-store")
	if r.Method == http.MethodOptions {
		w.WriteHeader(http.StatusNoContent)
		return false
	}
	if r.Header.Get("X-Tirium") != "1" {
		http.Error(w, "no", http.StatusForbidden)
		return false
	}
	return true
}

func hardAtomic(p string, data []byte) error {
	tmp := p + ".tmp"
	if err := os.WriteFile(tmp, data, 0644); err != nil {
		return err
	}
	return os.Rename(tmp, p)
}

// keep the newest 24 versions of a part, plus the newest of each of the last 30 days
func hardPrune(hist, part string) {
	es, _ := os.ReadDir(hist)
	var names []string
	for _, e := range es {
		if strings.HasPrefix(e.Name(), part+"_") && hardHist.MatchString(e.Name()) {
			names = append(names, e.Name())
		}
	}
	sort.Sort(sort.Reverse(sort.StringSlice(names)))
	keep := map[string]bool{}
	days := map[string]bool{}
	cut := time.Now().AddDate(0, 0, -30).Format("20060102")
	for i, n := range names {
		day := n[len(part)+1 : len(part)+9]
		if i < 24 {
			keep[n] = true
		}
		if !days[day] && day >= cut {
			days[day] = true
			keep[n] = true
		}
	}
	for _, n := range names {
		if !keep[n] {
			_ = os.Remove(filepath.Join(hist, n))
		}
	}
}

func registerHard(mux *http.ServeMux, root string) {
	latest, hist := filepath.Join(root, "latest"), filepath.Join(root, "history")
	_ = os.MkdirAll(latest, 0755)
	_ = os.MkdirAll(hist, 0755)
	mux.HandleFunc("/hard/put", func(w http.ResponseWriter, r *http.Request) {
		if !hardOK(w, r) {
			return
		}
		name := r.URL.Query().Get("name")
		if r.Method != http.MethodPost || !hardPart.MatchString(name) {
			http.Error(w, "bad", http.StatusBadRequest)
			return
		}
		body, err := io.ReadAll(io.LimitReader(r.Body, hardLimit))
		if err != nil || len(body) < 2 {
			http.Error(w, "bad", http.StatusBadRequest)
			return
		}
		hardMu.Lock()
		defer hardMu.Unlock()
		_ = os.MkdirAll(latest, 0755)
		_ = os.MkdirAll(hist, 0755)
		part := strings.TrimSuffix(name, ".json")
		p := filepath.Join(latest, name)
		// "history" mode: keep this as an older version only and leave the current copy alone (used before a restore)
		if r.URL.Query().Get("mode") == "history" {
			_ = hardAtomic(filepath.Join(hist, part+"_"+time.Now().Format("20060102-150405")+"x.json"), body)
			hardPrune(hist, part)
			w.Write([]byte(`{"ok":1,"history":1}`))
			return
		}
		old, oe := os.ReadFile(p)
		if oe == nil && string(old) == string(body) {
			w.Write([]byte(`{"ok":1,"same":1}`))
			return
		}
		// a copy that suddenly gets much smaller looks like data went missing: keep the old one as a version first
		if oe == nil && len(old) > 20000 && len(body) < len(old)*6/10 {
			t := time.Now()
			if st, e := os.Stat(p); e == nil {
				t = st.ModTime()
			}
			_ = hardAtomic(filepath.Join(hist, part+"_"+t.Format("20060102-150405")+"o.json"), old)
		}
		if err := hardAtomic(p, body); err != nil {
			http.Error(w, "write failed", http.StatusInternalServerError)
			return
		}
		// a history version at most every 10 minutes
		if time.Since(hardLast[part]) > 10*time.Minute {
			hardLast[part] = time.Now()
			_ = hardAtomic(filepath.Join(hist, part+"_"+time.Now().Format("20060102-150405")+".json"), body)
		}
		hardPrune(hist, part)
		w.Write([]byte(`{"ok":1}`))
	})
	mux.HandleFunc("/hard/list", func(w http.ResponseWriter, r *http.Request) {
		if !hardOK(w, r) {
			return
		}
		type fi struct {
			Name  string `json:"name"`
			Size  int64  `json:"size"`
			Mtime int64  `json:"mtime"`
			Kind  string `json:"kind"`
		}
		out := []fi{}
		for _, d := range [][2]string{{latest, "latest"}, {hist, "history"}} {
			es, _ := os.ReadDir(d[0])
			for _, e := range es {
				if e.IsDir() || !(hardPart.MatchString(e.Name()) || hardHist.MatchString(e.Name())) {
					continue
				}
				if st, err := e.Info(); err == nil {
					out = append(out, fi{e.Name(), st.Size(), st.ModTime().UnixMilli(), d[1]})
				}
			}
		}
		b, _ := json.Marshal(map[string]any{"dir": root, "files": out})
		w.Header().Set("Content-Type", "application/json")
		w.Write(b)
	})
	mux.HandleFunc("/hard/get", func(w http.ResponseWriter, r *http.Request) {
		if !hardOK(w, r) {
			return
		}
		name := r.URL.Query().Get("name")
		dir := latest
		if hardHist.MatchString(name) {
			dir = hist
		} else if !hardPart.MatchString(name) {
			http.Error(w, "bad", http.StatusBadRequest)
			return
		}
		b, err := os.ReadFile(filepath.Join(dir, name))
		if err != nil {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "application/json; charset=utf-8")
		w.Write(b)
	})
	mux.HandleFunc("/hard/open", func(w http.ResponseWriter, r *http.Request) {
		if !hardOK(w, r) {
			return
		}
		var c *exec.Cmd
		switch runtime.GOOS {
		case "windows":
			c = exec.Command("explorer", root)
		case "darwin":
			c = exec.Command("open", root)
		default:
			c = exec.Command("xdg-open", root)
		}
		_ = c.Start()
		w.Write([]byte(`{"ok":1}`))
	})
}
