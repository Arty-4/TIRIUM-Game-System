module tiriumlauncher

go 1.24

require (
	github.com/abemedia/go-webview v0.0.0-20250327021345-7b06ad397f16
	github.com/ebitengine/purego v0.9.1
	github.com/go-ole/go-ole v1.3.0
	github.com/jchv/go-webview2 v0.0.0-20260205173254-56598839c808
	golang.org/x/sys v0.1.0
)

require github.com/jchv/go-winloader v0.0.0-20250406163304-c1995be93bd1 // indirect

replace golang.org/x/sys => github.com/golang/sys v0.30.0
