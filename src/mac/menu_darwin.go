//go:build darwin

package main

import (
	"github.com/ebitengine/purego"
	"github.com/ebitengine/purego/objc"
)

// winFullScreen reports whether the app's window is in macOS full-screen mode. AppKit aborts the whole
// app when a full-screen window has its style mask changed, and resizing a window from code does exactly that.
// Must be called on the main thread (inside w.Dispatch).
func winFullScreen() (fs bool) {
	defer func() {
		if recover() != nil {
			fs = false
		}
	}()
	sel := objc.RegisterName
	app := objc.ID(objc.GetClass("NSApplication")).Send(sel("sharedApplication"))
	win := app.Send(sel("keyWindow"))
	if win == 0 {
		win = app.Send(sel("mainWindow"))
	}
	if win == 0 {
		if arr := app.Send(sel("windows")); arr != 0 && arr.Send(sel("count")) > 0 {
			win = arr.Send(sel("objectAtIndex:"), uintptr(0))
		}
	}
	if win == 0 {
		return false
	}
	return uint64(win.Send(sel("styleMask")))&(1<<14) != 0 // NSWindowStyleMaskFullScreen
}

// The bare WebKit window has no menu bar, so Cmd+C, Cmd+V, Cmd+A, Cmd+Q and the rest would do nothing.
// This builds the standard App, Edit and Window menus. Anything that goes wrong here is ignored:
// the app still opens, it just keeps the bare window.
func installMenu(appTitle string) {
	defer func() { _ = recover() }()
	_, _ = purego.Dlopen("/System/Library/Frameworks/AppKit.framework/AppKit", purego.RTLD_LAZY|purego.RTLD_GLOBAL)
	cls := func(n string) objc.ID { return objc.ID(objc.GetClass(n)) }
	sel := objc.RegisterName
	str := func(s string) objc.ID { return cls("NSString").Send(sel("stringWithUTF8String:"), s) }
	menu := func(title string) objc.ID {
		return cls("NSMenu").Send(sel("alloc")).Send(sel("initWithTitle:"), str(title))
	}
	const cmd, shift = uintptr(1 << 20), uintptr(1 << 17)
	item := func(title, action, key string, mask uintptr) objc.ID {
		var a objc.SEL
		if action != "" {
			a = sel(action)
		}
		it := cls("NSMenuItem").Send(sel("alloc")).Send(sel("initWithTitle:action:keyEquivalent:"), str(title), a, str(key))
		if mask != 0 {
			it.Send(sel("setKeyEquivalentModifierMask:"), mask)
		}
		return it
	}
	add := func(m, it objc.ID) { m.Send(sel("addItem:"), it) }
	sub := func(bar objc.ID, m objc.ID) {
		holder := item("", "", "", 0)
		add(bar, holder)
		holder.Send(sel("setSubmenu:"), m)
	}

	app := cls("NSApplication").Send(sel("sharedApplication"))
	bar := menu("")

	appMenu := menu(appTitle)
	add(appMenu, item("Hide "+appTitle, "hide:", "h", 0))
	add(appMenu, cls("NSMenuItem").Send(sel("separatorItem")))
	// Quit closes the window, which is the same path as clicking the red button, so the last changes are saved first.
	add(appMenu, item("Quit "+appTitle, "performClose:", "q", 0))
	sub(bar, appMenu)

	edit := menu("Edit")
	add(edit, item("Undo", "undo:", "z", 0))
	add(edit, item("Redo", "redo:", "z", cmd|shift))
	add(edit, cls("NSMenuItem").Send(sel("separatorItem")))
	add(edit, item("Cut", "cut:", "x", 0))
	add(edit, item("Copy", "copy:", "c", 0))
	add(edit, item("Paste", "paste:", "v", 0))
	add(edit, item("Select All", "selectAll:", "a", 0))
	sub(bar, edit)

	win := menu("Window")
	add(win, item("Minimize", "performMiniaturize:", "m", 0))
	add(win, item("Zoom", "performZoom:", "", 0))
	add(win, item("Close", "performClose:", "w", 0))
	sub(bar, win)

	app.Send(sel("setMainMenu:"), bar)
	app.Send(sel("activateIgnoringOtherApps:"), true)
}
