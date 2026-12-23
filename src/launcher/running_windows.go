//go:build windows

package main

import (
	"path/filepath"
	"strings"
	"unsafe"

	"golang.org/x/sys/windows"
)

// isRunning reports whether a program with this file name is running right now (any copy of it).
func isRunning(p string) bool {
	if p == "" {
		return false
	}
	want := strings.ToLower(filepath.Base(p))
	snap, err := windows.CreateToolhelp32Snapshot(windows.TH32CS_SNAPPROCESS, 0)
	if err != nil {
		return false
	}
	defer windows.CloseHandle(snap)
	var pe windows.ProcessEntry32
	pe.Size = uint32(unsafe.Sizeof(pe))
	if windows.Process32First(snap, &pe) != nil {
		return false
	}
	for {
		if strings.ToLower(windows.UTF16ToString(pe.ExeFile[:])) == want {
			return true
		}
		if windows.Process32Next(snap, &pe) != nil {
			return false
		}
	}
}
