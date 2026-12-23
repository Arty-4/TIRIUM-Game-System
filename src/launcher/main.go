package main

import (
	"archive/zip"
	"crypto/sha256"
	"embed"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net"
	"net/http"
	"net/url"
	"os"
	"os/exec"
	"path"
	"path/filepath"
	"runtime"
	"strconv"
	"strings"
	"sync"
	"time"
)

//go:embed ui.html
var uiHTML []byte

//go:embed handbook.html
var hbHTML []byte

//go:embed logo.png
var logoPNG []byte

//go:embed bg/*.jpg
var bgFS embed.FS

const launcherVersion = "1.3.8"

// The launcher's own pages (UI, handbook, backgrounds) can be refreshed from the repo without replacing this
// program: a "launcherui" content pack is unpacked into the data folder and served in place of the built-in copy.
// shellAPI is the level of /api this program offers; a content pack that needs a higher level is ignored.
const shellAPI = 2
const embeddedShell = "1.3.0"

// Default GitHub repo ("owner/name"). Can be changed inside the launcher.
var defaultRepo = "Arty-4/TIRIUM-Game-System"

type fileRef struct {
	Path   string   `json:"path"`
	Parts  []string `json:"parts"`
	SHA256 string   `json:"sha256"`
	Size   int64    `json:"size"`
	// optional per-platform release info: lets the Mac and Windows builds update independently
	Version   string    `json:"version"`
	Changelog []clEntry `json:"changelog"`
}
type clEntry struct {
	Version string   `json:"version"`
	Date    string   `json:"date"`
	Items   []string `json:"items"`
}
type appEntry struct {
	Changelog []clEntry `json:"changelog"`
	Name      string    `json:"name"`
	Version   string    `json:"version"`
	Notes     string    `json:"notes"`
	Windows   *fileRef  `json:"windows"`
	Mac       *fileRef  `json:"mac"`
	Linux     *fileRef  `json:"linux"`
}
type manifest struct {
	Updated string               `json:"updated"`
	Apps    map[string]*appEntry `json:"apps"`
}
type installed struct {
	Version string `json:"version"`
	Path    string `json:"path"`
}
type state struct {
	Repo        string               `json:"repo"`
	Branch      string               `json:"branch"`
	AfterLaunch string               `json:"afterLaunch"`
	Installed   map[string]installed `json:"installed"`
}

var (
	mu       sync.Mutex
	st       state
	progs    = map[string]*prog{}
	lastPing = time.Now()
	pinged   bool
)

type prog struct {
	Phase string `json:"phase"`
	Done  int64  `json:"done"`
	Total int64  `json:"total"`
	Err   string `json:"err"`
	Msg   string `json:"msg"`
	Busy  bool   `json:"busy"`
}

func osKey() string {
	if v := os.Getenv("TIRIUM_FAKE_OS"); v != "" {
		return v
	}
	switch runtime.GOOS {
	case "windows":
		return "windows"
	case "darwin":
		return "mac"
	}
	return "linux"
}

func dataDir() string {
	if v := os.Getenv("TIRIUM_HOME"); v != "" {
		return v
	}
	h, _ := os.UserHomeDir()
	switch runtime.GOOS {
	case "windows":
		if l := os.Getenv("LOCALAPPDATA"); l != "" {
			return filepath.Join(l, "TIRIUM")
		}
		return filepath.Join(h, "TIRIUM")
	case "darwin":
		return filepath.Join(h, "Library", "Application Support", "TIRIUM")
	}
	return filepath.Join(h, ".tirium")
}
func appsDir() string {
	if v := os.Getenv("TIRIUM_HOME"); v != "" {
		return filepath.Join(v, "apps")
	}
	h, _ := os.UserHomeDir()
	if runtime.GOOS == "darwin" {
		return filepath.Join(h, "Applications", "TIRIUM")
	}
	return filepath.Join(dataDir(), "apps")
}
func statePath() string { return filepath.Join(dataDir(), "state.json") }

func loadState() {
	st = state{Installed: map[string]installed{}}
	if b, err := os.ReadFile(statePath()); err == nil {
		_ = json.Unmarshal(b, &st)
	}
	if st.Installed == nil {
		st.Installed = map[string]installed{}
	}
	if st.Repo == "" {
		st.Repo = defaultRepo
	}
	if v := os.Getenv("TIRIUM_REPO"); v != "" {
		st.Repo = v
	}
	if st.Branch == "" {
		st.Branch = "main"
	}
	if st.AfterLaunch != "minimize" && st.AfterLaunch != "close" {
		st.AfterLaunch = "stay"
	}
}
func saveState() {
	_ = os.MkdirAll(dataDir(), 0755)
	b, _ := json.MarshalIndent(st, "", "  ")
	_ = os.WriteFile(statePath(), b, 0644)
}

func branchBase() string {
	if v := os.Getenv("TIRIUM_BASE"); v != "" {
		return strings.TrimRight(v, "/") + "/"
	}
	return "https://raw.githubusercontent.com/" + st.Repo + "/" + st.Branch + "/"
}

