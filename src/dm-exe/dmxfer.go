package main

import (
	"bytes"
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net"
	"net/http"
	"strings"
	"sync"
	"time"
)

// DM to DM transfer: two DM Dashboards on the same network find each other by a UDP beacon (its own port,
// so it never disturbs the sheets' beacon) and hand each other bundles of characters, maps and squads.
// A bundle waits in memory on the receiving side until that DM accepts it in the page.
const xferBeaconPort = 47302

type xPeer struct {
	Id   string `json:"id"`
	Name string `json:"name"`
	IP   string `json:"ip"`
	Port int    `json:"port"`
	Last int64  `json:"last"`
}
type xIn struct {
	Id   string          `json:"id"`
	From string          `json:"from"`
	Ts   int64           `json:"ts"`
	Sum  json.RawMessage `json:"sum,omitempty"`
	body json.RawMessage
}

var xfer = struct {
	sync.Mutex
	id    string
	peers map[string]*xPeer
	in    []xIn
}{peers: map[string]*xPeer{}}

func xferPrivate(r *http.Request) bool {
	h, _, err := net.SplitHostPort(r.RemoteAddr)
	if err != nil {
		return false
	}
	ip := net.ParseIP(h)
	return ip != nil && (ip.IsLoopback() || ip.IsPrivate() || ip.IsLinkLocalUnicast())
}

func xferRegister(mux *http.ServeMux, name string) {
	b := make([]byte, 6)
	rand.Read(b)
	xfer.id = hex.EncodeToString(b)
	// Who else is out there (loopback only: the page asks).
	mux.HandleFunc("/dm/xpeers", func(w http.ResponseWriter, r *http.Request) {
		cors(w)
		if !isLoop(r) {
			w.WriteHeader(403)
			return
		}
		now := time.Now().UnixMilli()
		xfer.Lock()
		out := []*xPeer{}
		for id, p := range xfer.peers {
			if now-p.Last > 15000 {
				delete(xfer.peers, id)
				continue
			}
			out = append(out, p)
		}
		xfer.Unlock()
		json.NewEncoder(w).Encode(map[string]any{"me": xfer.id, "name": name, "peers": out})
	})
	// The page hands over a bundle; this forwards it to the other DM.
	mux.HandleFunc("/dm/xsend", func(w http.ResponseWriter, r *http.Request) {
		cors(w)
		if !isLoop(r) {
			w.WriteHeader(403)
			return
		}
		to := r.URL.Query().Get("to")
		xfer.Lock()
		p := xfer.peers[to]
		var pp xPeer
		if p != nil {
			pp = *p
		}
		xfer.Unlock()
		if p == nil {
			w.WriteHeader(404)
			w.Write([]byte(`{"ok":false,"err":"That DM Dashboard is not visible on the network any more."}`))
			return
		}
		body, _ := io.ReadAll(io.LimitReader(r.Body, 300<<20))
		if !json.Valid(body) {
			w.WriteHeader(400)
			return
		}
		url := fmt.Sprintf("http://%s:%d/dm/xrecv?from=%s", pp.IP, pp.Port, strings.ReplaceAll(name, " ", "%20"))
		cl := &http.Client{Timeout: 120 * time.Second}
		resp, err := cl.Post(url, "application/json", bytes.NewReader(body))
		if err != nil {
			w.WriteHeader(502)
			w.Write([]byte(`{"ok":false,"err":"Could not reach that DM Dashboard. Check that it is open and the firewall allows it."}`))
			return
		}
		defer resp.Body.Close()
		if resp.StatusCode != 200 {
			w.WriteHeader(502)
			w.Write([]byte(`{"ok":false,"err":"The other DM Dashboard refused it."}`))
			return
		}
		w.Write([]byte(`{"ok":true}`))
	})
	// The other DM's hub posts here. Only machines on the local network are accepted.
	mux.HandleFunc("/dm/xrecv", func(w http.ResponseWriter, r *http.Request) {
		cors(w)
		if r.Method == "OPTIONS" {
			w.WriteHeader(204)
			return
		}
		if !xferPrivate(r) {
			w.WriteHeader(403)
			return
		}
		body, _ := io.ReadAll(io.LimitReader(r.Body, 300<<20))
		if !json.Valid(body) {
			w.WriteHeader(400)
			return
		}
		var m struct {
			Sum json.RawMessage `json:"sum"`
		}
		json.Unmarshal(body, &m)
		from := r.URL.Query().Get("from")
		if len(from) > 80 {
			from = from[:80]
		}
		idb := make([]byte, 6)
		rand.Read(idb)
		xfer.Lock()
		xfer.in = append(xfer.in, xIn{Id: hex.EncodeToString(idb), From: from, Ts: time.Now().UnixMilli(), Sum: m.Sum, body: body})
		if len(xfer.in) > 6 {
			xfer.in = xfer.in[len(xfer.in)-6:]
		}
		xfer.Unlock()
		w.Write([]byte(`{"ok":true}`))
	})
	// The page lists waiting bundles, fetches one, and clears it.
	mux.HandleFunc("/dm/xin", func(w http.ResponseWriter, r *http.Request) {
		cors(w)
		if !isLoop(r) {
			w.WriteHeader(403)
			return
		}
		xfer.Lock()
		defer xfer.Unlock()
		if id := r.URL.Query().Get("get"); id != "" {
			for _, e := range xfer.in {
				if e.Id == id {
					w.Write(e.body)
					return
				}
			}
			w.WriteHeader(404)
			return
		}
		if id := r.URL.Query().Get("drop"); id != "" {
			keep := xfer.in[:0]
			for _, e := range xfer.in {
				if e.Id != id {
					keep = append(keep, e)
				}
			}
			xfer.in = keep
			w.Write([]byte(`{"ok":true}`))
			return
		}
		list := []xIn{}
		list = append(list, xfer.in...)
		json.NewEncoder(w).Encode(map[string]any{"in": list})
	})
	go xferListen()
	go xferBeacon(name)
}

