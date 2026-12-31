package main

import (
	_ "embed"
	"encoding/json"
	"fmt"
	"net/url"
	"os"
	"os/exec"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
	"time"
	"unicode/utf8"

	"github.com/jchv/go-webview2"
)

//go:embed sheet.html
var page []byte

const titleJS = `(function(){if(window.top!==window)return;function s(){try{window.__setTitle(document.title||'Tirium Character Sheet')}catch(e){}}
document.addEventListener('DOMContentLoaded',function(){s();var t=document.querySelector('title');
if(t)new MutationObserver(s).observe(t,{childList:true,characterData:true,subtree:true});});})();`

// Everything the sheet keeps in the browser (characters, library, settings) is mirrored to real files here,
// so saves survive a cleared browser cache, a rebuilt app or a moved exe.
func saveDir() string {
	base := os.Getenv("TIRIUM_SAVES")
	if base != "" {
		return base
	}
	if l := os.Getenv("LOCALAPPDATA"); l != "" {
		return filepath.Join(l, "TIRIUM", "Character Sheet", "saves")
	}
	h, _ := os.UserHomeDir()
	return filepath.Join(h, "TIRIUM", "Character Sheet", "saves")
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
		b, err := os.ReadFile(filepath.Join(dir, e.Name()))
		if err == nil {
			out[k] = string(b)
		}
	}
	return out
}