// raw.githubusercontent.com caches branch URLs for minutes, so the manifest and the files could come from
// different snapshots (stale "latest" version, checksum mismatch). Pin everything to the head commit instead.
var (
	pinMu   sync.Mutex
	pinBase string
	pinSha  string
	pinAt   time.Time
)

func resolveBase(force bool) string {
	if os.Getenv("TIRIUM_BASE") != "" {
		return branchBase()
	}
	pinMu.Lock()
	defer pinMu.Unlock()
	if !force && pinSha != "" && time.Since(pinAt) < 20*time.Second {
		return "https://raw.githubusercontent.com/" + st.Repo + "/" + pinSha + "/"
	}
	c := &http.Client{Timeout: 8 * time.Second}
	req, _ := http.NewRequest("GET", "https://api.github.com/repos/"+st.Repo+"/commits/"+url.PathEscape(st.Branch)+"?t="+strconv.FormatInt(time.Now().UnixNano(), 10), nil)
	req.Header.Set("Accept", "application/vnd.github.sha")
	req.Header.Set("Cache-Control", "no-cache")
	req.Header.Set("User-Agent", "TIRIUM-Launcher")
	if r, err := c.Do(req); err == nil {
		defer r.Body.Close()
		if b, e := io.ReadAll(io.LimitReader(r.Body, 128)); e == nil && r.StatusCode == 200 {
			sha := strings.TrimSpace(string(b))
			if len(sha) == 40 && strings.Trim(sha, "0123456789abcdef") == "" {
				pinSha, pinAt = sha, time.Now()
				return "https://raw.githubusercontent.com/" + st.Repo + "/" + sha + "/"
			}
		}
	}
	return ""
}

func baseURL() string {
	pinMu.Lock()
	b := pinBase
	pinMu.Unlock()
	if b != "" {
		return b
	}
	return branchBase()
}
func fileURL(p string) string {
	parts := strings.Split(p, "/")
	for i, s := range parts {
		parts[i] = strings.ReplaceAll(url.PathEscape(s), "+", "%2B")
	}
	return baseURL() + strings.Join(parts, "/")
}

var httpc = &http.Client{Timeout: 0}

func getManifest() (*manifest, error) { return getManifestF(false) }

func fetchManifestAt(base string) (*manifest, int, error) {
	c := &http.Client{Timeout: 20 * time.Second}
	req, _ := http.NewRequest("GET", base+"manifest.json?t="+strconv.FormatInt(time.Now().UnixNano(), 10), nil)
	req.Header.Set("Cache-Control", "no-cache")
	r, err := c.Do(req)
	if err != nil {
		return nil, 0, err
	}
	defer r.Body.Close()
	if r.StatusCode != 200 {
		return nil, r.StatusCode, nil
	}
	var m manifest
	if err := json.NewDecoder(r.Body).Decode(&m); err != nil {
		return nil, 200, fmt.Errorf("manifest.json is not valid.")
	}
	for _, a := range m.Apps {
		if a == nil {
			continue
		}
		if r := ref(a); r != nil && r.Version != "" {
			a.Version = r.Version
			if len(r.Changelog) > 0 {
				a.Changelog = r.Changelog
			}
		}
	}
	return &m, 200, nil
}

func getManifestF(force bool) (*manifest, error) {
	if st.Repo == "" && os.Getenv("TIRIUM_BASE") == "" {
		return nil, fmt.Errorf("Enter your GitHub repository first (for example yourname/tirium).")
	}
	var bases []string
	if b := resolveBase(force); b != "" {
		bases = append(bases, b)
	}
	bases = append(bases, branchBase())
	status := 0
	for _, b := range bases {
		m, code, err := fetchManifestAt(b)
		if err != nil && code == 0 {
			continue
		}
		if err != nil {
			return nil, err
		}
		if m != nil {
			pinMu.Lock()
			pinBase = b
			pinMu.Unlock()
			return m, nil
		}
		status = code
	}
	if status == 404 {
		return nil, fmt.Errorf("No manifest.json found in %s (branch %s). Check the repository name and that it is public.", st.Repo, st.Branch)
	}
	if status != 0 {
		return nil, fmt.Errorf("GitHub answered %d.", status)
	}
	return nil, fmt.Errorf("Could not reach GitHub. Check your internet connection.")
}

func ref(a *appEntry) *fileRef {
	switch osKey() {
	case "windows":
		return a.Windows
	case "mac":
		return a.Mac
	}
	return a.Linux
}

func verNum(v string) []int {
	var out []int
	for _, p := range strings.Split(strings.TrimPrefix(strings.TrimSpace(v), "v"), ".") {
		n, _ := strconv.Atoi(strings.TrimSpace(p))
		out = append(out, n)
	}
	return out
}
func newer(a, b string) bool { // a > b
	x, y := verNum(a), verNum(b)
	for i := 0; i < len(x) || i < len(y); i++ {
		var p, q int
		if i < len(x) {
			p = x[i]
		}
		if i < len(y) {
			q = y[i]
		}
		if p != q {
			return p > q
		}
	}
	return false
}

