#!/usr/bin/env python3
"""Join thin Mach-O files (arm64 + x86_64) into one universal ("fat") file, like Apple's lipo does.
usage: macfat.py OUT thin1 thin2 ..."""
import struct, sys

def thin_info(path):
    b = open(path, 'rb').read()
    magic, cpu, sub = struct.unpack('<Iii', b[:12])
    if magic != 0xfeedfacf:
        raise SystemExit(path + ': not a 64-bit Mach-O file')
    return b, cpu, sub & 0x00ffffff

def main():
    out, ins = sys.argv[1], sys.argv[2:]
    parts = [thin_info(p) for p in ins]
    align = 14
    hdr = 8 + 20 * len(parts)
    off = (hdr + (1 << align) - 1) >> align << align
    entries, body = [], b''
    for b, cpu, sub in parts:
        entries.append(struct.pack('>iiIII', cpu, sub, off + len(body), len(b), align))
        body += b + b'\0' * ((-len(b)) % (1 << align))
    data = struct.pack('>II', 0xcafebabe, len(parts)) + b''.join(entries)
    data += b'\0' * (off - len(data)) + body
    open(out, 'wb').write(data.rstrip(b'\0') if False else data)

main()