// before a file is changed or removed for the first time today, keep the old copy in backups/<date>/
func snapshot(dir, name, suffix string) {
	src := filepath.Join(dir, name)
	b, err := os.ReadFile(src)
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

// Characters live in the WebView2 profile, which Windows names after the exe file (%AppData%\<exe name>).
// An exe with another file name starts with an empty profile and cannot see characters saved by the old one.
// Read-only: look through every other sheet profile and hand any saved characters to the page, which adds
// the ones it does not already have to the library. Nothing is moved, copied over or deleted.
func findOldCharacters(logPath string) string {
	var lg strings.Builder
	defer func() { _ = os.WriteFile(logPath, []byte(lg.String()), 0644) }()
	lg.WriteString("exe: " + os.Args[0] + "\n")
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
	// A) old copies of the app. Version 1.0 kept one fixed profile at %LOCALAPPDATA%\TiriumSheet\webview,
	// even older ones kept one per exe file name under %AppData%, so look at every place a profile can be.
	var cands []string
	seen := map[string]bool{}
	addCand := func(p string) {
		k := strings.ToLower(p)
		if !seen[k] && !strings.EqualFold(filepath.Base(p), "EBWebView") {
			seen[k] = true
			cands = append(cands, p)
		}
	}
	if lad := os.Getenv("LocalAppData"); lad != "" {
		addCand(filepath.Join(lad, "TiriumSheet", "webview"))
		addCand(filepath.Join(lad, "TiriumSheet"))
	}
	for _, ev := range []string{"AppData", "LocalAppData"} {
		ad := os.Getenv(ev)
		if ad == "" {
			continue
		}
		es, err := os.ReadDir(ad)
		if err != nil {
			continue
		}
		for _, e := range es {
			if !e.IsDir() {
				continue
			}
			base := filepath.Join(ad, e.Name())
			addCand(base)
			if strings.Contains(strings.ToLower(e.Name()), "tirium") {
				subs, _ := os.ReadDir(base)
				for _, s2 := range subs {
					if s2.IsDir() {
						addCand(filepath.Join(base, s2.Name()))
						subs3, _ := os.ReadDir(filepath.Join(base, s2.Name()))
						for _, s3 := range subs3 {
							if s3.IsDir() {
								addCand(filepath.Join(base, s2.Name(), s3.Name()))
							}
						}
					}
				}
			}
		}
	}
	for _, base := range cands {
		var ldbDir string
		for _, c := range []string{
			filepath.Join(base, "EBWebView", "Default", "Local Storage", "leveldb"),
			filepath.Join(base, "Default", "Local Storage", "leveldb"),
		} {
			if st, err := os.Stat(c); err == nil && st.IsDir() {
				ldbDir = c
				break
			}
		}
		if ldbDir == "" {
			continue
		}
		lg.WriteString("old app profile: " + base + "\n")
		got := map[string]string{}
		child := runDump(base)
		lg.WriteString("  browser engine read " + strconv.Itoa(len(child)) + " entries\n")
		for k, v := range child {
			if keep(k) {
				got[k] = v
			}
		}
		ldbErrs = nil
		ls := readLocalStorage(ldbDir)
		lg.WriteString("  file reader read " + strconv.Itoa(len(ls)) + " entries")
		if len(ldbErrs) > 0 {
			lg.WriteString(", could not open: " + strings.Join(ldbErrs, "; "))
		}
		lg.WriteString("\n")
		for k, v := range ls {
			if keep(k) {
				if old, ok := got[k]; !ok || (len(child) == 0 && len(v) > len(old)) {
					got[k] = v
				}
			}
		}
		add(base, got)
	}
	// B) the html version opened in a browser keeps its saves in the browser's own profile
	if lad := os.Getenv("LocalAppData"); lad != "" {
		for _, ud := range []string{
			filepath.Join(lad, "Google", "Chrome", "User Data"),
			filepath.Join(lad, "Microsoft", "Edge", "User Data"),
			filepath.Join(lad, "BraveSoftware", "Brave-Browser", "User Data"),
		} {
			ps, err := os.ReadDir(ud)
			if err != nil {
				continue
			}
			for _, p := range ps {
				ldbDir := filepath.Join(ud, p.Name(), "Local Storage", "leveldb")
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
				if len(got) > 0 {
					lg.WriteString("browser profile: " + filepath.Join(ud, p.Name()) + "\n")
					add(filepath.Join(ud, p.Name()), got)
				}
			}
		}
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

func main() {
	if len(os.Args) >= 4 && os.Args[1] == "--dump" {
		dumpMain(os.Args[2], os.Args[3])
		return
	}
	p := filepath.Join(os.TempDir(), "tirium_character_terminal.html")
	if err := os.WriteFile(p, page, 0644); err != nil {
		os.Exit(1)
	}
	dir := saveDir()
	_ = os.MkdirAll(dir, 0755)
	pruneBackups(dir)
	w := webview2.NewWithOptions(webview2.WebViewOptions{
		AutoFocus: true,
		// one fixed profile folder, so renaming or re-downloading the exe never loses characters again
		DataPath: filepath.Join(filepath.Dir(dir), "profile"),
		WindowOptions: webview2.WindowOptions{
			Title: "Tirium Character Sheet", Width: 1500, Height: 950, IconId: 1, Center: true,
		},
	})
	if w == nil {
		// No WebView2 runtime: open the page in the default browser instead.
		_ = exec.Command("rundll32", "url.dll,FileProtocolHandler", p).Start()
		return
	}
	defer w.Destroy()
	w.SetSize(1500, 950, webview2.HintNone)
	w.Bind("__setTitle", func(t string) { w.SetTitle(t) })
	w.Bind("__saveAs", func(name, b64 string) string { return saveAsDialog(uintptr(w.Window()), name, b64) })
	// Bound calls run on the window's own thread, so anything slow here freezes the whole sheet.
	// Saves are therefore only queued; one background worker does the file work.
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
				// the one-step-back copy is refreshed at most every 5 minutes, not on every save
				if time.Since(dpPrevAt[key]) > 5*time.Minute {
					_ = atomicWrite(filepath.Join(dir, name+".prev"), old)
					dpPrevAt[key] = time.Now()
				}
			}
			if err := atomicWrite(filepath.Join(dir, name), []byte(val)); err != nil {
				_ = err
			}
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
	w.Bind("__diskPut", func(key, val string) bool {
		if key == "" || strings.ContainsAny(key, `/\`) {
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
		if key == "" || strings.ContainsAny(key, `/\`) {
			return false
		}
		mu.Lock()
		defer mu.Unlock()
		name := fname(key)
		snapshot(dir, name, ".deleted")
		return os.Remove(filepath.Join(dir, name)) == nil
	})
	startDMListener()
	w.Bind("__findDM", func() string { return findDM() })
	w.Bind("__diskOpen", func() { _ = exec.Command("explorer", dir).Start() })
	w.Bind("__diskDir", func() string { return dir })
	disk, _ := json.Marshal(readAll(dir))
	dj, _ := json.Marshal(dir)
	var recMu sync.Mutex
	var recChunks []string
	recDone, recRunning := false, false
	// the search only runs when the Library's "Find Older Characters" button asks for it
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
	w.Init(fmt.Sprintf("window.__ASSET_BASE=%q;", startAssets(47311)))
	w.Init(titleJS)
	installFrame(w)
	w.Init(`(function(){if(window.top!==window)return;try{
var D=` + string(disk) + `, ls=window.localStorage;
var mine=function(k){return typeof k==='string'&&k.toLowerCase().indexOf('tir')===0;};
Object.keys(D).forEach(function(k){try{if(ls.getItem(k)!==D[k])ls.setItem(k,D[k]);}catch(e){}});
var pend={},tm=null;
var flush=function(){tm=null;var P=pend;pend={};Object.keys(P).forEach(function(k){try{if(P[k]===null)window.__diskDel(k);else window.__diskPut(k,P[k]);}catch(e){}});};
var queue=function(k,v){pend[k]=v;if(!tm)tm=setTimeout(flush,3000);};
var S=Storage.prototype,si=S.setItem,ri=S.removeItem,ci=S.clear;
S.setItem=function(k,v){si.apply(this,arguments);if(this===ls&&mine(k))queue(k,String(v));};
S.removeItem=function(k){ri.apply(this,arguments);if(this===ls&&mine(k))queue(k,null);};
S.clear=function(){var ks=[];for(var i=0;i<ls.length;i++)ks.push(ls.key(i));ci.apply(this,arguments);if(this===ls)ks.forEach(function(k){if(mine(k))queue(k,null);});};
for(var i=0;i<ls.length;i++){var k=ls.key(i);if(mine(k)&&D[k]!==ls.getItem(k))queue(k,ls.getItem(k));}
document.addEventListener('visibilitychange',function(){if(document.hidden&&tm){clearTimeout(tm);flush();}});
window.addEventListener('pagehide',function(){if(tm){clearTimeout(tm);flush();}});
window.__diskSave={dir:` + string(dj) + `,open:function(){try{window.__diskOpen()}catch(e){}}};
}catch(e){}})();`)
	w.Navigate("file:///" + filepath.ToSlash(p))
	w.Run()
}