func setProg(app string, f func(p *prog)) {
	mu.Lock()
	defer mu.Unlock()
	p := progs[app]
	if p == nil {
		p = &prog{}
		progs[app] = p
	}
	f(p)
}

func download(app string, a *appEntry, fr *fileRef) error {
	var err error
	for i := 0; i < 5; i++ {
		if err = downloadOnce(app, a, fr); err == nil || !strings.Contains(err.Error(), "checksum") {
			return err
		}
		setProg(app, func(p *prog) { p.Phase = "Retrying"; p.Busy = true })
		time.Sleep(time.Duration(2+i*3) * time.Second)
		// the manifest we hold may be stale: re-resolve the newest commit and use its manifest and files
		if m, e := getManifestF(true); e == nil && m.Apps[app] != nil && ref(m.Apps[app]) != nil {
			*a = *m.Apps[app]
			*fr = *ref(m.Apps[app])
		}
	}
	return fmt.Errorf("The download kept failing its checksum. GitHub may still be publishing the update; wait a couple of minutes and try again.")
}

func downloadOnce(app string, a *appEntry, fr *fileRef) error {
	setProg(app, func(p *prog) { *p = prog{Phase: "Downloading", Busy: true, Total: fr.Size} })
	_ = os.MkdirAll(appsDir(), 0755)
	tmp, err := os.CreateTemp(appsDir(), "dl-*.part")
	if err != nil {
		return err
	}
	tp := tmp.Name()
	h := sha256.New()
	buf := make([]byte, 256*1024)
	var done int64
	urls := fr.Parts
	if len(urls) == 0 {
		urls = []string{fr.Path}
	}
	for _, pth := range urls {
		rq, _ := http.NewRequest("GET", fileURL(pth)+"?t="+strconv.FormatInt(time.Now().UnixNano(), 10), nil)
		rq.Header.Set("Cache-Control", "no-cache")
		r, err := httpc.Do(rq)
		if err != nil {
			tmp.Close()
			os.Remove(tp)
			return fmt.Errorf("Download failed. Check your internet connection.")
		}
		if r.StatusCode != 200 {
			r.Body.Close()
			tmp.Close()
			os.Remove(tp)
			return fmt.Errorf("Download failed (%d). The file %s may be missing from the repository.", r.StatusCode, pth)
		}
		for {
			n, e := r.Body.Read(buf)
			if n > 0 {
				tmp.Write(buf[:n])
				h.Write(buf[:n])
				done += int64(n)
				setProg(app, func(p *prog) { p.Done = done })
			}
			if e == io.EOF {
				break
			}
			if e != nil {
				r.Body.Close()
				tmp.Close()
				os.Remove(tp)
				return fmt.Errorf("Download was interrupted. Try again.")
			}
		}
		r.Body.Close()
	}
	tmp.Close()
	if fr.SHA256 != "" && !strings.EqualFold(hex.EncodeToString(h.Sum(nil)), fr.SHA256) {
		os.Remove(tp)
		return fmt.Errorf("The downloaded file did not match its checksum. Try again in a minute.")
	}
	setProg(app, func(p *prog) { p.Phase = "Installing" })
	if app == "launcher" {
		return selfInstall(tp, fr)
	}
	var dest string
	if strings.HasSuffix(strings.ToLower(fr.Path), ".zip") {
		dest, err = unzipApp(tp)
		os.Remove(tp)
		if err != nil {
			return err
		}
	} else {
		dest = filepath.Join(appsDir(), path.Base(fr.Path))
		old := dest + ".old"
		os.Remove(old)
		if _, e := os.Stat(dest); e == nil {
			if e := os.Rename(dest, old); e != nil {
				os.Remove(tp)
				return fmt.Errorf("Close %s first, then try again.", a.Name)
			}
		}
		if e := os.Rename(tp, dest); e != nil {
			os.Remove(tp)
			return e
		}
		_ = os.Chmod(dest, 0755)
		os.Remove(old)
	}
	mu.Lock()
	st.Installed[app] = installed{Version: a.Version, Path: dest}
	saveState()
	mu.Unlock()
	return nil
}

func unzipApp(zp string) (string, error) {
	zr, err := zip.OpenReader(zp)
	if err != nil {
		return "", fmt.Errorf("The download was not a valid zip.")
	}
	defer zr.Close()
	top := ""
	for _, f := range zr.File {
		parts := strings.Split(strings.TrimLeft(f.Name, "/"), "/")
		if len(parts) > 0 && strings.HasSuffix(parts[0], ".app") {
			top = parts[0]
			break
		}
	}
	if top == "" {
		return "", fmt.Errorf("The zip did not contain an app.")
	}
	root := filepath.Join(appsDir(), top)
	if err := os.RemoveAll(root); err != nil {
		return "", fmt.Errorf("Close the app first, then try again.")
	}
	for _, f := range zr.File {
		name := filepath.Clean(strings.TrimLeft(f.Name, "/"))
		if strings.Contains(name, "..") {
			continue
		}
		p := filepath.Join(appsDir(), name)
		if f.FileInfo().IsDir() {
			os.MkdirAll(p, 0755)
			continue
		}
		os.MkdirAll(filepath.Dir(p), 0755)
		rc, err := f.Open()
		if err != nil {
			return "", err
		}
		mode := f.Mode()
		if mode == 0 {
			mode = 0644
		}
		out, err := os.OpenFile(p, os.O_CREATE|os.O_WRONLY|os.O_TRUNC, mode|0200)
		if err != nil {
			rc.Close()
			return "", err
		}
		io.Copy(out, rc)
		out.Close()
		rc.Close()
		os.Chmod(p, mode|0200)
	}
	if runtime.GOOS == "darwin" {
		_ = exec.Command("xattr", "-dr", "com.apple.quarantine", root).Run()
	}
	return root, nil
}

