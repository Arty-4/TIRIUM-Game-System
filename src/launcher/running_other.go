//go:build !windows

package main

import (
	"os/exec"
	"regexp"
)

// isRunning reports whether anything started from this app path is running right now.
func isRunning(p string) bool {
	if p == "" {
		return false
	}
	return exec.Command("pgrep", "-f", "--", regexp.QuoteMeta(p)).Run() == nil
}
