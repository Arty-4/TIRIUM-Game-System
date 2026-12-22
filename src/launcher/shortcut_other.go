//go:build !windows

package main

func makeLnk(name, target string) error { return nil }