func openInBrowser(url string) error {
	switch runtime.GOOS {
	case "darwin":
		return exec.Command("open", url).Start()
	case "windows":
		return exec.Command("rundll32", "url.dll,FileProtocolHandler", url).Start()
	}
	return exec.Command("xdg-open", url).Start()
}

func launchApp(p string) error {
	if _, err := os.Stat(p); err != nil {
		return fmt.Errorf("That app is no longer installed.")
	}
	switch runtime.GOOS {
	case "darwin":
		return exec.Command("open", p).Start()
	case "windows":
		c := exec.Command(p)
		c.Dir = filepath.Dir(p)
		return c.Start()
	}
	return exec.Command("xdg-open", p).Start()
}

func makeShortcut(name, p string) error {
	if _, err := os.Stat(p); err != nil {
		return fmt.Errorf("Install it first.")
	}
	switch runtime.GOOS {
	case "windows":
		if err := makeLnk(name, p); err != nil {
			return fmt.Errorf("Could not create the shortcut: %v", err)
		}
		return nil
	case "darwin":
		h, _ := os.UserHomeDir()
		desk := filepath.Join(h, "Desktop")
		link := filepath.Join(desk, filepath.Base(p))
		os.Remove(link)
		sc := fmt.Sprintf(`tell application "Finder" to make alias file to POSIX file "%s" at POSIX file "%s"`, p, desk)
		if err := exec.Command("osascript", "-e", sc).Run(); err != nil {
			if e2 := os.Symlink(p, link); e2 != nil {
				return fmt.Errorf("Could not create the shortcut.")
			}
		}
		return nil
	}
	h, _ := os.UserHomeDir()
	return os.Symlink(p, filepath.Join(h, "Desktop", name))
}

func jsonOut(w http.ResponseWriter, v interface{}) {
	w.Header().Set("Content-Type", "application/json")
	json.NewEncoder(w).Encode(v)
}

