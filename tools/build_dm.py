#!/usr/bin/env python3
"""Builds the DM Dashboard for Windows and Mac from source. Run from the repo root:
  python3 tools/build_dm.py <out folder>
Steps: join src/dm parts -> src/dm-workstation/patch.py (desktop) -> src/dm-workstation/dual.py (legacy and desktop in one page) -> Windows exe (needs Go) -> Mac zip.
The Mac zip reuses the shipped app and swaps only the page inside it. If src/mac changes, rebuild the Mac app with src/mac/build.sh instead.
Leaves <out>/page/dm.html (for testing), <out>/TIRIUM_DM_Dashboard.exe and <out>/Tirium DM Dashboard-Mac.zip, ready for tools/pack.py."""
import sys,os,glob,shutil,subprocess,zipfile,io,re
if len(sys.argv)<2: sys.exit(__doc__)
out=os.path.abspath(sys.argv[1]); root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
num=lambda f:int(f.rsplit('part',1)[1]); parts=lambda p:b''.join(open(f,'rb').read() for f in sorted(glob.glob(glob.escape(p)+'.part*'),key=num)) or open(p,'rb').read()
os.makedirs(out+'/page',exist_ok=True); base,page=out+'/page/base.html',out+'/page/dm.html'
open(base,'wb').write(parts('src/dm/Tirium DM Dashboard.html'))
subprocess.check_call([sys.executable,'src/dm-workstation/patch.py',base,out+'/page/desktop.html','src/dm-workstation'])
sys.path.insert(0,root+'/tools'); import board; d=open(out+'/page/desktop.html',encoding='utf8',newline='').read(); open(out+'/page/desktop.html','w',encoding='utf8',newline='').write(board.dash(d))
subprocess.check_call([sys.executable,'src/dm-workstation/dual.py',base,out+'/page/desktop.html',page])
exe=out+'/TIRIUM_DM_Dashboard.exe'; tmp=out+'/page/exe'; shutil.rmtree(tmp,ignore_errors=True); shutil.copytree('src/dm-exe',tmp); shutil.copy(page,tmp+'/dm.html')
subprocess.check_call(['go','build','-trimpath','-ldflags','-s -w -H windowsgui','-o',exe,'.'],cwd=tmp,env=dict(os.environ,GOOS='windows',GOARCH='amd64',CGO_ENABLED='0',GOFLAGS='-mod=mod',GOPROXY='direct',GOSUMDB='off')); shutil.rmtree(tmp)
old=zipfile.ZipFile(io.BytesIO(parts('dist/mac/Tirium DM Dashboard-Mac.zip'))); z=out+'/Tirium DM Dashboard-Mac.zip'; n=0
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as f:
    for i in old.infolist():
        d=old.read(i)
        if i.filename.endswith('/Resources/dm.html'): d=open(page,'rb').read(); n+=1
        f.writestr(i,d)
assert n==1,'dm.html not found in the shipped Mac app'
print('ready:',exe,'and',z)
