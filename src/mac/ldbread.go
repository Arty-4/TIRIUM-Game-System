package main

// Minimal read-only reader for the LevelDB folder Chromium/WebView2 uses for localStorage.
// Only what is needed: .log (write-ahead) files and .ldb/.sst tables, newest sequence wins.

import (
	"encoding/binary"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"unicode/utf16"
)

func snappyDecode(src []byte) ([]byte, error) {
	n, k := binary.Uvarint(src)
	if k <= 0 || n > 1<<30 {
		return nil, errors.New("snappy header")
	}
	dst := make([]byte, 0, n)
	s := k
	for s < len(src) {
		tag := src[s]
		s++
		switch tag & 3 {
		case 0:
			l := int(tag >> 2)
			if l < 60 {
				l++
			} else {
				nb := l - 59
				if s+nb > len(src) {
					return nil, errors.New("snappy lit")
				}
				v := 0
				for i := 0; i < nb; i++ {
					v |= int(src[s+i]) << (8 * i)
				}
				s += nb
				l = v + 1
			}
			if s+l > len(src) {
				return nil, errors.New("snappy lit len")
			}
			dst = append(dst, src[s:s+l]...)
			s += l
		default:
			var l, off int
			switch tag & 3 {
			case 1:
				if s >= len(src) {
					return nil, errors.New("snappy c1")
				}
				l = 4 + int((tag>>2)&7)
				off = int(tag>>5)<<8 | int(src[s])
				s++
			case 2:
				if s+2 > len(src) {
					return nil, errors.New("snappy c2")
				}
				l = 1 + int(tag>>2)
				off = int(src[s]) | int(src[s+1])<<8
				s += 2
			case 3:
				if s+4 > len(src) {
					return nil, errors.New("snappy c3")
				}
				l = 1 + int(tag>>2)
				off = int(src[s]) | int(src[s+1])<<8 | int(src[s+2])<<16 | int(src[s+3])<<24
				s += 4
			}
			if off <= 0 || off > len(dst) {
				return nil, errors.New("snappy offset")
			}
			for i := 0; i < l; i++ {
				dst = append(dst, dst[len(dst)-off])
			}
		}
	}
	return dst, nil
}

type ldbEnt struct {
	seq uint64
	del bool
	val []byte
}

func uv(b []byte) (uint64, int) { v, n := binary.Uvarint(b); return v, n }

func readBlock(f []byte, off, size uint64) ([]byte, error) {
	if off+size+5 > uint64(len(f)) {
		return nil, errors.New("block range")
	}
	b := f[off : off+size]
	if f[off+size] == 1 {
		return snappyDecode(b)
	}
	return b, nil
}

// iterate entries of a block: fn(userKeyBytesFull, value)
func eachEntry(blk []byte, fn func(k, v []byte)) {
	if len(blk) < 4 {
		return
	}
	nr := int(binary.LittleEndian.Uint32(blk[len(blk)-4:]))
	end := len(blk) - 4 - 4*nr
	if end < 0 {
		return
	}
	var key []byte
	p := 0
	for p < end {
		sh, n1 := uv(blk[p:])
		if n1 <= 0 {
			return
		}
		p += n1
		ns, n2 := uv(blk[p:])
		if n2 <= 0 {
			return
		}
		p += n2
		vl, n3 := uv(blk[p:])
		if n3 <= 0 {
			return
		}
		p += n3
		if int(sh) > len(key) || p+int(ns)+int(vl) > end {
			return
		}
		key = append(key[:sh:sh], blk[p:p+int(ns)]...)
		p += int(ns)
		fn(key, blk[p:p+int(vl)])
		p += int(vl)
	}
}

func putEnt(m map[string]ldbEnt, ik []byte, val []byte) {
	if len(ik) < 8 {
		return
	}
	uk := string(ik[:len(ik)-8])
	tag := binary.LittleEndian.Uint64(ik[len(ik)-8:])
	seq, typ := tag>>8, tag&0xff
	if o, ok := m[uk]; ok && o.seq >= seq {
		return
	}
	m[uk] = ldbEnt{seq: seq, del: typ == 0, val: append([]byte(nil), val...)}
}