func main() {
	if len(os.Args) > 2 && os.Args[1] == "--handbook" {
		runHandbookWindow(os.Args[2])
		return
	}
	cleanOldLauncher()
	go stripTranslocation()
	loadState()
	offerMoveToApplications()
	writeMarker()
	ln, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		os.Exit(1)
	}
	port := ln.Addr().(*net.TCPAddr).Port
	done := make(chan struct{})
	mux := http.NewServeMux()
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/" {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		w.Header().Set("Cache-Control", "no-store")
		if b, ok := shellFile("ui.html"); ok {
			w.Write(b)
			return
		}
		w.Write(uiHTML)
	})
	mux.HandleFunc("/handbook.html", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		w.Header().Set("Cache-Control", "no-store")
		if b, ok := shellFile("handbook.html"); ok {
			w.Write(b)
			return
		}
		w.Write(hbHTML)
	})
	mux.HandleFunc("/logo.png", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "image/png")
		if b, ok := shellFile("logo.png"); ok {
			w.Write(b)
			return
		}
		w.Write(logoPNG)
	})
	mux.HandleFunc("/bg/", func(w http.ResponseWriter, r *http.Request) {
		b, ok := shellFile("bg/" + path.Base(r.URL.Path))
		var err error
		if !ok {
			b, err = bgFS.ReadFile("bg/" + path.Base(r.URL.Path))
		}
		if err != nil {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "image/jpeg")
		w.Header().Set("Cache-Control", "max-age=86400")
		w.Write(b)
	})
	mux.HandleFunc("/api/ping", func(w http.ResponseWriter, r *http.Request) {
		mu.Lock()
		lastPing = time.Now()
		pinged = true
		mu.Unlock()
		w.Write([]byte("ok"))
	})
	mux.HandleFunc("/api/state", func(w http.ResponseWriter, r *http.Request) {
		mu.Lock()
		repo := st.Repo
		mu.Unlock()
		out := map[string]interface{}{"os": osKey(), "launcherVersion": launcherVersion, "repo": repo, "shell": shellVersion()}
		mu.Lock()
		out["afterLaunch"] = st.AfterLaunch
		mu.Unlock()
		m, err := getManifest()
		apps := []map[string]interface{}{}
		if err != nil {
			out["error"] = err.Error()
		}
		order := []string{"sheet", "dm"}
		for _, id := range order {
			e := map[string]interface{}{"id": id}
			var a *appEntry
			if m != nil {
				a = m.Apps[id]
			}
			mu.Lock()
			ins, has := st.Installed[id]
			mu.Unlock()
			if has {
				if _, e2 := os.Stat(ins.Path); e2 != nil {
					has = false
				}
			}
			e["installed"] = has
			if has {
				e["installedVersion"] = ins.Version
			}
			if a != nil {
				e["name"] = a.Name
				e["latest"] = a.Version
				e["notes"] = a.Notes
				cl := []clEntry{}
				for _, c := range a.Changelog {
					if !has || newer(c.Version, ins.Version) {
						cl = append(cl, c)
					}
				}
				if len(cl) == 0 && len(a.Changelog) > 0 {
					cl = a.Changelog[:1]
				}
				if len(cl) > 5 {
					cl = cl[:5]
				}
				e["changelog"] = cl
				e["changelogNew"] = !has || newer(a.Version, ins.Version)
				fr := ref(a)
				e["available"] = fr != nil
				if fr != nil {
					e["size"] = fr.Size
				}
				switch {
				case fr == nil:
					e["status"] = "unavailable"
				case !has:
					e["status"] = "install"
				case newer(a.Version, ins.Version):
					e["status"] = "update"
				default:
					e["status"] = "current"
				}
			} else {
				e["status"] = "unknown"
				if id == "sheet" {
					e["name"] = "Tirium Character Sheet"
				} else {
					e["name"] = "Tirium DM Dashboard"
				}
			}
			apps = append(apps, e)
		}
		out["apps"] = apps
		if m != nil {
			out["updated"] = m.Updated
			if l := m.Apps["launcher"]; l != nil && newer(l.Version, launcherVersion) {
				out["launcherUpdate"] = l.Version
			}
			if sp := m.Apps["launcherui"]; sp != nil {
				go refreshShell(sp)
			}
		}
		jsonOut(w, out)
	})
	mux.HandleFunc("/api/repo", func(w http.ResponseWriter, r *http.Request) {
		var b struct{ Repo string }
		json.NewDecoder(r.Body).Decode(&b)
		rp := strings.TrimSpace(b.Repo)
		rp = strings.TrimPrefix(strings.TrimPrefix(rp, "https://github.com/"), "http://github.com/")
		rp = strings.Trim(rp, "/")
		rp = strings.TrimSuffix(rp, ".git")
		mu.Lock()
		st.Repo = rp
		saveState()
		mu.Unlock()
		jsonOut(w, map[string]string{"repo": rp})
	})
	mux.HandleFunc("/api/install", func(w http.ResponseWriter, r *http.Request) {
		app := r.URL.Query().Get("app")
		mu.Lock()
		if p := progs[app]; p != nil && p.Busy {
			mu.Unlock()
			jsonOut(w, map[string]string{"ok": "busy"})
			return
		}
		mu.Unlock()
		m, err := getManifest()
		if err != nil || m.Apps[app] == nil || ref(m.Apps[app]) == nil {
			msg := "Nothing to download for this system."
			if err != nil {
				msg = err.Error()
			}
			jsonOut(w, map[string]string{"error": msg})
			return
		}
		a := m.Apps[app]
		go func() {
			e := download(app, a, ref(a))
			setProg(app, func(p *prog) {
				p.Busy = false
				if e != nil {
					p.Err = e.Error()
					p.Phase = ""
				} else {
					p.Err = ""
					p.Phase = "Done"
					p.Msg = a.Name + " " + a.Version + " is installed."
					if app == "launcher" {
						p.Msg = "Updated. TIRIUM is restarting…"
					}
				}
			})
			if e == nil && (app == "sheet" || app == "dm") {
				go syncAssets(false, app)
			}
		}()
		jsonOut(w, map[string]string{"ok": "started"})
	})
	mux.HandleFunc("/api/assets", func(w http.ResponseWriter, r *http.Request) {
		asMu.Lock()
		out := map[string]interface{}{"busy": asBusy, "phase": asPh, "done": asDone, "total": asTot, "err": asErr, "msg": asMsg}
		asMu.Unlock()
		jsonOut(w, out)
	})
	mux.HandleFunc("/api/syncassets", func(w http.ResponseWriter, r *http.Request) {
		go syncAssets(r.URL.Query().Get("deep") == "1", r.URL.Query().Get("app"))
		jsonOut(w, map[string]string{"ok": "started"})
	})
	mux.HandleFunc("/api/running", func(w http.ResponseWriter, r *http.Request) {
		out := map[string]bool{}
		for _, id := range []string{"sheet", "dm"} {
			mu.Lock()
			ins, has := st.Installed[id]
			mu.Unlock()
			out[id] = has && isRunning(ins.Path)
		}
		jsonOut(w, out)
	})
	mux.HandleFunc("/api/verify", func(w http.ResponseWriter, r *http.Request) {
		id := r.URL.Query().Get("app")
		mu.Lock()
		ins, has := st.Installed[id]
		mu.Unlock()
		if !has {
			jsonOut(w, map[string]interface{}{"ok": false, "issues": []string{"Not installed."}})
			return
		}
		var fr *fileRef
		if m, err := getManifest(); err == nil && m.Apps[id] != nil && ins.Version == m.Apps[id].Version {
			fr = ref(m.Apps[id])
		}
		issues := verifyInstall(ins.Path, fr)
		bad := 0
		if m, e := getAssetsManifest(); e == nil {
			for i := range m.Packs {
				if packWanted(&m.Packs[i], id) {
					bad += len(packProblems(&m.Packs[i], true))
				}
			}
			if bad > 0 {
				go syncAssets(true, id)
			}
		}
		jsonOut(w, map[string]interface{}{"ok": len(issues) == 0 && bad == 0, "issues": issues, "soundBad": bad, "checkedHash": fr != nil && fr.SHA256 != "" && runtime.GOOS == "windows"})
	})
	mux.HandleFunc("/api/progress", func(w http.ResponseWriter, r *http.Request) {
		mu.Lock()
		p := progs[r.URL.Query().Get("app")]
		var cp prog
		if p != nil {
			cp = *p
		}
		mu.Unlock()
		jsonOut(w, cp)
	})
	mux.HandleFunc("/api/launch", func(w http.ResponseWriter, r *http.Request) {
		mu.Lock()
		ins := st.Installed[r.URL.Query().Get("app")]
		mu.Unlock()
		if app := r.URL.Query().Get("app"); app != "" && assetsMissingFor(app) > 0 {
			go syncAssets(false, app)
			jsonOut(w, map[string]string{"error": "Some sound files are missing. They are downloading now; press Launch again when it finishes."})
			return
		}
		if err := launchApp(ins.Path); err != nil {
			jsonOut(w, map[string]string{"error": err.Error()})
			return
		}
		mu.Lock()
		al := st.AfterLaunch
		mu.Unlock()
		if al == "close" {
			go func() { time.Sleep(900 * time.Millisecond); exitClean() }()
		} else if al == "minimize" {
			go func() { time.Sleep(700 * time.Millisecond); minimizeUI() }()
		}
		jsonOut(w, map[string]string{"ok": "1"})
	})
	mux.HandleFunc("/api/openhandbook", func(w http.ResponseWriter, r *http.Request) {
		if err := openHandbookWindow("http://" + r.Host + "/handbook.html"); err != nil {
			jsonOut(w, map[string]string{"error": err.Error()})
			return
		}
		jsonOut(w, map[string]string{"ok": "1"})
	})
	mux.HandleFunc("/api/afterlaunch", func(w http.ResponseWriter, r *http.Request) {
		v := r.URL.Query().Get("v")
		if v != "minimize" && v != "close" {
			v = "stay"
		}
		mu.Lock()
		st.AfterLaunch = v
		saveState()
		mu.Unlock()
		jsonOut(w, map[string]string{"ok": v})
	})
	mux.HandleFunc("/api/shortcut", func(w http.ResponseWriter, r *http.Request) {
		id := r.URL.Query().Get("app")
		mu.Lock()
		ins := st.Installed[id]
		mu.Unlock()
		name := "Tirium Character Sheet"
		if id == "dm" {
			name = "Tirium DM Dashboard"
		}
		if err := makeShortcut(name, ins.Path); err != nil {
			jsonOut(w, map[string]string{"error": err.Error()})
			return
		}
		jsonOut(w, map[string]string{"ok": "Shortcut added to your desktop."})
	})
	mux.HandleFunc("/api/quit", func(w http.ResponseWriter, r *http.Request) {
		w.Write([]byte("bye"))
		go func() { time.Sleep(200 * time.Millisecond); exitClean() }()
	})
	srv := &http.Server{Handler: mux}
	go srv.Serve(ln)
	// exit when the window goes away (no pings for a while)
	go func() {
		start := time.Now()
		for {
			time.Sleep(3 * time.Second)
			mu.Lock()
			idle := time.Since(lastPing)
			pg := pinged
			mu.Unlock()
			if (pg && idle > 25*time.Second) || (!pg && time.Since(start) > 90*time.Second) {
				close(done)
				return
			}
		}
	}()
	runUI(fmt.Sprintf("http://127.0.0.1:%d/", port), done)
	clearMarker()
}

