#!/usr/bin/env python3
"""Pack extracted app assets (sounds, big pictures) into zips for the launcher, and update assets.json.
usage: python3 tools/packassets.py <folder-with-files> --id dm-audio --for dm --min dm=1.31.0 [--prefix a] [--max-mb 22]
The folder holds the files that the apps ask for as '/a/<name>' (so name them <folder>/<name>). Run from the repo root.
Packs are named <id>-1.zip, <id>-2.zip ... under dist/assets/; older packs with the same id are replaced.
assets.json lists every pack with a checksum and every file with its own checksum (used by the launcher's Verify)."""
import sys, os, json, hashlib, zipfile, argparse, glob
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('--id', required=True)
ap.add_argument('--for', dest='apps', action='append', required=True); ap.add_argument('--min', action='append', default=[])
ap.add_argument('--prefix', default='a'); ap.add_argument('--max-mb', type=float, default=22)
a = ap.parse_args()
os.makedirs('dist/assets', exist_ok=True)
for f in glob.glob('dist/assets/%s-*.zip' % a.id): os.remove(f)
files = sorted(f for f in os.listdir(a.src) if os.path.isfile(os.path.join(a.src, f)))
packs, cur, cur_size = [], [], 0
for f in files:
    sz = os.path.getsize(os.path.join(a.src, f))
    if cur and cur_size + sz > a.max_mb * 1048576: packs.append(cur); cur, cur_size = [], 0
    cur.append(f); cur_size += sz
if cur: packs.append(cur)
man = json.load(open('assets.json')) if os.path.exists('assets.json') else {'version': '1', 'packs': []}
man['packs'] = [p for p in man['packs'] if not p['id'].startswith(a.id + '-')]
mins = dict(m.split('=', 1) for m in a.min)
for i, grp in enumerate(packs, 1):
    name = '%s-%d.zip' % (a.id, i); path = 'dist/assets/' + name; flist = []
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_STORED) as z:
        for f in grp:
            data = open(os.path.join(a.src, f), 'rb').read()
            z.writestr('%s/%s' % (a.prefix, f), data)
            flist.append({'p': '%s/%s' % (a.prefix, f), 'h': hashlib.sha256(data).hexdigest(), 's': len(data)})
    blob = open(path, 'rb').read()
    man['packs'].append({'id': '%s-%d' % (a.id, i), 'for': a.apps, 'min': mins, 'path': path,
                         'sha256': hashlib.sha256(blob).hexdigest(), 'size': len(blob), 'files': flist})
    print(path, len(grp), 'files', round(len(blob) / 1048576, 1), 'MB')
man['version'] = str(int(man.get('version', '1')) + 1) if str(man.get('version', '1')).isdigit() else '1'
json.dump(man, open('assets.json', 'w'), separators=(',', ':'))
print('assets.json', os.path.getsize('assets.json') // 1024, 'KB, version', man['version'])
