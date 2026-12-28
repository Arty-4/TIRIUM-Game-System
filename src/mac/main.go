//go:build darwin

// Native Mac window for the Tirium sheet and the DM Dashboard. It shows the page in the system's WebKit
// (no Chrome needed), keeps everything the page saves in real files, finds characters saved by the older
// Chrome-window version of the app, and (DM only) runs the messaging hub.
package main

import (
	"encoding/base64"
	"encoding/json"
	"fmt"
	"net"
	"net/http"
	"net/url"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strconv"
	"strings"
	"sync"
	"syscall"
	"time"
	"unicode/utf8"

	"github.com/abemedia/go-webview"
)

type appCfg struct {
	id, title, htmlName, dataName, keyPrefix string
	port                                     int
	hub                                      bool
}

func config() appCfg {
	exe, _ := os.Executable()
	if os.Getenv("TIRIUM_APP") == "dm" || strings.Contains(exe, "DM Dashboard.app") {
		return appCfg{id: "dm", title: "Tirium DM Dashboard", htmlName: "dm.html", dataName: "TiriumDM", keyPrefix: "", port: 47312, hub: true}
	}
	return appCfg{id: "sheet", title: "Tirium Character Sheet", htmlName: "sheet.html", dataName: "TiriumSheet", keyPrefix: "tir", port: 47311}
}

func supportDir(name string) string {
	h, _ := os.UserHomeDir()
	return filepath.Join(h, "Library", "Application Support", name)
}

func saveDir(c appCfg) string {
	if b := os.Getenv("TIRIUM_SAVES"); b != "" {
		return b
	}
	return filepath.Join(supportDir(c.dataName), "saves")
}

// the page lives in Contents/Resources, next to the Contents/MacOS folder this program sits in
func htmlPath(c appCfg) string {
	if p := os.Getenv("TIRIUM_HTML"); p != "" {
		return p
	}
	exe, _ := os.Executable()
	d := filepath.Dir(exe)
	for i := 0; i < 5; i++ {
		if filepath.Base(d) == "Contents" {
			return filepath.Join(d, "Resources", c.htmlName)
		}
		d = filepath.Dir(d)
	}
	return filepath.Join(filepath.Dir(exe), c.htmlName)
}

var mu sync.Mutex

func fname(key string) string { return url.PathEscape(key) + ".json" }

func readAll(dir string) map[string]string {
	out := map[string]string{}
	es, _ := os.ReadDir(dir)
	for _, e := range es {
		if e.IsDir() || !strings.HasSuffix(e.Name(), ".json") {
			continue
		}
		k, err := url.PathUnescape(strings.TrimSuffix(e.Name(), ".json"))
		if err != nil {
			continue
		}
		if b, err := os.ReadFile(filepath.Join(dir, e.Name())); err == nil {
			out[k] = string(b)
		}
	}
	return out
}

// before a file is changed or removed for the first time today, keep the old copy in backups/<date>/
func snapshot(dir, name, suffix string) {
	b, err := os.ReadFile(filepath.Join(dir, name))
	if err != nil {
		return
	}
	day := filepath.Join(filepath.Dir(dir), "backups", time.Now().Format("2006-01-02"))
	_ = os.MkdirAll(day, 0755)
	dst := filepath.Join(day, name+suffix)
	if _, e := os.Stat(dst); e != nil {
		_ = os.WriteFile(dst, b, 0644)
	}
}

func pruneBackups(dir string) {
	root := filepath.Join(filepath.Dir(dir), "backups")
	es, _ := os.ReadDir(root)
	cut := time.Now().AddDate(0, 0, -30).Format("2006-01-02")
	for _, e := range es {
		if e.IsDir() && e.Name() < cut {
			_ = os.RemoveAll(filepath.Join(root, e.Name()))
		}
	}
}

func atomicWrite(p string, data []byte) error {
	tmp := p + ".tmp"
	if err := os.WriteFile(tmp, data, 0644); err != nil {
		return err
	}
	return os.Rename(tmp, p)
}

func splitUTF8(s string, n int) []string {
	var out []string
	for len(s) > 0 {
		e := n
		if e >= len(s) {
			e = len(s)
		} else {
			for e > 0 && !utf8.RuneStart(s[e]) {
				e--
			}
		}
		out = append(out, s[:e])
		s = s[e:]
	}
	return out
}

