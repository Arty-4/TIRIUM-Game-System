"""Ambience for the shipped apps: every amb_*.js recording re-encoded small (mono) into amb/<pack>.js, which tools/board.py puts into both pages.
Run again after changing an amb_*.js file. Needs ffmpeg."""
import re,os,glob,json,base64,subprocess,concurrent.futures as F
CB=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/dm-workstation/ideas/combat-board'; P={}
L=re.search(r"const PK=\[(.*?)\],packOf",open(CB+'/life.js',encoding='utf8').read()).group(1); PK=re.findall(r"\['(\w+)',/(.*?)/\](?:,|$)",L); pack=lambda n:next(k for k,r in PK if re.search(r,n))  # the same table life.js uses
for f in sorted(glob.glob(CB+'/amb_*.js')):
    t=open(f,encoding='utf8').read(); d=json.JSONDecoder()
    for m in re.finditer(r"LIFE\.got\('(\w+)',\s*",t): 
        for n,b in d.raw_decode(t,m.end())[0].items(): P.setdefault(pack(n),{})[n]=b
def enc(a):
    k,n,b=a; b=base64.b64decode(b); r,h='32k','24000'
    # -write_xing keeps the exact length, so loops stay clean
    o=subprocess.run(['ffmpeg','-v','error','-i','pipe:0','-ac','1','-ar',h,'-b:a',r,'-map_metadata','-1','-f','mp3','pipe:1'],input=b,capture_output=True).stdout
    return k,n,base64.b64encode(o if o and len(o)<len(b) else b).decode()
os.makedirs(CB+'/amb',exist_ok=True); O={}
with F.ThreadPoolExecutor(8) as x:
    for k,n,b in x.map(enc,[(k,n,b) for k,d in P.items() for n,b in d.items()]): O.setdefault(k,{})[n]=b
for k,d in O.items():
    s="LIFE.got('%s',%s);"%(k,json.dumps(d,separators=(',',':'))); open(CB+'/amb/%s.js'%k,'w').write(s); print(k,len(d),round(sum(map(len,P[k].values()))/1e6,1),'->',round(len(s)/1e6,1),'MB')
