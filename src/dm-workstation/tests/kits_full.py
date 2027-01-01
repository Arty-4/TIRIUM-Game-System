# medical kits from traders, parcels, gifts and the loot menu arrive full, and kits that came with one point are filled up once. usage: kits_full.py <sheet.html>
import sys,os,tempfile
from playwright.sync_api import sync_playwright
s=open(sys.argv[1],'rb').read(); k=b'const CBX = (function () {'; f=tempfile.mktemp(suffix='.html'); open(f,'wb').write(s.replace(k,b'window.__E=c=>eval(c);\n'+k)); bad=0; er=[]
def must(n,v,w):
    global bad
    print(n,v,'' if v==w else 'WRONG, wanted %s'%(w,)); bad|=v!=w
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(); g.on('pageerror',lambda e:er.append(str(e)[:300])); g.route(lambda u:u.startswith('http'),lambda r:r.abort()); g.goto('file://'+f,wait_until='domcontentloaded',timeout=120000); g.wait_for_timeout(2500)
    E=lambda c:g.evaluate('c=>__E(c)',c)
    must('bought',E("""(()=>{const o={};for(const n of Object.keys(MEDHP_BY).concat(Object.keys(SURG_BY))){const a=state.stash.length;lootAddAll({items:[{c:'supplies',n,q:1}]},[true],'stash');o[n]=state.stash.slice(a).map(x=>x.data.n).join()}return o})()"""),
      {'AI-2 Medical Kit':'100','CAR First Aid Kit':'220','CMS Kit':'240','IFAK Medkit':'300','Salewa First Aid Kit':'400','AFAK Tactical Medkit':'400','Corpsman Trauma Bag':'1200','Grizzly First Aid Kit':'2000','CMS Surgical Kit':'3','Surv12 Field Surgical Kit':'6'})
    print('everything medical for one',E("""(()=>{const o=[];SUPPLY_PRESETS.filter(r=>/med|stim/.test(r[0])).forEach(r=>{const a=state.stash.length;lootAddAll({items:[{c:'supplies',n:r[1],q:1}]},[true],'stash');o.push(r[1]+' '+(state.stash[a]?state.stash[a].data.n:'NONE'))});return o.join(', ')})()"""))
    must('two are two',E("(()=>{const a=state.stash.length;lootAddAll({items:[{c:'supplies',n:'Grizzly First Aid Kit',q:2},{c:'supplies',n:'Bandage',q:3}]},[true,true],'stash');return state.stash.slice(a).map(x=>x.qty+'x'+x.data.n)})()"),['1x2000','1x2000','1x3'])
    must('a used one from a player stays used',E("(()=>{const a=state.stash.length;lootAddAll({items:[{c:'custom',kind:'med',n:'Grizzly First Aid Kit',q:350}]},[true],'stash');return state.stash[a].data.n})()"),350)
    must('into the pack',E("(()=>{state.packMain={item:'',contents:'',mags:[],supplies:[]};lootAddAll({items:[{c:'supplies',n:'IFAK Medkit',q:1}]},[true],'pack');const all=[].concat(state.packMain.supplies||[],...(state.packItems||[]).map(g=>g.supplies||[]));const x=all.find(q=>q.name==='IFAK Medkit')||state.stash.slice(-1)[0];return x.current||x.data.n})()"),300)
    must('repair',E("(()=>{state.stash=[{name:'Grizzly First Aid Kit',kind:'supply',qty:1,data:{kind:'med',n:1}},{name:'Bandage',kind:'supply',qty:1,data:{kind:'med',n:1}},{name:'Salewa First Aid Kit',kind:'supply',qty:1,data:{kind:'med',n:120}}];state.packMain={supplies:[{id:'a',kind:'med',name:'Grizzly First Aid Kit',current:1,max:1},{id:'b',kind:'med',name:'CMS Surgical Kit',current:1,max:3}]};state.kitFix=0;__kitRepair();return state.stash.map(x=>x.data.n).concat(state.packMain.supplies.map(x=>x.current+'/'+x.max))})()"),[2000,1,120,'2000/2000','1/3'])
    must('only once',E("(()=>{state.stash[0].data.n=5;__kitRepair();return state.stash[0].data.n})()"),5)
    must('two in the pack stay two',E("(()=>{state.stash=[];state.packName='Assault Pack';state.packCols=6;state.packRows=8;state.packSlots=8;state.packItems=[];state.packMain={item:'',contents:'',mags:[],supplies:[]};lootAddAll({items:[{c:'supplies',n:'IFAK Medkit',q:2},{c:'supplies',n:'Bandage',q:2},{c:'supplies',n:'Bandage',q:2}]},[true,true,true],'pack');const a=[].concat(state.packMain.supplies,...(state.packItems||[]).map(g=>(g&&g.supplies)||[])),f=n=>a.filter(x=>x.name===n).map(x=>x.current).concat(state.stash.filter(x=>x.name===n).map(x=>x.data.n));return[f('IFAK Medkit'),f('Bandage').reduce((a,b)=>a+b,0),a.length]})()"),[[300,300],4,3])
    must('run together: apart again',E("(()=>{state.stash=[{name:'Grizzly First Aid Kit',kind:'supply',qty:1,data:{kind:'med',n:3000}}];state.packMain={supplies:[{id:'a',kind:'med',name:'Grizzly First Aid Kit',current:4500,max:4500}]};state.kitFix=0;__kitRepair();return[state.stash.map(x=>x.data.n),state.packMain.supplies.map(x=>x.current)]})()"),[[2000,1000,2000,500],[2000]])
    must('errors',er,[]); b.close()
os.remove(f); sys.exit(1 if bad else 0)
