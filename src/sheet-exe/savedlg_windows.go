package main

import (
	"encoding/base64"
	"os"
	"path/filepath"
	"strings"
	"syscall"
	"unicode/utf16"
	"unsafe"
)

type openFileName struct {
	StructSize    uint32
	Owner         uintptr
	Instance      uintptr
	Filter        *uint16
	CustomFilter  *uint16
	MaxCustFilter uint32
	FilterIndex   uint32
	File          *uint16
	MaxFile       uint32
	FileTitle     *uint16
	MaxFileTitle  uint32
	InitialDir    *uint16
	Title         *uint16
	Flags         uint32
	FileOffset    uint16
	FileExtension uint16
	DefExt        *uint16
	CustData      uintptr
	FnHook        uintptr
	TemplateName  *uint16
	PvReserved    uintptr
	DwReserved    uint32
	FlagsEx       uint32
}

var lastSaveDir string

// saveAsDialog shows the Windows "Save As" window and writes the file where the person picks.
// Returns "ok", "cancel" or "err".
func saveAsDialog(owner uintptr, name, b64 string) string {
	data, err := base64.StdEncoding.DecodeString(b64)
	if err != nil {
		return "err"
	}
	ext := strings.TrimPrefix(strings.ToLower(filepath.Ext(name)), ".")
	if ext == "" {
		ext = "json"
	}
	filter := utf16.Encode([]rune("Tirium file (*." + ext + ")\x00*." + ext + "\x00All files (*.*)\x00*.*\x00\x00"))
	buf := make([]uint16, 1024)
	copy(buf, utf16.Encode([]rune(name)))
	title, _ := syscall.UTF16PtrFromString("Save as")
	de, _ := syscall.UTF16PtrFromString(ext)
	ofn := openFileName{Owner: owner, Filter: &filter[0], FilterIndex: 1, File: &buf[0], MaxFile: uint32(len(buf)), Title: title, DefExt: de,
		Flags: 0x00000002 | 0x00000800 | 0x00080000 | 0x00000008} // overwrite prompt, path must exist, explorer style, no change dir
	ofn.StructSize = uint32(unsafe.Sizeof(ofn))
	if lastSaveDir != "" {
		ofn.InitialDir, _ = syscall.UTF16PtrFromString(lastSaveDir)
	}
	dll := syscall.NewLazyDLL("comdlg32.dll")
	r, _, _ := dll.NewProc("GetSaveFileNameW").Call(uintptr(unsafe.Pointer(&ofn)))
	if r == 0 {
		return "cancel"
	}
	p := syscall.UTF16ToString(buf)
	if err := os.WriteFile(p, data, 0644); err != nil {
		return "err"
	}
	lastSaveDir = filepath.Dir(p)
	return "ok"
}
