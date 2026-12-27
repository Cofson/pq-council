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
	"sync"
	"time"
)

func main() {
	timeout := flag.Duration("timeout", 10*time.Second, "per-handshake timeout")
	file := flag.String("f", "", "file with one host per line (# comments allowed)")
	noHSTS := flag.Bool("no-hsts", false, "do not send the HEAD request that reads the Strict-Transport-Security header")
	parallel := flag.Int("parallel", 1, "hosts probed at the same time (each host still gets its handshakes one after another)")
	flag.Usage = func() {
		fmt.Fprintln(os.Stderr, "usage: tlsprobe [-timeout 10s] [-no-hsts] [-f hosts.txt] [host ...]")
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

	// Each host gets a handful of ordinary handshakes, one after another; -parallel only
	// spreads different hosts over a few workers. Output keeps the input order.
	if *parallel < 1 {
		*parallel = 1
	}
	out := make([]Result, len(hosts))
	sem := make(chan struct{}, *parallel)
	var wg sync.WaitGroup
	for i, h := range hosts {
		wg.Add(1)
		sem <- struct{}{}
		go func(i int, h string) {
			defer wg.Done()
			defer func() { <-sem }()
			out[i] = Probe(context.Background(), h, net.JoinHostPort(h, "443"), Options{Timeout: *timeout, SkipHSTS: *noHSTS})
		}(i, h)
	}
	wg.Wait()
	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", "  ")
	if err := enc.Encode(out); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
