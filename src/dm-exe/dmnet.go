package main

import (
	"encoding/json"
	"fmt"
	"io"
	"net"
	"net/http"
	"os"
	"strconv"
	"strings"
	"sync"
	"time"
)

// Messaging hub: players' sheets poll this over the local network, the DM page talks to it over loopback.
const (
	hubPort    = 47300
	beaconPort = 47301
)

type hubPeer struct {
	Cid  string `json:"cid"`
	Name string `json:"name"`
	Last int64  `json:"last"`
	IP   string `json:"ip"`
	// Latest health snapshot a sheet pushed (live party view) and when it arrived.
	Status   json.RawMessage `json:"status,omitempty"`
	StatusTs int64           `json:"statusTs,omitempty"`
}
type hubItem struct {
	Seq  int             `json:"seq"`
	Body json.RawMessage `json:"body"`
	cid  string
	id   string
}
type hubReply struct {
	Seq  int             `json:"seq"`
	Cid  string          `json:"cid"`
	Name string          `json:"name"`
	Ts   int64           `json:"ts"`
	Body json.RawMessage `json:"body"`
}
type hubDeliv struct {
	Idx int    `json:"idx"`
	Cid string `json:"cid"`
	Id  string `json:"id"`
	Ts  int64  `json:"ts"`
}

var hub = struct {
	sync.Mutex
	peers  map[string]*hubPeer
	queues map[string][]hubItem
	seq    int
	inbox  []hubReply
	deliv  []hubDeliv
}{peers: map[string]*hubPeer{}, queues: map[string][]hubItem{}}

func isLoop(r *http.Request) bool {
	h, _, err := net.SplitHostPort(r.RemoteAddr)
	if err != nil {
		return false
	}
	ip := net.ParseIP(h)
	return ip != nil && ip.IsLoopback()
}

func cors(w http.ResponseWriter) {
	w.Header().Set("Access-Control-Allow-Origin", "*")
	w.Header().Set("Access-Control-Allow-Private-Network", "true")
	w.Header().Set("Access-Control-Allow-Headers", "*")
	w.Header().Set("Cache-Control", "no-store")
	w.Header().Set("Content-Type", "application/json")
}

func localIPs() []string {
	var out []string
	ifs, _ := net.Interfaces()
	for _, ifc := range ifs {
		if ifc.Flags&net.FlagUp == 0 || ifc.Flags&net.FlagLoopback != 0 {
			continue
		}
		as, _ := ifc.Addrs()
		for _, a := range as {
			if n, ok := a.(*net.IPNet); ok && n.IP.To4() != nil {
				out = append(out, n.IP.String())
			}
		}
	}
	return out
}