func readTable(f []byte, m map[string]ldbEnt) {
	if len(f) < 48 {
		return
	}
	ft := f[len(f)-48:]
	_, a := uv(ft)
	_, b := uv(ft[a:])
	io, c := uv(ft[a+b:])
	is, _ := uv(ft[a+b+c:])
	idx, err := readBlock(f, io, is)
	if err != nil {
		return
	}
	eachEntry(idx, func(_, hv []byte) {
		o, n := uv(hv)
		s, _ := uv(hv[n:])
		blk, err := readBlock(f, o, s)
		if err != nil {
			return
		}
		eachEntry(blk, func(k, v []byte) { putEnt(m, k, v) })
	})
}

func readLog(f []byte, m map[string]ldbEnt) {
	var rec []byte
	p := 0
	for p+7 <= len(f) {
		bo := p % 32768
		if 32768-bo < 7 {
			p += 32768 - bo
			continue
		}
		l := int(binary.LittleEndian.Uint16(f[p+4:]))
		t := f[p+6]
		p += 7
		if p+l > len(f) || t == 0 && l == 0 {
			if t == 0 {
				continue
			}
			break
		}
		part := f[p : p+l]
		p += l
		switch t {
		case 1:
			applyBatch(part, m)
			rec = nil
		case 2:
			rec = append([]byte(nil), part...)
		case 3:
			rec = append(rec, part...)
		case 4:
			rec = append(rec, part...)
			applyBatch(rec, m)
			rec = nil
		}
	}
}

func applyBatch(b []byte, m map[string]ldbEnt) {
	if len(b) < 12 {
		return
	}
	seq := binary.LittleEndian.Uint64(b)
	cnt := int(binary.LittleEndian.Uint32(b[8:]))
	p := 12
	for i := 0; i < cnt && p < len(b); i++ {
		t := b[p]
		p++
		kl, n := uv(b[p:])
		if n <= 0 || p+n+int(kl) > len(b) {
			return
		}
		p += n
		k := b[p : p+int(kl)]
		p += int(kl)
		var v []byte
		if t == 1 {
			vl, n2 := uv(b[p:])
			if n2 <= 0 || p+n2+int(vl) > len(b) {
				return
			}
			p += n2
			v = b[p : p+int(vl)]
			p += int(vl)
		}
		s := seq + uint64(i)
		uk := string(k)
		if o, ok := m[uk]; ok && o.seq >= s {
			continue
		}
		m[uk] = ldbEnt{seq: s, del: t == 0, val: append([]byte(nil), v...)}
	}
}

var ldbErrs []string

// readLocalStorage returns the localStorage entries (name -> value) of the file:// origin in a WebView2/Chromium leveldb folder.
func readLocalStorage(dir string) map[string]string {
	m := map[string]ldbEnt{}
	es, err := os.ReadDir(dir)
	if err != nil {
		return nil
	}
	for _, e := range es {
		n := strings.ToLower(e.Name())
		if e.IsDir() {
			continue
		}
		f, err := readShared(filepath.Join(dir, e.Name()))
		if err != nil {
			ldbErrs = append(ldbErrs, e.Name()+": "+err.Error())
			continue
		}
		switch {
		case strings.HasSuffix(n, ".ldb"), strings.HasSuffix(n, ".sst"):
			readTable(f, m)
		case strings.HasSuffix(n, ".log"):
			readLog(f, m)
		}
	}
	out := map[string]string{}
	for k, e := range m {
		// entry keys look like "_<origin>\x00<format byte><name>"; only the sheet's own file:// origin matters
		if e.del || len(k) < 4 || k[0] != '_' {
			continue
		}
		z := strings.IndexByte(k, 0)
		if z < 0 || z+2 > len(k) || !strings.HasPrefix(strings.ToLower(k[1:z]), "file:") {
			continue
		}
		name := k[z+2:]
		if k[z+1] == 0 { // utf-16 key
			u := make([]uint16, 0, len(name)/2)
			for i := 0; i+1 < len(name); i += 2 {
				u = append(u, uint16(name[i])|uint16(name[i+1])<<8)
			}
			name = string(utf16.Decode(u))
		}
		if len(e.val) == 0 {
			continue
		}
		var val string
		if e.val[0] == 0 { // utf-16 value
			u := make([]uint16, 0, len(e.val)/2)
			for i := 1; i+1 < len(e.val); i += 2 {
				u = append(u, uint16(e.val[i])|uint16(e.val[i+1])<<8)
			}
			val = string(utf16.Decode(u))
		} else {
			r := make([]rune, 0, len(e.val))
			for _, c := range e.val[1:] {
				r = append(r, rune(c))
			}
			val = string(r)
		}
		out[name] = val
	}
	return out
}
