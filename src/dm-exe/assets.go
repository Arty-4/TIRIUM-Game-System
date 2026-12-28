package main

import (
	"fmt"
	"net"
	"net/http"
	"os"
	"path/filepath"
	"runtime"
	"strings"
)

// Sounds and big pictures no longer live inside the program: the TIRIUM launcher puts them in the assets folder and
// this small loopback server hands them to the page when it asks (nothing is cached by the browser).
func assetsDir() string {
	if v := os.Getenv("TIRIUM_HOME"); v != "" {
		return filepath.Join(v, "assets")
	}
	h, _ := os.UserHomeDir()
	switch runtime.GOOS {
	case "windows":
		if l := os.Getenv("LOCALAPPDATA"); l != "" {
			return filepath.Join(l, "TIRIUM", "assets")
		}
		return filepath.Join(h, "TIRIUM", "assets")
	case "darwin":
		return filepath.Join(h, "Library", "Application Support", "TIRIUM", "assets")
	}
	return filepath.Join(h, ".tirium", "assets")
}

// startAssets serves the assets folder on 127.0.0.1 and returns its base URL ("http://127.0.0.1:port/").
func startAssets(prefPort int) string {
	var ln net.Listener
	var err error
	for _, p := range []int{prefPort, 0} {
		ln, err = net.Listen("tcp", fmt.Sprintf("127.0.0.1:%d", p))
		if err == nil {
			break
		}
	}
	if err != nil {
		return ""
	}
	root := assetsDir()
	mux := http.NewServeMux()
	mux.HandleFunc("/a/", func(w http.ResponseWriter, r *http.Request) {
		name := filepath.Base(r.URL.Path)
		if name == "" || name == "." || strings.ContainsAny(name, `/\`) {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Access-Control-Allow-Origin", "*")
		w.Header().Set("Cache-Control", "no-store")
		http.ServeFile(w, r, filepath.Join(root, "a", name))
	})
	registerHard(mux, hardRoot())
	go http.Serve(ln, mux)
	return "http://" + ln.Addr().String() + "/"
}
