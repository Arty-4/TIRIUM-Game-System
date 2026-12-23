package main

import (
	"archive/zip"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"path"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
	"time"
)

// Sounds (and later big pictures) are not baked into the apps. They are listed in assets.json in the repo, packed into
// a few zips, and unpacked here into the assets folder, which the apps read from. Every file carries its own checksum,
// so "Verify local files" can tell exactly what is missing or damaged and fetch only that.

type assetFile struct {
	P string `json:"p"`
	H string `json:"h"`
	S int64  `json:"s"`
}
type assetPack struct {
	ID     string            `json:"id"`
	For    []string          `json:"for"` // apps that need this pack
	Min    map[string]string `json:"min"` // app version from which the app reads these files
	Path   string            `json:"path"`
	Parts  []string          `json:"parts"`
	SHA256 string            `json:"sha256"`
	Size   int64             `json:"size"`
	Files  []assetFile       `json:"files"`
}
type assetsManifest struct {
	Version string      `json:"version"`
	Packs   []assetPack `json:"packs"`
}

func assetsRoot() string { return filepath.Join(dataDir(), "assets") }

var (
	asMu   sync.Mutex
	asBusy bool
	asPh   string
	asDone int64
	asTot  int64
	asErr  string
	asMsg  string
)

func getAssetsManifest() (*assetsManifest, error) {
	rq, _ := http.NewRequest("GET", fileURL("assets.json")+"?t="+strconv.FormatInt(time.Now().UnixNano(), 10), nil)
	rq.Header.Set("Cache-Control", "no-cache")
	r, err := httpc.Do(rq)
	if err != nil {
		return nil, err
	}
	defer r.Body.Close()
	if r.StatusCode != 200 {
		return nil, fmt.Errorf("no assets list (%d)", r.StatusCode)
	}
	var m assetsManifest
	if json.NewDecoder(r.Body).Decode(&m) != nil {
		return nil, fmt.Errorf("assets list unreadable")
	}
	return &m, nil
}

// packWanted: some installed app needs this pack (and is new enough to read it).
func packWanted(pk *assetPack, only string) bool {
	mu.Lock()
	defer mu.Unlock()
	for _, id := range pk.For {
		if only != "" && id != only {
			continue
		}
		ins, has := st.Installed[id]
		if !has {
			continue
		}
		if mn := pk.Min[id]; mn == "" || !newer(mn, ins.Version) {
			return true
		}
	}
	return false
}

func fileSHA(p string) string {
	f, err := os.Open(p)
	if err != nil {
		return ""
	}
	defer f.Close()
	h := sha256.New()
	io.Copy(h, f)
	return hex.EncodeToString(h.Sum(nil))
}

// packProblems lists the files of a pack that are missing or wrong (deep = also compare checksums).
func packProblems(pk *assetPack, deep bool) []assetFile {
	var bad []assetFile
	for _, f := range pk.Files {
		p := filepath.Join(assetsRoot(), filepath.FromSlash(f.P))
		fi, err := os.Stat(p)
		if err != nil || fi.Size() != f.S {
			bad = append(bad, f)
			continue
		}
		if deep && !strings.EqualFold(fileSHA(p), f.H) {
			bad = append(bad, f)
		}
	}
	return bad
}

// assetsMissingFor counts missing files for one app (quick check, no checksums).
func assetsMissingFor(app string) int {
	m, err := getAssetsManifest()
	if err != nil {
		return 0
	}
	n := 0
	for i := range m.Packs {
		pk := &m.Packs[i]
		if packWanted(pk, app) {
			n += len(packProblems(pk, false))
		}
	}
	return n
}

func asSet(f func()) { asMu.Lock(); f(); asMu.Unlock() }

