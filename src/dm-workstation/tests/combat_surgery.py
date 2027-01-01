# a surgical kit brings a teammate's blacked-out limb back in one use: 10%, the wounds it had before stay, and it arrives on that player's sheet. usage: combat_surgery.py <build folder> [place]
import sys,os,json,glob,time,subprocess,shutil,tempfile,re
from playwright.sync_api import sync_playwright
rel=os.path.abspath(sys.argv[1]); lay=sys.argv[2] if len(sys.argv)>2 else 'office'; turns=int(sys.argv[3]) if len(sys.argv)>3 else 4; here=os.path.dirname(os.path.abspath(__file__)); T=tempfile.mkdtemp()
os.environ['TIRIUM_HOME']=T+'/home'; os.environ['no_proxy']='127.0.0.1,localhost'; os.makedirs(T+'/home/assets'); os.makedirs(T+'/hubtest')
for f in glob.glob(here+'/hub/*')+[here+'/../../dm-exe/'+n+'.go' for n in('assets','dmfind_sheet','dmnet','dmxfer','hard')]: shutil.copy(f,T+'/hubtest/')
subprocess.check_call(['go','build','-o','hub','.'],cwd=T+'/hubtest',env=dict(os.environ,CGO_ENABLED='0',GOFLAGS='-mod=mod'))
s=open(rel+'/sheet.html','rb').read(); k=b'const CBX = (function () {'; assert s.count(k)==1; open(T+'/sheet.html','wb').write(s.replace(k,b'window.__E=c=>eval(c);\n'+k))
hub=subprocess.Popen([T+'/hubtest/hub',rel+'/page/dm.html',rel+'/page/dm.html'],stdout=subprocess.DEVNULL); time.sleep(1.5)
R=json.load(open(glob.glob(here+'/../ideas/combat-board/Roster*.json')[0]))['tiriumLibrary']; er=[]
def log(n): return lambda e:er.append(n+': '+(getattr(e,'stack',None) or str(e))[:350])
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required','--no-proxy-server','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows'])
    def page(n,u,**kw):
        c=b.new_context(viewport=kw.get('v',{'width':1500,'height':900}))
        if n.startswith('sheet'): c.add_init_script("window.__win=()=>{};window.__getRect=()=>Promise.resolve('0,0,1,1');window.__setRect=()=>{};"+open(here+'/../../sheet-exe/titlebar.js').read())  # the Windows app adds this to every page AND every frame
        g=c.new_page(); g.on('pageerror',log(n)); g.on('console',lambda m:er.append(n+' C '+m.text[:300]) if m.type=='error' and 'ERR_' not in m.text and '404' not in m.text and 'CORS' not in m.text else None); g.route(lambda u:u.startswith('https://'),lambda r:r.abort()); g.goto(u,wait_until='domcontentloaded',timeout=120000); return g
    dm=page('dm','file://'+os.path.abspath(rel+'/page/dm.html'))  # as a file, like the Windows app: there the board is sealed off from the Dashboard; dm.wait_for_timeout(2500); dm.keyboard.press('x'); dm.wait_for_timeout(2500)
    SH=[]
    for i in(2,5):
        g=page('sheet%d'%i,'file://'+T+'/sheet.html'); g.wait_for_timeout(2500); g.evaluate("d=>{window.__d=d}",R[i]['data']); g.evaluate("c=>__E(c)","(()=>{switchCharacter(libAddRaw(window.__d));const c=mgCfg();c.addr='http://127.0.0.1:47300';c.auto=0;mgSetCfg(c);MG.net='ok'})();0"); g.wait_for_timeout(600); SH.append(g)
    E=lambda g,c:g.evaluate('c=>__E(c)',c); dm.wait_for_timeout(5000)
    print('connected',dm.evaluate("MG.peers.map(p=>p.name+' '+mgOnline(p))"),[E(g,"MG.net") for g in SH])
    if '--own' in sys.argv: dm.evaluate("WK.open('gen')"); dm.wait_for_timeout(500); dm.click('#modal [data-act=dogen]'); dm.wait_for_timeout(700)
    dm.evaluate("WK.open('board')"); 
    for _ in range(40):
        dm.wait_for_timeout(500)
        if dm.evaluate("WK.FN.board.chars.size")>1: break
    if '--npc' in sys.argv:
        for i in(9,3): json.dump(R[i]['data'],open(T+'/npc%d.json'%i,'w'))
        open(T+'/bad.json','w').write('{"a":1}'); dm.wait_for_timeout(1500); dm.click('[data-w=board] [data-k=more]'); dm.click('[data-w=board] [data-m=npc]')
        with dm.expect_file_chooser() as fc: dm.click('#cb-npcs [data-n=add]')
        fc.value.set_files([T+'/npc9.json',T+'/npc3.json',T+'/bad.json']); dm.wait_for_timeout(2500); print('imported',dm.evaluate("S.boardNpcs.map(n=>n.op.call+' '+n.on)"),dm.evaluate("document.querySelector('[data-w=board] span').textContent")); dm.locator('#cb-npcs [data-n=foe]').nth(1).click(); dm.wait_for_timeout(900); dm.screenshot(path='/tmp/cb_npc.png'); dm.click('#cb-npcs [data-n=x]')
    dm.wait_for_timeout(1500); H=[f for f in dm.frames if f.url.startswith('blob:')][-1]; print('characters',H.evaluate("()=>U.filter(isPl).map(u=>[u.name,u.g&&u.g.name,u.g&&u.g.w.cls,u.g&&u.g.bon.join('/'),'ev '+u.ev,'vit '+u.max,u.rig.length+' pouches',PL.items(u).length+' items',u.sa.join(','),JSON.stringify(u.sol.meds)])"))
    H.evaluate("(l)=>{S.lay=l;S.site=BOARD.GEN.PLACE[l]?Object.assign({},BOARD.GEN.PLACE[l]):null;S.seed=7;S.en=4;newFight()}",lay); dm.wait_for_timeout(800); dm.screenshot(path='/tmp/cb_setup.png')
    if '--own' in sys.argv: H.evaluate("()=>document.querySelector('[data-own]').click()"); dm.wait_for_timeout(600); print('own squad',H.evaluate("()=>U.filter(u=>u.side==='e').map(u=>u.name+' '+u.role+' '+(u.g&&u.g.name))")); dm.screenshot(path='/tmp/cb_setup.png')
    H.evaluate("()=>$('#play').click()"); dm.wait_for_timeout(2500); H.evaluate("()=>INI.click('go')")
    F=[]
    for g in SH:
        for _ in range(40):
            g.wait_for_timeout(300); q=[f for f in g.frames if f.url.startswith('blob:')]
            if q and q[-1].evaluate("()=>typeof NET!=='undefined'&&NET.on"): break
        F.append(q[-1])
    print('boards open',[f.evaluate("()=>[NET.on,S.sel&&S.sel.name,U.length]") for f in F]); ids=[f.evaluate("()=>S.sel.id") for f in F]
    ids=[f.evaluate('()=>S.sel.id') for f in F]
    g,f=SH[0],F[0]; a,b=json.dumps(ids[0]),json.dumps(ids[1])
    print(H.evaluate("""([a,b])=>{const u=byId(a),p=byId(b);U.forEach(q=>{if(q.side==='e'){q.act=0;q.mv=0;q.rx=1;q.sup=1;q.zone=null}});for(const[i,j]of[[1,0],[0,1],[-1,0],[0,-1]])if(B.in(u.x+i,u.y+j)&&!B.at(u.x+i,u.y+j)&&!WRECK.edge(WRECK.between([u.x,u.y],[u.x+i,u.y+j]))){p.x=u.x+i;p.y=u.y+j;break}S.now=u;u.act=2;u.mf=0;S.busy=false;
      const L=p.sol.st.limbs[10];L.inj='Comminuted Fracture\\nLight Bleeding';LINK.T.withSt(p.sol.st,()=>{});const it=u.rig.flatMap(t=>t.grids).find(q=>q.items.length).items;const src=PL.items(u).find(x=>x.k==='s')||PL.items(u)[0];window.SRC=src;src.k='s';src.name='Surv12 Field Surgical Kit';src.n=6;src.max=6;return[L.cur,L.max,L.inj]}""",[ids[0],ids[1]]))
    # the leg takes enough to black out, through the game's own damage rules
    print('blacked out',H.evaluate("""b=>{const p=byId(b),s=p.sol.st,L=s.limbs[10];for(let n=0;n<400&&L.cur>0;n++){s.z3_dmgInput=0;L.cur=0;const T=LINK.T;T.blackOut(s,10)}LINK.show(p);vis();ui();return[L.cur,L.inj,p.hp,p.rep.out]}""",ids[1])); g.wait_for_timeout(1500)
    print('on the patient\'s sheet',E(SH[1],"JSON.stringify([state.limbs[10].cur,state.limbs[10].inj])"))
    f.evaluate("b=>{PL.close();ui()}",ids[1]); f.evaluate("b=>{const d={insp:b};press(d,{})}",ids[1]); g.wait_for_timeout(700)
    print('window',f.evaluate("()=>$('#medw').hidden?'closed':$('#medw').innerText.replace(/\\s+/g,' ').slice(0,420)")); g.screenshot(path='/tmp/cb_surg.png')
    f.evaluate("()=>{const k=[...document.querySelectorAll('#medw [data-kit]')].find(x=>/Surv12/.test(x.textContent));k&&k.click()}"); g.wait_for_timeout(400); g.screenshot(path='/tmp/cb_surg.png')
    f.locator('#medw [data-kdo]').first.click(); g.wait_for_timeout(2500)
    print('after',H.evaluate("b=>{const L=byId(b).sol.st.limbs[10];return[L.cur,L.max,L.inj,SRC.n]}",ids[1]),'actions',H.evaluate("a=>byId(a).act",ids[0]),'patient\'s sheet',E(SH[1],"JSON.stringify([state.limbs[10].cur,state.limbs[10].inj])"))
    # every other medical item: painkillers, a tourniquet, blood, a stim, something without numbers
    for nm,prep in(('Painkillers',"s.e13_pain='Severe Pain'"),('Tourniquet (CAT)',"s.limbs[8].inj='Arterial Bleed';s.limbs[8].stages={}"),('Whole Blood Bag',"s.g15_circulation='Blood Loss'"),('Combat Stim',"s.limbs[11].cur=20"),('Antibiotics',"0")):
        print(nm,H.evaluate("([a,b,nm])=>{const u=byId(a),p=byId(b),s=p.sol.st;%s;if(!SRC)0;SRC.name=nm;SRC.n=4;SRC.max=4;u.sol.meds={};LINK.T.MEDS.forEach(m=>u.sol.meds[m.k]=0);const k=PL.MEDOF(nm);if(k)u.sol.meds[k]=4;LINK.show(p);u.act=2;S.busy=false;ui();return[s.e13_pain,s.g15_circulation,s.limbs[8].inj,s.limbs[11].cur]}"%prep,[ids[0],ids[1],nm])); g.wait_for_timeout(1000)
        print('   item card',f.evaluate("nm=>{const x=PL.items(S.sel).find(x=>x.name===nm);const d=x&&PL.does(S.sel,x.id);return d&&[d.b.textContent,d.p]}",nm)); f.evaluate("b=>{if($('#medw').hidden)press({insp:b},{})}",ids[1]); g.wait_for_timeout(500)
        L=f.locator('#medw [data-kx]:not([disabled]),#medw [data-kone]:not([disabled])'); print('   buttons',L.all_inner_texts()); L.first.click(); g.wait_for_timeout(1900)
        print('   after',H.evaluate("b=>{const s=byId(b).sol.st;return[s.e13_pain,s.g15_circulation,s.limbs[8].stages,s.limbs[11].cur,'left '+SRC.n]}",ids[1]),'their sheet',E(SH[1],"JSON.stringify([state.e13_pain,state.g15_circulation,state.limbs[11].cur])"))
    g.screenshot(path='/tmp/cb_surg.png')
    # a medic: everything on one limb for one action, with surgery, bleeding, fracture and HP; whole-body items free, also without actions
    print('medic',H.evaluate("([a,b])=>{const u=byId(a),p=byId(b),s=p.sol.st,I=PL.items(u).filter(x=>x!==SRC);SRC.name='Surv12 Field Surgical Kit';SRC.n=10;SRC.max=10;const k=I.find(x=>x.k==='s')||I[0];k.k='s';k.name='Grizzly First Aid Kit';k.n=k.max=2000;window.KK=k;const q=I.find(x=>x!==k);q.k='s';q.name='Painkillers';q.n=5;u.sol.meds.tq=0;u.sol.meds.txa=2;q.max=5;const t=I.find(x=>x!==k&&x!==q);t.k='s';t.name='TXA + Saline IV';t.n=t.max=2;s.limbs[10].inj='Comminuted Fracture\\nArterial Bleed\\nDisabled';s.limbs[10].cur=0;s.limbs[10].stages={};s.g15_circulation='Blood Loss';s.e13_pain='Severe Pain';LINK.show(p);u.act=1;u.mf=0;S.busy=false;ui();return[KIT.medic(u),KIT.medic(p),u.role]}",[ids[0],ids[1]])); g.wait_for_timeout(1000)
    f.evaluate("b=>{if($('#medw').hidden)press({insp:b},{})}",ids[1]); g.wait_for_timeout(500); g.screenshot(path='/tmp/cb_surg.png'); ST="b=>{const s=byId(b).sol.st,L=s.limbs[10];return[L.cur,L.max,L.inj,s.g15_circulation,s.e13_pain,'kit '+KK.n,'surgical '+SRC.n,'actions '+S.now.act]}"
    f.click('#medw [data-klimb="10"]'); g.wait_for_timeout(2200); print('   limb',H.evaluate(ST,ids[1]),f.evaluate("()=>$('#medw .note').textContent"))
    for _ in range(3):
        L=f.locator('#medw [data-kx]:not([disabled]),#medw [data-kone]:not([disabled])'); n=L.all_inner_texts(); print('   free',n)
        if not n: break
        L.first.click(); g.wait_for_timeout(1900); print('   after',H.evaluate(ST,ids[1]))
    # the DM's switch, and a fight saved before the rule
    MB="()=>[...document.querySelectorAll('#bar [data-medic]')].map(b=>b.textContent)"
    H.evaluate("b=>{S.view='dm';const p=byId(b);S.sel=p;S.ctl=null;S.mode='move';S.busy=false;ui()}",ids[1]); dm.wait_for_timeout(500); print('dm switch',H.evaluate(MB),H.evaluate("b=>KIT.medic(byId(b))",ids[1])); dm.screenshot(path='/tmp/cb_dmmed.png')
    H.click('#bar [data-medic]'); g.wait_for_timeout(1200); print('   pressed',H.evaluate(MB),'on the player\'s screen',F[1].evaluate("()=>KIT.medic(S.sel)"),'kept',H.evaluate("()=>localStorage.getItem('cb_medics')"))
    print('   next fight',H.evaluate("b=>{const o=OPS[byId(b).op];return PL.isMedic(o)}",ids[1])); H.evaluate("b=>PL.setMedic(byId(b),false)",ids[1])
    print('old fight',H.evaluate("a=>{const u=byId(a);u.sol.med=false;u.sol.label='';const w=KIT.medic(u);PL.remed(u);return[w,KIT.medic(u)]}",ids[0]))
    # the same on the sheet itself, outside a fight
    print('sheet rule',E(SH[1],"(()=>{const L=state.limbs[11];L.cur=0;L.inj='Comminuted Fracture\\nDisabled\\nCrippled';L.stages={Disabled:'Stabilized'};const p=getProceduresForInjury(11,'Disabled',true).map(x=>x.action);executeLimbMedicalProcedure(11,'Disabled',p[0]);return JSON.stringify([p,L.cur,L.max,L.inj,L.stages])})()"))
    print('errors',er)
finally: hub.kill(); shutil.rmtree(T,ignore_errors=True)
