#!/usr/bin/env python3
"""Pack TIRIUM release files into the repo layout (splits anything over 20 MB, writes manifest.json).
Usage: python3 tools/pack.py <folder-with-whole-files> [--sheet-version 1.0.0] [--dm-version 1.0.0] [--launcher-version 1.0.0]
  [--sheet-log "Added X" --sheet-log "Fixed Y"]   (changelog lines shown in the launcher; also --dm-log, --launcher-log)
Expected files in the folder:
  TIRIUM Character Sheet.exe, TIRIUM Character Sheet-Mac.zip,
  TIRIUM_DM_Dashboard.exe, Tirium DM Dashboard-Mac.zip,
  TIRIUM.exe, TIRIUM-Mac.zip
Run it from the repo root. Then commit + push (or upload) dist/ and manifest.json."""
import sys, os, json, hashlib, argparse, datetime, shutil
PART = 20 * 1024 * 1024
NOSPLIT = 24 * 1024 * 1024  # files up to this size stay whole (GitHub web upload limit is 25 MB)
ap = argparse.ArgumentParser(); ap.add_argument('src')
ap.add_argument('--sheet-version', default=None); ap.add_argument('--dm-version', default=None); ap.add_argument('--launcher-version', default=None)  # omitted = keep the version already in manifest.json
ap.add_argument('--sheet-notes', default='Tirium character sheet.'); ap.add_argument('--dm-notes', default='GM command dashboard.'); ap.add_argument('--launcher-notes', default='TIRIUM launcher.')
for k in ('sheet','dm','launcher'): ap.add_argument('--%s-log' % k, action='append', default=[], help='one changelog line (repeat the flag for more lines)')
a = ap.parse_args()
_old = json.load(open('manifest.json')) if os.path.exists('manifest.json') else {'apps': {}}
for _k in ('sheet', 'dm', 'launcher'):
    if getattr(a, _k + '_version') is None:
        setattr(a, _k + '_version', _old['apps'].get(_k, {}).get('version', '1.0.0'))
# changelog.json keeps the history: {"sheet":[{"version","date","items"}], ...}, newest first
CL = json.load(open('changelog.json')) if os.path.exists('changelog.json') else {}
for k, ver in (('sheet', a.sheet_version), ('dm', a.dm_version), ('launcher', a.launcher_version)):
    items = getattr(a, k + '_log')
    if items:
        CL[k] = [e for e in CL.get(k, []) if e['version'] != ver]
        CL[k].insert(0, {'version': ver, 'date': datetime.date.today().isoformat(), 'items': items})
        CL[k].sort(key=lambda e: [int(x) for x in e['version'].split('.')], reverse=True)
json.dump(CL, open('changelog.json', 'w'), indent=2)
APPS = {
 'sheet': ('Tirium Character Sheet', a.sheet_version, a.sheet_notes, 'TIRIUM Character Sheet.exe', 'TIRIUM Character Sheet-Mac.zip'),
 'dm': ('Tirium DM Dashboard', a.dm_version, a.dm_notes, 'TIRIUM_DM_Dashboard.exe', 'Tirium DM Dashboard-Mac.zip'),
 'launcher': ('TIRIUM Launcher', a.launcher_version, a.launcher_notes, 'TIRIUM.exe', 'TIRIUM-Mac.zip'),
}
def put(src, osdir, name):
    data = open(src, 'rb').read(); h = hashlib.sha256(data).hexdigest()
    d = os.path.join('dist', osdir); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f == name or f.startswith(name + '.part'): os.remove(os.path.join(d, f))
    rel = 'dist/%s/%s' % (osdir, name)
    if len(data) <= NOSPLIT:
        open(os.path.join(d, name), 'wb').write(data); return {'path': rel, 'sha256': h, 'size': len(data)}
    parts = []
    for i in range(0, len(data), PART):
        pn = '%s.part%d' % (name, i // PART + 1); open(os.path.join(d, pn), 'wb').write(data[i:i + PART]); parts.append('dist/%s/%s' % (osdir, pn))
    return {'path': rel, 'parts': parts, 'sha256': h, 'size': len(data)}
man = {'updated': datetime.date.today().isoformat(), 'apps': {}}
old = json.load(open('manifest.json')) if os.path.exists('manifest.json') else {'apps': {}}
for k, (nm, ver, notes, w, m) in APPS.items():
    e = {'name': nm, 'version': ver, 'notes': notes, 'changelog': CL.get(k, [])}
    ws, ms = os.path.join(a.src, w), os.path.join(a.src, m)
    if os.path.exists(ws): e['windows'] = put(ws, 'windows', w)
    elif k in old['apps'] and 'windows' in old['apps'][k]: e['windows'] = old['apps'][k]['windows']
    if os.path.exists(ms): e['mac'] = put(ms, 'mac', m)
    elif k in old['apps'] and 'mac' in old['apps'][k]: e['mac'] = old['apps'][k]['mac']
    man['apps'][k] = e
json.dump(man, open('manifest.json', 'w'), indent=2); print(json.dumps(man, indent=2))
