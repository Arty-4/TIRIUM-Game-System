//go:build !windows && !darwin

package main

func runUI(url string, done <-chan struct{}) { runUIBrowser(url, done) }
func minimizeUI()                            { minimizeBrowser() }
func runHandbookWindow(url string)           {}
func openHandbookWindow(url string) error    { return openHandbookBrowser(url) }
