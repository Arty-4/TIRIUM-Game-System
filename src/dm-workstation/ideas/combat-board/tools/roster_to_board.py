import json,re,base64,io
from PIL import Image
D=json.load(open('/tmp/ops2.json')); src=open('/home/claude/cb/ops.js').read()
i=src.index('const OPIMG=['); j=src.index('];',i); IM=json.loads(src[i+len('const OPIMG='):j+1]); k=src.index('const OPS='); e=src.index('\n',k); OPS=json.loads(src[k+len('const OPS='):e].rstrip().rstrip(';')); OPS=OPS[:4]
def im(u):
    if not u.startswith('data:'): return -1
    if u in IM: return IM.index(u)
    if len(u)>24000:
        p=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA'); p.thumbnail((220,110)); b=io.BytesIO(); p.save(b,'WEBP',quality=82); u='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
        if u in IM: return IM.index(u)
    IM.append(u); return len(IM)-1
def bon(f):
    out=[]
    for b in['Contact','Close','Near','Far','Extreme']:
        m=re.match(r'1d20(?: ([+-]) (\d+))?',f[b][0]); out.append((int(m.group(2))*(1 if m.group(1)=='+' else -1)) if m and m.group(2) else 0)
    return out
for s in D:
    guns=[]
    for pre in('pri','sec'):
        mods=s[pre+'Mods']; rail=mods.get('rail') or ''
        am=s[pre+'AmmoType'].split('\n')[0]; am=re.sub(r'^[^A-Za-z.\d]*','',am); 
        guns.append(dict(id=s['_c'][pre],name=s[pre+'Name'],dmg=s[pre+'Damage'],range=s[pre+'Range'],rate=s[pre+'Firerate'],ammo=am,cur=s[pre+'AmmoCur'],max=s[pre+'AmmoMax'],cal=s[pre+'Caliber'],ref=s['_fire'][pre]['ref'],bon=bon(s['_fire'][pre]),img=im(s['_wimg'][pre]),sup='x_su' in (mods.get('muzzle') or '') or mods.get('muzzle')=='suppressor',lite=bool(re.match(r'x_li|x_co|light|combo',rail)),mods={a:v for a,v in mods.items() if v}))
    r=s['priMods'].get('rail') or ''; laser='ir' if r.startswith('x_ir') or r=='irlaser' else 'green' if r.startswith('x_la') else 'red' if r.startswith('x_co') else ''
    rig=[]
    for t in s['_grids']:
        n=t['name'].strip()
        if n.startswith('+') or n=='POCKETS' or not any(q['items'] for q in t['grids']): continue
        gr=[]
        for q in t['grids']:
            it=[]
            for x in q['items']:
                c=[c for c in x['cls'].split() if c.startswith('gt-')]; tt=x['title']; o=dict(x=x['x'],y=x['y'],w=x['w'],h=x['h'],img=im(x['img']),c=c[0] if c else 'gt-g')
                m=re.match(r'(.+?) magazine, (\d+)/(\d+)',tt)
                if m: o.update(k='m',cal=m.group(1),cur=int(m.group(2)),max=int(m.group(3)),badge=im(x['badge']),name=m.group(1)+' magazine')
                else:
                    m=re.match(r'(.+?) ×([\d,]+)',tt); o.update(k='s',name=m.group(1) if m else tt.split('.')[0],n=int(m.group(2).replace(',','')) if m else 1)
                it.append(o)
            gr.append(dict(cols=q['cols'],rows=q['rows'],items=it))
        rig.append(dict(name=n,front=t['front'],img=im(t['img']),grids=gr))
    u=s['portraitDataUrl']; port=''
    if u:
        p=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); w,h=p.size; c=int(w*.47); p=p.crop(((w-c)//2,int(h*.012),(w-c)//2+c,int(h*.012)+c)).resize((160,160)); b=io.BytesIO(); p.save(b,'WEBP',quality=84); port='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
    sk=s['skills']; A={}
    for x in sk:
        if x['kind']!='special': A[x['type']]=A.get(x['type'],0)+int(x['bonus'])
    # the attack bonuses that hold for every shot are in the sheet's own numbers already
    skip=('all_atk','atk_','cqb_atk','long_atk','recoil_mit','semi_rof')
    ev=s['evasion']+A.get('evasion',0)
    OPS.append(dict(call=s['callsignTitle'].title(),tag=s['callsignTag'],name=s['name'],theme=s['theme'],role=s['_role'],lvl=s['level'],vit=s['totalVitality'],eva=ev,body=s['baseArmor'],helm=s['helmetArmor'],str=s['str'],dex=s['dex'],con=s['con'],int=s['int'],wis=s['wis'],cha=s['cha'],laser=laser,nv=s['helmetMods'].get('nvg') or '',guns=guns,rig=rig,port=port,sa=[x['name'] for x in sk if x['kind']=='special'],tr=[[x['type'],int(x['bonus']),x['name']] for x in sk if x['kind']!='special' and x['type']!='evasion' and not x['type'].startswith(skip)],pr=s['profRanks'],sk={a:v for a,v in s['skillRanks'].items() if v and a!='_pd'},carrier=s['armorCarrierName'],helmet=s['helmetName']))
for o,c,m,p in zip(OPS[:4],[0,0,1,0],[0,1,0,0],['rifles','smg','heavy','shotguns']): o['con']=c; o['lvl']=1; o['medic']=m; o['pr']={p:2}
for o in OPS[4:]: o['medic']=1 if o['role']=='Medic' else 0
open('/home/claude/cb/ops.js','w').write("/* test operators, all made in the character sheet's own creation wizard and levelled in its level-up window. The weapon and item pictures are the sheet's */\nconst OPIMG="+json.dumps(IM)+";\nconst OPS="+json.dumps(OPS,ensure_ascii=False)+";\n")
for o in OPS: print(o['call'],o['lvl'],o['role'],'vit',o['vit'],'ev',o['eva'],'arm',o['body'],o['helm'],o['laser'],o['nv'],[(g['name'],g['ammo'],g['bon'],g['ref']) for g in o['guns']],[x['name'] for t in o['rig'] for q in t['grids'] for x in q['items'] if x['k']=='s'],len(o.get('port','')))
import os; print(os.path.getsize('/home/claude/cb/ops.js')//1024,'KB',len(IM))