// selfInstall swaps the running launcher for the freshly downloaded one and restarts it.
func selfInstall(tp string, fr *fileRef) error {
	exe, err := os.Executable()
	if err != nil {
		os.Remove(tp)
		return fmt.Errorf("Could not find the running launcher.")
	}
	exe, _ = filepath.EvalSymlinks(exe)
	switch runtime.GOOS {
	case "windows":
		old := exe + ".old"
		os.Remove(old)
		if err := os.Rename(exe, old); err != nil {
			os.Remove(tp)
			return fmt.Errorf("Could not replace the launcher file. Download it again from the README.")
		}
		if err := os.Rename(tp, exe); err != nil {
			// different drive: copy instead
			in, e1 := os.Open(tp)
			out, e2 := os.OpenFile(exe, os.O_CREATE|os.O_WRONLY|os.O_TRUNC, 0755)
			if e1 != nil || e2 != nil {
				_ = os.Rename(old, exe)
				return fmt.Errorf("Could not write the new launcher.")
			}
			io.Copy(out, in)
			in.Close()
			out.Close()
			os.Remove(tp)
		}
		c := exec.Command(exe)
		c.Dir = filepath.Dir(exe)
		_ = c.Start()
	case "darwin":
		bundle := exe
		for bundle != "/" && !strings.HasSuffix(bundle, ".app") {
			bundle = filepath.Dir(bundle)
		}
		if !strings.HasSuffix(bundle, ".app") {
			os.Remove(tp)
			return fmt.Errorf("This copy is not inside TIRIUM.app. Download the new launcher from the README.")
		}
		nb, err := unzipApp(tp)
		os.Remove(tp)
		if err != nil {
			return err
		}
		// macOS runs a freshly downloaded app from a read-only temporary copy ("App Translocation"), and some folders are not
		// writable. In either case the new launcher goes into ~/Applications instead of failing.
		target := bundle
		if strings.Contains(bundle, "/AppTranslocation/") {
			// the translocated copy is read-only, but the real app is not: find it and update it in place
			if o := translocatedOriginal(bundle); o != "" {
				target = o
			} else {
				target = userAppsBundle()
			}
		}
		e := replaceBundle(target, nb)
		if e != nil && target == bundle {
			target = userAppsBundle()
			e = replaceBundle(target, nb)
		}
		if e != nil {
			os.RemoveAll(nb)
			return fmt.Errorf("Could not install the new launcher (%v). Download it again from the README.", e)
		}
		os.RemoveAll(nb)
		_ = exec.Command("open", "-n", target).Start()
	default:
		os.Remove(tp)
		return fmt.Errorf("Self-update is not supported here.")
	}
	go func() { time.Sleep(1500 * time.Millisecond); exitClean() }()
	return nil
}

