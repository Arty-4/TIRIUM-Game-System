#!/usr/bin/env python3
"""Builds the Character Sheet for Windows and Mac, and the launcher's pages (they carry the player handbook).
  python3 tools/build_sheet.py <out folder> [new launcher-ui version]
Joins src/sheet parts -> Windows exe (needs Go) and Mac zip (the shipped app with only its page swapped). Then use tools/pack.py.
The sheet page holds a few bytes that are not valid UTF-8: read and write it with errors='surrogateescape'.
The full handbook lives in three places that must match: the sheet page (__hb_src), src/handbook, and src/launcher/handbook.html (player part only)."""
import sys,os,glob,shutil,subprocess,zipfile,io,json
if len(sys.argv)<2: sys.exit(__doc__)
out=os.path.abspath(sys.argv[1]); root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root); os.makedirs(out,exist_ok=True)
num=lambda f:int(f.rsplit('part',1)[1]); parts=lambda p:b''.join(open(f,'rb').read() for f in sorted(glob.glob(glob.escape(p)+'.part*'),key=num)) or open(p,'rb').read()
page=parts('src/sheet/TIRIUM Character Sheet.html'); sys.path.insert(0,root+'/tools'); import board; page=board.sheet(page.decode('utf8','surrogateescape')).encode('utf8','surrogateescape'); open(out+'/sheet.html','wb').write(page); tmp=out+'/sheetexe'; shutil.rmtree(tmp,ignore_errors=True); shutil.copytree('src/sheet-exe',tmp); open(tmp+'/sheet.html','wb').write(page.rstrip(b' '))
subprocess.check_call(['go','build','-ldflags','-H=windowsgui','-o',out+'/TIRIUM Character Sheet.exe','.'],cwd=tmp,env=dict(os.environ,GOOS='windows',GOARCH='amd64',CGO_ENABLED='0',GOFLAGS='-mod=mod',GOPROXY='direct',GOSUMDB='off')); shutil.rmtree(tmp)
def swap(old,new,rep):
    z=zipfile.ZipFile(io.BytesIO(old)); n=0
    with zipfile.ZipFile(new,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as f:
        for i in z.infolist():
            d=z.read(i)
            for k,v in rep.items():
                if i.filename.endswith(k): d=v; n+=1
            f.writestr(i,d)
    assert n==len(rep),(n,list(rep))
swap(parts('dist/mac/TIRIUM Character Sheet-Mac.zip'),out+'/TIRIUM Character Sheet-Mac.zip',{'/Resources/sheet.html':page})
if len(sys.argv)>2:
    swap(open('dist/windows/launcher-ui.zip','rb').read(),out+'/launcher-ui.zip',{'handbook.html':open('src/launcher/handbook.html','rb').read(),'shell.json':json.dumps({'version':sys.argv[2],'api':2}).encode()})
print('ready in',out)