// syncAssets downloads and unpacks every wanted pack that has problems. Safe to call from anywhere; one run at a time.
func syncAssets(deep bool, only string) (fixed int, remaining int) {
	asMu.Lock()
	if asBusy {
		asMu.Unlock()
		return 0, -1
	}
	asBusy, asErr, asMsg, asPh, asDone, asTot = true, "", "", "Checking sound files", 0, 0
	asMu.Unlock()
	defer asSet(func() { asBusy = false })
	m, err := getAssetsManifest()
	if err != nil {
		asSet(func() { asErr = "Could not check the sound files. Check your internet connection." })
		return 0, -1
	}
	for i := range m.Packs {
		pk := &m.Packs[i]
		if !packWanted(pk, only) {
			continue
		}
		bad := packProblems(pk, deep)
		if len(bad) == 0 {
			continue
		}
		asSet(func() { asPh, asDone, asTot = "Downloading sound files", 0, pk.Size })
		tp, e := downloadPack(pk)
		if e != nil {
			asSet(func() { asErr = e.Error() })
			remaining += len(bad)
			continue
		}
		asSet(func() { asPh = "Installing sound files" })
		n, e := unpackPack(tp, pk, bad)
		os.Remove(tp)
		fixed += n
		if e != nil {
			asSet(func() { asErr = e.Error() })
		}
		remaining += len(packProblems(pk, deep))
	}
	asSet(func() {
		asPh = ""
		if asErr == "" {
			asMsg = "Sound files are up to date."
		}
	})
	return fixed, remaining
}

func downloadPack(pk *assetPack) (string, error) {
	_ = os.MkdirAll(assetsRoot(), 0755)
	tmp, err := os.CreateTemp(assetsRoot(), "pack-*.part")
	if err != nil {
		return "", err
	}
	tp := tmp.Name()
	h := sha256.New()
	buf := make([]byte, 256*1024)
	urls := pk.Parts
	if len(urls) == 0 {
		urls = []string{pk.Path}
	}
	for _, p := range urls {
		rq, _ := http.NewRequest("GET", fileURL(p)+"?t="+strconv.FormatInt(time.Now().UnixNano(), 10), nil)
		rq.Header.Set("Cache-Control", "no-cache")
		r, err := httpc.Do(rq)
		if err != nil || r.StatusCode != 200 {
			if r != nil {
				r.Body.Close()
			}
			tmp.Close()
			os.Remove(tp)
			return "", fmt.Errorf("The sound download failed. Check your internet connection and try again.")
		}
		for {
			n, e := r.Body.Read(buf)
			if n > 0 {
				tmp.Write(buf[:n])
				h.Write(buf[:n])
				asSet(func() { asDone += int64(n) })
			}
			if e == io.EOF {
				break
			}
			if e != nil {
				r.Body.Close()
				tmp.Close()
				os.Remove(tp)
				return "", fmt.Errorf("The sound download was interrupted. Try again.")
			}
		}
		r.Body.Close()
	}
	tmp.Close()
	if pk.SHA256 != "" && !strings.EqualFold(hex.EncodeToString(h.Sum(nil)), pk.SHA256) {
		os.Remove(tp)
		return "", fmt.Errorf("A sound download did not match its checksum. Try again in a minute.")
	}
	return tp, nil
}

// unpackPack writes the wanted files out of the zip, checking each one's checksum.
func unpackPack(zp string, pk *assetPack, want []assetFile) (int, error) {
	zr, err := zip.OpenReader(zp)
	if err != nil {
		return 0, fmt.Errorf("A sound pack could not be opened.")
	}
	defer zr.Close()
	need := map[string]assetFile{}
	for _, f := range want {
		need[f.P] = f
	}
	n := 0
	for _, zf := range zr.File {
		clean := path.Clean("/" + zf.Name)[1:]
		f, ok := need[clean]
		if !ok || strings.Contains(clean, "..") {
			continue
		}
		dst := filepath.Join(assetsRoot(), filepath.FromSlash(clean))
		_ = os.MkdirAll(filepath.Dir(dst), 0755)
		rc, e := zf.Open()
		if e != nil {
			continue
		}
		tmp := dst + ".tmp"
		out, e := os.Create(tmp)
		if e != nil {
			rc.Close()
			return n, fmt.Errorf("Could not write to the sound folder.")
		}
		h := sha256.New()
		_, e = io.Copy(io.MultiWriter(out, h), rc)
		out.Close()
		rc.Close()
		if e != nil || !strings.EqualFold(hex.EncodeToString(h.Sum(nil)), f.H) {
			os.Remove(tmp)
			continue
		}
		os.Remove(dst)
		if os.Rename(tmp, dst) == nil {
			n++
		}
	}
	return n, nil
}
