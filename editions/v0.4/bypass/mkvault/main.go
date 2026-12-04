// mkvault: writes a KeePass KDBX 4 vault for the secrets-index Bypass entrant. DUMMY DATA ONLY.
//
//	mkvault OUT.kdbx < KEY=VALUE lines
//
// The master password comes from the environment variable BYPASS_BENCH_PASSWORD (a dummy passphrase), never argv.
// Each input line becomes one entry in the root group: Title = KEY, Password = VALUE (protected). Values never
// reach argv or a file other than the vault. It refuses to overwrite OUT. Built with the upstream library that
// Bypass 0.5.0 vendors (github.com/tobischo/gokeepasslib/v3 v3.6.0), default KDBX 4 header of that library.
package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"

	"github.com/tobischo/gokeepasslib/v3"
	w "github.com/tobischo/gokeepasslib/v3/wrappers"
)

func die(msg string) {
	fmt.Fprintln(os.Stderr, "mkvault: "+msg)
	os.Exit(1)
}

func main() {
	if len(os.Args) != 2 {
		die("usage: mkvault OUT.kdbx < KEY=VALUE lines (password in BYPASS_BENCH_PASSWORD)")
	}
	pw := os.Getenv("BYPASS_BENCH_PASSWORD")
	if pw == "" {
		die("BYPASS_BENCH_PASSWORD is empty")
	}
	root := gokeepasslib.NewGroup()
	root.Name = "bench"
	sc := bufio.NewScanner(os.Stdin)
	sc.Buffer(make([]byte, 1<<20), 1<<20)
	n := 0
	seen := map[string]bool{}
	for sc.Scan() {
		line := sc.Text()
		if line == "" {
			continue
		}
		k, v, ok := strings.Cut(line, "=")
		if !ok || k == "" || seen[k] {
			die(fmt.Sprintf("bad or duplicate input line %d", n+1))
		}
		seen[k] = true
		e := gokeepasslib.NewEntry()
		e.Values = append(e.Values,
			gokeepasslib.ValueData{Key: "Title", Value: gokeepasslib.V{Content: k}},
			gokeepasslib.ValueData{Key: "UserName", Value: gokeepasslib.V{Content: "bench"}},
			gokeepasslib.ValueData{Key: "Password", Value: gokeepasslib.V{Content: v, Protected: w.NewBoolWrapper(true)}})
		root.Entries = append(root.Entries, e)
		n++
	}
	if err := sc.Err(); err != nil {
		die("read stdin: " + err.Error())
	}
	if n == 0 {
		die("no entries on stdin")
	}
	db := gokeepasslib.NewDatabase(gokeepasslib.WithDatabaseKDBXVersion4())
	db.Content.Meta.DatabaseName = "secrets-index bench (dummy data)"
	db.Credentials = gokeepasslib.NewPasswordCredentials(pw)
	db.Content.Root = &gokeepasslib.RootData{Groups: []gokeepasslib.Group{root}}
	if err := db.LockProtectedEntries(); err != nil {
		die("lock: " + err.Error())
	}
	f, err := os.OpenFile(os.Args[1], os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
	if err != nil {
		die("create output: " + err.Error())
	}
	if err := gokeepasslib.NewEncoder(f).Encode(db); err != nil {
		f.Close()
		os.Remove(os.Args[1])
		die("encode: " + err.Error())
	}
	if err := f.Close(); err != nil {
		die("close: " + err.Error())
	}
	fmt.Printf("mkvault: wrote %d entries\n", n)
}