// offerMoveToApplications (Mac only): when the app is opened from Downloads, the Desktop or a disk image, ask once whether to
// move it into Applications, so later updates can replace it in place like any other app.
func offerMoveToApplications() {
	if runtime.GOOS != "darwin" || os.Getenv("TIRIUM_HOME") != "" {
		return
	}
	exe, err := os.Executable()
	if err != nil {
		return
	}
	b := exe
	for b != "/" && !strings.HasSuffix(b, ".app") {
		b = filepath.Dir(b)
	}
	if !strings.HasSuffix(b, ".app") {
		return
	}
	orig := b
	if strings.Contains(b, "/AppTranslocation/") {
		orig = translocatedOriginal(b)
	}
	h, _ := os.UserHomeDir()
	if orig != "" && (strings.HasPrefix(orig, "/Applications/") || strings.HasPrefix(orig, filepath.Join(h, "Applications")+"/")) {
		return
	}
	no := filepath.Join(dataDir(), "nomove")
	if _, e := os.Stat(no); e == nil {
		return
	}
	script := `button returned of (display dialog "Move TIRIUM to your Applications folder?\n\nThen the launcher can update itself in place, and the copy you opened is put in the Trash." with title "TIRIUM" buttons {"Don't Ask Again", "Not Now", "Move"} default button "Move" with icon note)`
	out, e := exec.Command("osascript", "-e", script).Output()
	if e != nil {
		return
	}
	switch strings.TrimSpace(string(out)) {
	case "Don't Ask Again":
		_ = os.MkdirAll(dataDir(), 0755)
		_ = os.WriteFile(no, []byte("1"), 0644)
		return
	case "Move":
	default:
		return
	}
	target := "/Applications/TIRIUM.app"
	if fi, e := os.Stat("/Applications"); e != nil || fi.Mode().Perm()&0020 == 0 {
		target = userAppsBundle()
	}
	if e := replaceBundle(target, b); e != nil {
		target = userAppsBundle()
		if e := replaceBundle(target, b); e != nil {
			_ = exec.Command("osascript", "-e", `display dialog "Could not move TIRIUM. You can drag it into Applications yourself." with title "TIRIUM" buttons {"OK"}`).Run()
			return
		}
	}
	if orig != "" && orig != target {
		removeOriginal(orig, target, h)
	} else {
		desktopShortcut(target, h)
	}
	_ = exec.Command("open", "-n", target).Start()
	exitClean()
}

func macLog(f string, a ...interface{}) {
	h, _ := os.UserHomeDir()
	d := filepath.Join(h, "Library", "Logs", "Tirium")
	_ = os.MkdirAll(d, 0755)
	if fh, e := os.OpenFile(filepath.Join(d, "TIRIUM.log"), os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0644); e == nil {
		fmt.Fprintf(fh, "%s "+f+"\n", append([]interface{}{time.Now().Format("2006-01-02 15:04:05")}, a...)...)
		fh.Close()
	}
}