// Save As: the system's own save dialog, asked for through osascript. Returns "ok", "cancel" or an error text.
func saveAsDialog(name, b64 string) string {
	data, err := base64.StdEncoding.DecodeString(b64)
	if err != nil {
		return "error: bad data"
	}
	name = strings.NewReplacer(`"`, "'", `\`, "_", "/", "_", ":", "_").Replace(name)
	h, _ := os.UserHomeDir()
	script := `set f to choose file name with prompt "Save" default name "` + name + `" default location (POSIX file "` + filepath.Join(h, "Downloads") + `")` + "\n" + `return POSIX path of f`
	out, err := exec.Command("osascript", "-e", script).CombinedOutput()
	if err != nil {
		if strings.Contains(string(out), "-128") || strings.Contains(strings.ToLower(string(out)), "cancel") {
			return "cancel"
		}
		return "error: " + strings.TrimSpace(string(out))
	}
	p := strings.TrimSpace(string(out))
	if p == "" {
		return "cancel"
	}
	if werr := os.WriteFile(p, data, 0644); werr != nil {
		return "error: " + werr.Error()
	}
	return "ok"
}

func openURL(u string) bool {
	l := strings.ToLower(u)
	if !(strings.HasPrefix(l, "http://") || strings.HasPrefix(l, "https://") || strings.HasPrefix(l, "mailto:")) {
		return false
	}
	return exec.Command("open", u).Start() == nil
}

// A second copy would fight the first over the saves, so a second launch just brings the first one forward.
func singleInstance(c appCfg) bool {
	_ = os.MkdirAll(supportDir(c.dataName), 0755)
	f, err := os.OpenFile(filepath.Join(supportDir(c.dataName), ".lock"), os.O_CREATE|os.O_RDWR, 0644)
	if err != nil {
		return true
	}
	if syscall.Flock(int(f.Fd()), syscall.LOCK_EX|syscall.LOCK_NB) != nil {
		_ = exec.Command("osascript", "-e", `tell application "`+c.title+`" to activate`).Run()
		return false
	}
	lockFile = f // keep it open for the life of the program
	return true
}

var lockFile *os.File

func serve(c appCfg, page string) (string, error) {
	var ln net.Listener
	var err error
	for _, p := range []int{c.port, 0} {
		ln, err = net.Listen("tcp", "127.0.0.1:"+strconv.Itoa(p))
		if err == nil {
			break
		}
	}
	if err != nil {
		return "", err
	}
	mux := http.NewServeMux()
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/" && r.URL.Path != "/index.html" {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		w.Header().Set("Cache-Control", "no-store")
		http.ServeFile(w, r, page)
	})
	// sounds and big pictures live in the TIRIUM assets folder (put there by the launcher); hand them out on request
	mux.HandleFunc("/a/", func(w http.ResponseWriter, r *http.Request) {
		name := filepath.Base(r.URL.Path)
		if name == "" || name == "." || strings.ContainsAny(name, `/\`) {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Cache-Control", "no-store")
		http.ServeFile(w, r, filepath.Join(supportDir("TIRIUM"), "assets", "a", name))
	})
	if c.hub {
		registerHard(mux, hardRoot()) // hard copy of the DM data as plain files
	}
	go http.Serve(ln, mux)
	return "http://" + ln.Addr().String() + "/", nil
}

const titleJS = `(function(){function s(){try{window.__setTitle(document.title||'')}catch(e){}}
document.addEventListener('DOMContentLoaded',function(){s();var t=document.querySelector('title');
if(t)new MutationObserver(s).observe(t,{childList:true,characterData:true,subtree:true});});
document.addEventListener('click',function(e){try{var a=e.target&&e.target.closest&&e.target.closest('a[href]');if(!a||a.hasAttribute('download'))return;var h=a.href||'';
if(/^(https?:|mailto:)/i.test(h)&&h.indexOf(location.origin)!==0){e.preventDefault();window.__openURL(h);}}catch(x){}},true);
var wo=window.open;window.open=function(u){try{if(u){window.__openURL(String(u));}}catch(x){}return null;};})();`

// A small step-by-step log (~/Library/Logs/Tirium/<app>.log) so a crash can be traced to the step it happened in.
func trace(msg string) {
	home, _ := os.UserHomeDir()
	d := filepath.Join(home, "Library", "Logs", "Tirium")
	_ = os.MkdirAll(d, 0755)
	exe, _ := os.Executable()
	n := "Tirium"
	if x := filepath.Base(filepath.Dir(filepath.Dir(filepath.Dir(exe)))); strings.HasSuffix(x, ".app") {
		n = strings.TrimSuffix(x, ".app")
	}
	f, err := os.OpenFile(filepath.Join(d, n+".log"), os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0644)
	if err != nil {
		return
	}
	defer f.Close()
	fmt.Fprintf(f, "%s %s\n", time.Now().Format("15:04:05.000"), msg)
	_ = f.Sync()
}

func main() {
	trace("start " + runtime.GOARCH)
	c := config()
	if !singleInstance(c) {
		trace("another copy is running, exiting")
		return
	}
	trace("single instance ok")
	started := false
	if err := run(c, &started); err != nil && !started {
		fallback(c, err)
	}
}

// If the native window cannot start (a missing system part, a refused library), fall back to the older way of
// opening the page in a Chrome-style app window so the app still opens.
func fallback(c appCfg, err error) {
	fmt.Fprintln(os.Stderr, "native window failed:", err)
	trace("native window failed: " + err.Error())
	script := filepath.Join(filepath.Dir(htmlPath(c)), "fallback.sh")
	if _, e := os.Stat(script); e == nil {
		_ = syscall.Exec("/bin/bash", []string{"bash", script}, os.Environ())
	}
	_ = exec.Command("open", htmlPath(c)).Start()
}

func run(c appCfg, started *bool) (err error) {
	defer func() {
		if r := recover(); r != nil && !*started {
			err = fmt.Errorf("%v", r)
		}
	}()
	page := htmlPath(c)
	if _, e := os.Stat(page); e != nil {
		return fmt.Errorf("page not found: %s", page)
	}
	dir := saveDir(c)
	_ = os.MkdirAll(dir, 0755)
	pruneBackups(dir)
	base, e := serve(c, page)
	if e != nil {
		return e
	}
	trace("server up, creating window")
	w := webview.New(false)
	trace("window created")
	defer w.Destroy()
	w.SetTitle(c.title)
	ww, wh := 1500, 950
	if bs, e := os.ReadFile(filepath.Join(supportDir(c.dataName), "window.json")); e == nil {
		var sz struct{ W, H float64 }
		if json.Unmarshal(bs, &sz) == nil && sz.W >= 600 && sz.H >= 400 && sz.W < 8000 && sz.H < 6000 {
			ww, wh = int(sz.W), int(sz.H)
		}
	}
	w.SetSize(ww, wh, webview.HintNone)
	w.Bind("__saveSize", func(sw, sh float64) {
		if sw < 600 || sh < 400 {
			return
		}
		bs, _ := json.Marshal(map[string]float64{"W": sw, "H": sh})
		_ = os.MkdirAll(supportDir(c.dataName), 0755)
		_ = os.WriteFile(filepath.Join(supportDir(c.dataName), "window.json"), bs, 0644)
	})
	w.Bind("__fitSize", func(sw, sh float64) {
		w.Dispatch(func() {
			if winFullScreen() { // resizing a full-screen window makes macOS abort the app
				return
			}
			w.SetSize(int(sw), int(sh), webview.HintNone)
		})
	})
	w.Bind("__setTitle", func(t string) {
		if strings.TrimSpace(t) != "" {
			w.Dispatch(func() { w.SetTitle(t) }) // window changes must happen on the main thread
		}
	})
	w.Bind("__openURL", func(u string) bool { return openURL(u) })
	w.Bind("__saveAs", func(name, b64 string) string { return saveAsDialog(name, b64) })

	// Bound calls run on the window's own thread, so anything slow would freeze the page.
	// Saves are only queued; one background worker does the file work.
	var dpMu sync.Mutex
	dpPend := map[string]string{}
	dpPrevAt := map[string]time.Time{}
	dpKick := make(chan struct{}, 1)
	var dpWG sync.WaitGroup
	dpFlush := func() {
		dpMu.Lock()
		batch := dpPend
		dpPend = map[string]string{}
		dpMu.Unlock()
		for key, val := range batch {
			mu.Lock()
			name := fname(key)
			if old, err := os.ReadFile(filepath.Join(dir, name)); err == nil && string(old) != val {
				snapshot(dir, name, "")
				if time.Since(dpPrevAt[key]) > 5*time.Minute {
					_ = atomicWrite(filepath.Join(dir, name+".prev"), old)
					dpPrevAt[key] = time.Now()
				}
			}
			_ = atomicWrite(filepath.Join(dir, name), []byte(val))
			mu.Unlock()
		}
	}
	dpWG.Add(1)
	go func() {
		defer dpWG.Done()
		for range dpKick {
			dpFlush()
		}
	}()
	defer func() { close(dpKick); dpWG.Wait(); dpFlush() }()
	okKey := func(k string) bool { return k != "" && !strings.ContainsAny(k, `/\`) }
	w.Bind("__diskPut", func(key, val string) bool {
		if !okKey(key) {
			return false
		}
		dpMu.Lock()
		dpPend[key] = val
		dpMu.Unlock()
		select {
		case dpKick <- struct{}{}:
		default:
		}
		return true
	})
	w.Bind("__diskDel", func(key string) bool {
		if !okKey(key) {
			return false
		}
		dpMu.Lock()
		delete(dpPend, key)
		dpMu.Unlock()
		mu.Lock()
		defer mu.Unlock()
		name := fname(key)
		snapshot(dir, name, ".deleted")
		return os.Remove(filepath.Join(dir, name)) == nil
	})
	w.Bind("__diskOpen", func() { _ = exec.Command("open", dir).Start() })
	w.Bind("__diskDir", func() string { return dir })

	if c.id == "sheet" {
		startDMListener()
		w.Bind("__findDM", func() string { return findDM() })
		var recMu sync.Mutex
		var recChunks []string
		recDone, recRunning := false, false
		// the search only runs when the page asks for it (once automatically, and from the Library's button)
		w.Bind("__recStart", func() bool {
			recMu.Lock()
			if recRunning {
				recMu.Unlock()
				return false
			}
			recRunning, recDone, recChunks = true, false, nil
			recMu.Unlock()
			go func() {
				chunks := splitUTF8(findOldCharacters(filepath.Join(filepath.Dir(dir), "recovery-log.txt")), 400000)
				recMu.Lock()
				recChunks, recDone, recRunning = chunks, true, false
				recMu.Unlock()
			}()
			return true
		})
		w.Bind("__recStatus", func() int {
			recMu.Lock()
			defer recMu.Unlock()
			if recDone {
				return 1
			}
			return 0
		})
		w.Bind("__recCount", func() int {
			recMu.Lock()
			defer recMu.Unlock()
			return len(recChunks)
		})
		w.Bind("__recChunk", func(i int) string {
			recMu.Lock()
			defer recMu.Unlock()
			if i < 0 || i >= len(recChunks) {
				return ""
			}
			return recChunks[i]
		})
	}
	if c.hub {
		go func() { _ = startHub(dmHostName()) }()
	}

	disk, _ := json.Marshal(readAll(dir))
	dj, _ := json.Marshal(dir)
	mine := `function(k){return typeof k==='string'&&k.toLowerCase().indexOf(` + strconv.Quote(c.keyPrefix) + `)===0;}`
	w.Init("window.__ASSET_BASE=" + strconv.Quote(base) + ";")
	w.Init(titleJS)
	w.Init(`(function(){try{
var t=null;
var fit=function(){try{var sw=screen.availWidth,sh=screen.availHeight;if(sw>0&&sh>0&&(window.innerWidth>sw||window.innerHeight>sh)){window.__fitSize(Math.min(window.innerWidth,Math.floor(sw*0.96)),Math.min(window.innerHeight,Math.floor(sh*0.9)));return true;}}catch(e){}return false;};
window.addEventListener('load',function(){setTimeout(fit,300);});
window.addEventListener('resize',function(){clearTimeout(t);t=setTimeout(function(){if(fit())return;try{window.__saveSize(window.innerWidth,window.innerHeight);}catch(e){}},700);});
}catch(e){}})();`)
	w.Init(`(function(){try{
var D=` + string(disk) + `, ls=window.localStorage;
var mine=` + mine + `;
Object.keys(D).forEach(function(k){try{if(ls.getItem(k)!==D[k])ls.setItem(k,D[k]);}catch(e){}});
var pend={},tm=null;
var flush=function(){tm=null;var P=pend;pend={};Object.keys(P).forEach(function(k){try{if(P[k]===null)window.__diskDel(k);else window.__diskPut(k,P[k]);}catch(e){}});};
var queue=function(k,v){pend[k]=v;if(!tm)tm=setTimeout(flush,1000);};
var S=Storage.prototype,si=S.setItem,ri=S.removeItem,ci=S.clear;
S.setItem=function(k,v){si.apply(this,arguments);if(this===ls&&mine(k))queue(k,String(v));};
S.removeItem=function(k){ri.apply(this,arguments);if(this===ls&&mine(k))queue(k,null);};
S.clear=function(){var ks=[];for(var i=0;i<ls.length;i++)ks.push(ls.key(i));ci.apply(this,arguments);if(this===ls)ks.forEach(function(k){if(mine(k))queue(k,null);});};
for(var i=0;i<ls.length;i++){var k=ls.key(i);if(mine(k)&&D[k]!==ls.getItem(k))queue(k,ls.getItem(k));}
document.addEventListener('visibilitychange',function(){if(document.hidden&&tm){clearTimeout(tm);flush();}});
window.addEventListener('pagehide',function(){if(tm){clearTimeout(tm);flush();}});
window.__diskSave={dir:` + string(dj) + `,open:function(){try{window.__diskOpen()}catch(e){}}};
}catch(e){}})();`)
	trace("binds done")
	w.Dispatch(func() { trace("menu"); installMenu(c.title); trace("menu done") })
	w.Navigate(base)
	trace("navigated, running")
	*started = true
	w.Run()
	return nil
}
