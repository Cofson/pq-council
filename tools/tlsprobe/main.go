package main

import (
	"bufio"
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"net"
	"os"
	"strings"
	"time"
)

func main() {
	timeout := flag.Duration("timeout", 10*time.Second, "per-handshake timeout")
	file := flag.String("f", "", "file with one host per line (# comments allowed)")
	flag.Usage = func() {
		fmt.Fprintln(os.Stderr, "usage: tlsprobe [-timeout 10s] [-f hosts.txt] [host ...]")
		flag.PrintDefaults()
	}
	flag.Parse()

	hosts := flag.Args()
	if *file != "" {
		f, err := os.Open(*file)
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(2)
		}
		sc := bufio.NewScanner(f)
		for sc.Scan() {
			line := strings.TrimSpace(strings.SplitN(sc.Text(), "#", 2)[0])
			if line != "" {
				hosts = append(hosts, line)
			}
		}
		f.Close()
	}
	if len(hosts) == 0 {
		flag.Usage()
		os.Exit(2)
	}

	// One host at a time: a handful of ordinary handshakes per host, nothing more.
	out := make([]Result, 0, len(hosts))
	for _, h := range hosts {
		out = append(out, Probe(context.Background(), h, net.JoinHostPort(h, "443"), Options{Timeout: *timeout}))
	}
	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", "  ")
	if err := enc.Encode(out); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