// removeOriginal gets rid of the copy that was opened (the new one is already in Applications): Finder's Trash first, then
// a move into the Trash folder, then deleting it. If none is allowed, the user is told and shown where it is.
func removeOriginal(orig, target, h string) {
	gone := func() bool { _, e := os.Stat(orig); return e != nil }
	if e := exec.Command("osascript", "-e", `tell application "Finder" to delete POSIX file "`+orig+`"`).Run(); e != nil {
		macLog("finder trash failed: %v", e)
	}
	if !gone() {
		tr := filepath.Join(h, ".Trash", "TIRIUM "+time.Now().Format("150405")+".app")
		if e := os.Rename(orig, tr); e != nil {
			macLog("move to trash failed: %v", e)
		}
	}
	if !gone() {
		if e := os.RemoveAll(orig); e != nil {
			macLog("delete failed: %v", e)
		}
	}
	if !gone() {
		out, _ := exec.Command("osascript", "-e", `button returned of (display dialog "TIRIUM is now in Applications, but macOS did not allow it to remove the copy you opened. You can drag that copy to the Trash yourself." with title "TIRIUM" buttons {"OK", "Show in Finder"} default button "Show in Finder")`).Output()
		desktopShortcut(target, h)
		if strings.TrimSpace(string(out)) == "Show in Finder" {
			_ = exec.Command("open", "-R", orig).Run()
		}
		return
	}
	macLog("removed the opened copy %s", orig)
	desktopShortcut(target, h)
}

// desktopShortcut leaves an alias named TIRIUM on the Desktop pointing at the installed launcher (if none is there yet).
func desktopShortcut(target, h string) {
	desk := filepath.Join(h, "Desktop")
	if _, e := os.Lstat(filepath.Join(desk, "TIRIUM")); e == nil {
		return
	}
	if e := exec.Command("osascript", "-e", fmt.Sprintf(`tell application "Finder" to make alias file to POSIX file "%s" at POSIX file "%s"`, target, desk)).Run(); e != nil {
		macLog("desktop shortcut via Finder failed: %v", e)
		if e2 := os.Symlink(target, filepath.Join(desk, "TIRIUM")); e2 != nil {
			macLog("desktop shortcut failed: %v", e2)
		}
	}
}

// translocatedOriginal returns where a translocated .app really lives (macOS lists it as the source of a nullfs mount), or "".
func translocatedOriginal(bundle string) string {
	out, err := exec.Command("/sbin/mount").Output()
	if err != nil {
		return ""
	}
	return originalFromMount(string(out), bundle)
}

func originalFromMount(out, bundle string) string {
	cands := []string{bundle}
	if r, e := filepath.EvalSymlinks(bundle); e == nil {
		cands = append(cands, r)
	}
	for _, ln := range strings.Split(out, "\n") {
		i := strings.Index(ln, " on ")
		j := strings.LastIndex(ln, " (")
		if i < 0 || j < i || !strings.Contains(ln, "nullfs") {
			continue
		}
		src, mp := ln[:i], ln[i+4:j]
		for _, c := range cands {
			if strings.HasPrefix(c, mp+"/") || c == mp {
				if strings.HasSuffix(src, ".app") && !strings.Contains(src, "/AppTranslocation/") {
					if _, e := os.Stat(src); e == nil {
						return src
					}
				}
				if strings.HasSuffix(src, "/") || !strings.HasSuffix(src, ".app") {
					continue
				}
			}
		}
	}
	return ""
}

// stripTranslocation clears the download flag on the real app so macOS stops running it from a temporary copy next time.
func stripTranslocation() {
	if runtime.GOOS != "darwin" {
		return
	}
	exe, err := os.Executable()
	if err != nil || !strings.Contains(exe, "/AppTranslocation/") {
		return
	}
	b := exe
	for b != "/" && !strings.HasSuffix(b, ".app") {
		b = filepath.Dir(b)
	}
	if o := translocatedOriginal(b); o != "" {
		_ = exec.Command("xattr", "-dr", "com.apple.quarantine", o).Run()
	}
}

func userAppsBundle() string {
	h, _ := os.UserHomeDir()
	return filepath.Join(h, "Applications", "TIRIUM.app")
}

// replaceBundle puts the new app at target, keeping the old one until the copy has worked.
func replaceBundle(target, nb string) error {
	_ = os.MkdirAll(filepath.Dir(target), 0755)
	old := target + ".old"
	os.RemoveAll(old)
	had := false
	if _, e := os.Stat(target); e == nil {
		if e := os.Rename(target, old); e != nil {
			return e
		}
		had = true
	}
	if e := exec.Command("ditto", nb, target).Run(); e != nil {
		os.RemoveAll(target)
		if had {
			_ = os.Rename(old, target)
		}
		return e
	}
	_ = exec.Command("xattr", "-dr", "com.apple.quarantine", target).Run()
	os.RemoveAll(old)
	return nil
}

func exitClean() {
	clearMarker()
	os.Exit(0)
}

// crash marker: written at start, removed on a normal exit. The Mac wrapper uses a leftover one to fall back to the browser window.
func markerPath() string { return filepath.Join(dataDir(), "running.marker") }
func writeMarker() {
	_ = os.MkdirAll(dataDir(), 0755)
	_ = os.WriteFile(markerPath(), []byte(strconv.Itoa(os.Getpid())), 0644)
}
func clearMarker() { _ = os.Remove(markerPath()) }

func cleanOldLauncher() {
	if exe, err := os.Executable(); err == nil {
		os.Remove(exe + ".old")
	}
}
