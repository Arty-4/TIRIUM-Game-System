//go:build windows

package main

import (
	"fmt"
	"path/filepath"

	ole "github.com/go-ole/go-ole"
	"github.com/go-ole/go-ole/oleutil"
	"golang.org/x/sys/windows"
)

// makeLnk creates a Desktop shortcut through the Windows shell COM object (no PowerShell involved).
func makeLnk(name, target string) error {
	desk, err := windows.KnownFolderPath(windows.FOLDERID_Desktop, 0)
	if err != nil {
		return err
	}
	if err := ole.CoInitialize(0); err != nil {
		// already initialised on this thread is fine
		_ = err
	}
	defer ole.CoUninitialize()
	u, err := oleutil.CreateObject("WScript.Shell")
	if err != nil {
		return err
	}
	defer u.Release()
	sh, err := u.QueryInterface(ole.IID_IDispatch)
	if err != nil {
		return err
	}
	defer sh.Release()
	v, err := oleutil.CallMethod(sh, "CreateShortcut", filepath.Join(desk, name+".lnk"))
	if err != nil {
		return err
	}
	lnk := v.ToIDispatch()
	defer lnk.Release()
	oleutil.PutProperty(lnk, "TargetPath", target)
	oleutil.PutProperty(lnk, "WorkingDirectory", filepath.Dir(target))
	oleutil.PutProperty(lnk, "IconLocation", target+",0")
	if _, err := oleutil.CallMethod(lnk, "Save"); err != nil {
		return fmt.Errorf("%v", err)
	}
	return nil
}
