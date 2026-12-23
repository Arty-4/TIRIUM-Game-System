package main

import (
	"archive/zip"
	"bytes"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"io"
	"net/http"
	"os"
	"path"
	"path/filepath"
	"strconv"
	"strings"
	"sync/atomic"
	"time"
)

func shellDir() string { return filepath.Join(dataDir(), "shell") }

type shellInfo struct {
	Version string `json:"version"`
	API     int    `json:"api"`
}

// activeShell returns the unpacked content pack's version when it is newer than the built-in pages and usable by this program.
func activeShell() (string, bool) {
	b, err := os.ReadFile(filepath.Join(shellDir(), "shell.json"))
	if err != nil {
		return "", false
	}
	var si shellInfo
	if json.Unmarshal(b, &si) != nil || si.API > shellAPI || !newer(si.Version, embeddedShell) {
		return "", false
	}
	return si.Version, true
}

func shellVersion() string {
	if v, ok := activeShell(); ok {
		return v
	}
	return embeddedShell
}

// shellFile returns a page or image from the unpacked content pack, when there is one.
func shellFile(name string) ([]byte, bool) {
	if _, ok := activeShell(); !ok {
		return nil, false
	}
	b, err := os.ReadFile(filepath.Join(shellDir(), filepath.FromSlash(path.Clean("/" + name)[1:])))
	return b, err == nil
}

var shellBusy int32

// refreshShell downloads a newer content pack (small zip) and unpacks it. Failures are silent: the built-in pages keep working.
func refreshShell(a *appEntry) {
	if !atomic.CompareAndSwapInt32(&shellBusy, 0, 1) {
		return
	}
	defer atomic.StoreInt32(&shellBusy, 0)
	fr := ref(a)
	if fr == nil || !newer(a.Version, shellVersion()) {
		return
	}
	var buf bytes.Buffer
	h := sha256.New()
	urls := fr.Parts
	if len(urls) == 0 {
		urls = []string{fr.Path}
	}
	for _, p := range urls {
		rq, _ := http.NewRequest("GET", fileURL(p)+"?t="+strconv.FormatInt(time.Now().UnixNano(), 10), nil)
		rq.Header.Set("Cache-Control", "no-cache")
		r, err := httpc.Do(rq)
		if err != nil || r.StatusCode != 200 {
			if r != nil {
				r.Body.Close()
			}
			return
		}
		_, e := io.Copy(io.MultiWriter(&buf, h), r.Body)
		r.Body.Close()
		if e != nil {
			return
		}
	}
	if fr.SHA256 != "" && !strings.EqualFold(hex.EncodeToString(h.Sum(nil)), fr.SHA256) {
		return
	}
	zr, err := zip.NewReader(bytes.NewReader(buf.Bytes()), int64(buf.Len()))
	if err != nil {
		return
	}
	tmp := shellDir() + ".new"
	os.RemoveAll(tmp)
	if os.MkdirAll(tmp, 0755) != nil {
		return
	}
	for _, f := range zr.File {
		if f.FileInfo().IsDir() {
			continue
		}
		clean := path.Clean("/" + f.Name)[1:]
		if clean == "" || strings.Contains(clean, "..") {
			continue
		}
		dst := filepath.Join(tmp, filepath.FromSlash(clean))
		_ = os.MkdirAll(filepath.Dir(dst), 0755)
		rc, e := f.Open()
		if e != nil {
			os.RemoveAll(tmp)
			return
		}
		out, e := os.Create(dst)
		if e != nil {
			rc.Close()
			os.RemoveAll(tmp)
			return
		}
		_, e = io.Copy(out, rc)
		out.Close()
		rc.Close()
		if e != nil {
			os.RemoveAll(tmp)
			return
		}
	}
	// the pack must describe itself and need a level this program has
	b, err := os.ReadFile(filepath.Join(tmp, "shell.json"))
	var si shellInfo
	if err != nil || json.Unmarshal(b, &si) != nil || si.API > shellAPI || !newer(si.Version, shellVersion()) {
		os.RemoveAll(tmp)
		return
	}
	old := shellDir() + ".old"
	os.RemoveAll(old)
	_ = os.Rename(shellDir(), old)
	if os.Rename(tmp, shellDir()) != nil {
		_ = os.Rename(old, shellDir())
		os.RemoveAll(tmp)
		return
	}
	os.RemoveAll(old)
}