func xferBeacon(name string) {
	msg := []byte(fmt.Sprintf("TIRIUMDMX|%s|%d|%s", xfer.id, hubPort, strings.ReplaceAll(name, "|", " ")))
	for {
		targets := []string{"255.255.255.255"}
		ifs, _ := net.Interfaces()
		for _, ifc := range ifs {
			if ifc.Flags&net.FlagUp == 0 || ifc.Flags&net.FlagLoopback != 0 {
				continue
			}
			as, _ := ifc.Addrs()
			for _, a := range as {
				if n, ok := a.(*net.IPNet); ok && n.IP.To4() != nil {
					ip := n.IP.To4()
					bc := make(net.IP, 4)
					for i := range bc {
						bc[i] = ip[i] | ^n.Mask[len(n.Mask)-4+i]
					}
					targets = append(targets, bc.String())
				}
			}
		}
		for _, t := range targets {
			c, err := net.Dial("udp4", fmt.Sprintf("%s:%d", t, xferBeaconPort))
			if err == nil {
				c.Write(msg)
				c.Close()
			}
		}
		time.Sleep(3 * time.Second)
	}
}

func xferListen() {
	pc, err := net.ListenPacket("udp4", fmt.Sprintf("0.0.0.0:%d", xferBeaconPort))
	if err != nil {
		return
	}
	buf := make([]byte, 600)
	for {
		n, addr, err := pc.ReadFrom(buf)
		if err != nil {
			return
		}
		parts := strings.SplitN(string(buf[:n]), "|", 4)
		if len(parts) < 4 || parts[0] != "TIRIUMDMX" || parts[1] == xfer.id {
			continue
		}
		var port int
		fmt.Sscanf(parts[2], "%d", &port)
		ip, _, _ := net.SplitHostPort(addr.String())
		if port == 0 || ip == "" {
			continue
		}
		xfer.Lock()
		xfer.peers[parts[1]] = &xPeer{Id: parts[1], Name: parts[3], IP: ip, Port: port, Last: time.Now().UnixMilli()}
		xfer.Unlock()
	}
}