func startHub(name string) error {
	ln, err := net.Listen("tcp", fmt.Sprintf("0.0.0.0:%d", hubPort))
	if err != nil {
		return err
	}
	mux := http.NewServeMux()
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		cors(w)
		if r.Method == "OPTIONS" {
			w.WriteHeader(204)
			return
		}
		json.NewEncoder(w).Encode(map[string]any{"tirium": "dm", "name": name})
	})
	mux.HandleFunc("/poll", func(w http.ResponseWriter, r *http.Request) {
		cors(w)
		q := r.URL.Query()
		cid := strings.TrimSpace(q.Get("cid"))
		if cid == "" || len(cid) > 80 {
			w.WriteHeader(400)
			return
		}
		ack, _ := strconv.Atoi(q.Get("ack"))
		h, _, _ := net.SplitHostPort(r.RemoteAddr)
		hub.Lock()
		p := hub.peers[cid]
		if p == nil {
			p = &hubPeer{Cid: cid}
			hub.peers[cid] = p
		}
		if n := q.Get("name"); n != "" {
			if len(n) > 80 {
				n = n[:80]
			}
			p.Name = n
		}
		p.Last = time.Now().UnixMilli()
		p.IP = h
		keep := hub.queues[cid][:0]
		for _, it := range hub.queues[cid] {
			if it.Seq <= ack {
				hub.deliv = append(hub.deliv, hubDeliv{Idx: len(hub.deliv) + 1, Cid: cid, Id: it.id, Ts: time.Now().UnixMilli()})
			} else {
				keep = append(keep, it)
			}
		}
		hub.queues[cid] = keep
		// Send at most about 1.5 MB per poll (always at least one item) so a slow Wi-Fi link is never stuck on one huge answer.
		out := []hubItem{}
		size := 0
		for _, it := range keep {
			if len(out) > 0 && size+len(it.Body) > 3<<19 {
				break
			}
			out = append(out, it)
			size += len(it.Body)
		}
		// Build the answer while holding the lock, but write it to the network after letting go,
		// so one slow player can never block the DM Dashboard or the other players.
		buf, _ := json.Marshal(map[string]any{"items": out})
		hub.Unlock()
		w.Header().Set("Content-Type", "application/json")
		w.Write(buf)
	})
	mux.HandleFunc("/reply", func(w http.ResponseWriter, r *http.Request) {
		cors(w)
		if r.Method == "OPTIONS" {
			w.WriteHeader(204)
			return
		}
		b, _ := io.ReadAll(io.LimitReader(r.Body, 4<<20))
		if !json.Valid(b) {
			w.WriteHeader(400)
			return
		}
		cid := r.URL.Query().Get("cid")
		nm := r.URL.Query().Get("name")
		hub.Lock()
		hub.seq++
		hub.inbox = append(hub.inbox, hubReply{Seq: len(hub.inbox) + 1, Cid: cid, Name: nm, Ts: time.Now().UnixMilli(), Body: b})
		hub.Unlock()
		w.Write([]byte(`{"ok":true}`))
	})
	mux.HandleFunc("/status", func(w http.ResponseWriter, r *http.Request) {
		cors(w)
		if r.Method == "OPTIONS" {
			w.WriteHeader(204)
			return
		}
		cid := strings.TrimSpace(r.URL.Query().Get("cid"))
		b, _ := io.ReadAll(io.LimitReader(r.Body, 256<<10))
		if cid == "" || len(cid) > 80 || !json.Valid(b) {
			w.WriteHeader(400)
			return
		}
		h, _, _ := net.SplitHostPort(r.RemoteAddr)
		hub.Lock()
		p := hub.peers[cid]
		if p == nil {
			p = &hubPeer{Cid: cid}
			hub.peers[cid] = p
		}
		if n := r.URL.Query().Get("name"); n != "" && len(n) <= 80 {
			p.Name = n
		}
		p.IP = h
		p.Status = json.RawMessage(b)
		p.StatusTs = time.Now().UnixMilli()
		hub.Unlock()
		w.Write([]byte(`{"ok":true}`))
	})
	mux.HandleFunc("/dm/state", func(w http.ResponseWriter, r *http.Request) {
		cors(w)
		if !isLoop(r) {
			w.WriteHeader(403)
			return
		}
		q := r.URL.Query()
		ib, _ := strconv.Atoi(q.Get("inbox"))
		dv, _ := strconv.Atoi(q.Get("deliv"))
		ips := localIPs()
		hub.Lock()
		peers := []*hubPeer{}
		for _, p := range hub.peers {
			peers = append(peers, p)
		}
		inbox := []hubReply{}
		if ib < len(hub.inbox) {
			inbox = hub.inbox[ib:]
		}
		dl := []hubDeliv{}
		if dv < len(hub.deliv) {
			dl = hub.deliv[dv:]
		}
		pend := map[string]int{}
		for c, qq := range hub.queues {
			pend[c] = len(qq)
		}
		buf, _ := json.Marshal(map[string]any{"now": time.Now().UnixMilli(), "peers": peers, "inbox": inbox, "inboxN": len(hub.inbox), "deliv": dl, "delivN": len(hub.deliv), "pending": pend, "ips": ips, "port": hubPort})
		hub.Unlock()
		w.Header().Set("Content-Type", "application/json")
		w.Write(buf)
	})
	mux.HandleFunc("/dm/send", func(w http.ResponseWriter, r *http.Request) {
		cors(w)
		if !isLoop(r) {
			w.WriteHeader(403)
			return
		}
		b, _ := io.ReadAll(io.LimitReader(r.Body, 32<<20))
		var req struct {
			Items []struct {
				To   string          `json:"to"`
				Body json.RawMessage `json:"body"`
			} `json:"items"`
		}
		if json.Unmarshal(b, &req) != nil {
			w.WriteHeader(400)
			return
		}
		// Read each message's id BEFORE taking the lock. Parsing big map or trader bodies while holding it
		// used to freeze the hub (and make the DM Dashboard show offline) whenever a player had a long queue.
		ids := make([]string, len(req.Items))
		for i, it := range req.Items {
			var m struct {
				Id string `json:"id"`
			}
			json.Unmarshal(it.Body, &m)
			ids[i] = m.Id
		}
		hub.Lock()
		for i, it := range req.Items {
			dup := false
			if ids[i] != "" {
				for _, e := range hub.queues[it.To] {
					if e.id == ids[i] {
						dup = true
						break
					}
				}
			}
			if dup {
				continue
			}
			hub.seq++
			hub.queues[it.To] = append(hub.queues[it.To], hubItem{Seq: hub.seq, Body: it.Body, id: ids[i]})
		}
		hub.Unlock()
		w.Write([]byte(`{"ok":true}`))
	})
	xferRegister(mux, name)
	go http.Serve(ln, mux)
	go beacon(name)
	return nil
}

// UDP beacon so sheets on the same network can find the DM without typing an address.
func beacon(name string) {
	msg := []byte(fmt.Sprintf("TIRIUMDM|%d|%s", hubPort, strings.ReplaceAll(name, "|", " ")))
	for {
		var targets []string
		targets = append(targets, "255.255.255.255")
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
			c, err := net.Dial("udp4", fmt.Sprintf("%s:%d", t, beaconPort))
			if err == nil {
				c.Write(msg)
				c.Close()
			}
		}
		time.Sleep(2 * time.Second)
	}
}

func dmHostName() string {
	h, _ := os.Hostname()
	if h == "" {
		h = "DM"
	}
	return h
}
