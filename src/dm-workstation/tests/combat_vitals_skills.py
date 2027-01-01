# medical skills inside the vitals menu: automatic ones on single items, buttons on the limb, what was used, and the DM's folding bar. usage: combat_vitals_skills.py <build folder>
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
    g,f=SH[0],F[0]; ids=[x.evaluate('()=>S.sel.id') for x in F]
    SK=json.dumps(sys.argv[2].split(',') if len(sys.argv)>2 and ',' in sys.argv[2] else ['Combat Lifesaver','Field Surgery','Limb Saver','Tourniquet Drill','Hemostatic Pack','Splint & Go','Pain Management','Triage Station','Steady Hands','Wound Control','Wound Packing',"Doctor's Orders",'Field Diagnosis'])
    print(H.evaluate("""([a,b,SK])=>{const u=byId(a),p=byId(b);U.forEach(q=>{if(q.side==='e'){q.act=0;q.mv=0;q.rx=1;q.sup=1;q.zone=null}});for(const[i,j]of[[1,0],[0,1],[-1,0],[0,-1]])if(B.in(u.x+i,u.y+j)&&!B.at(u.x+i,u.y+j)&&!WRECK.edge(WRECK.between([u.x,u.y],[u.x+i,u.y+j]))){p.x=u.x+i;p.y=u.y+j;break}S.now=u;u.act=2;u.mf=0;S.busy=false;u.sa=JSON.parse(SK);u.sau={};
      const I=PL.items(u);window.SRC=I.find(x=>x.k==='s')||I[0];SRC.k='s';SRC.name='Surv12 Field Surgical Kit';SRC.n=10;SRC.max=10;u.sol.meds={tq:2,gauze:1,splint:2,dress:3,npa:1};const s=p.sol.st,w=(r,c,i)=>{s.limbs[r].cur=c;s.limbs[r].inj=i;s.limbs[r].stages={}};w(10,30,'Arterial Bleed');w(11,25,'Simple Fracture');w(8,0,'Light Bleeding\\nDisabled');w(7,40,'Heavy Bleeding');s.e13_pain='Severe Pain';LINK.show(p);vis();ui();return[u.name,p.name]}""",ids+[SK])); g.wait_for_timeout(1500)
    ST="([a,b])=>{const u=byId(a),s=byId(b).sol.st;return JSON.stringify({act:u.act,tq:u.sol.meds.tq,splint:u.sol.meds.splint,surg:SRC.n,leg:[s.limbs[10].cur,s.limbs[10].stages],rleg:[s.limbs[11].cur,s.limbs[11].inj],arm:[s.limbs[8].cur,s.limbs[8].inj],pain:s.e13_pain})}"
    print('list',f.locator('.sa [data-mskill]').all_inner_texts()); f.locator('.sa [data-mskill="Tourniquet Drill"]').click(); g.wait_for_timeout(700)
    print('menu',f.evaluate("()=>$('#medw').hidden?'closed':$('#medw').innerText.replace(/\\s+/g,' ')")); g.screenshot(path='/tmp/cb_vs1.png')
    def go(sel,n):
        print(n,'|',f.locator(sel).first.inner_text().replace('\n',' ')); f.locator(sel).first.click(); g.wait_for_timeout(2300); print('   ',H.evaluate(ST,ids)); print('   shown:',f.evaluate("()=>{const e=$('#medw .mres');return e?e.innerText.replace(/\\s+/g,' '):'-'}"),'| offered now:',f.evaluate("()=>[...document.querySelectorAll('#medw .mk b')].map(b=>b.textContent).join(', ')"))
    go('#medw .wd [data-kone=tq]','tourniquet on the bleed'); go('#medw .wd [data-kone=splint]','splint on the break'); g.screenshot(path='/tmp/cb_vs2.png')
    go('#medw [data-kone="sk:Field Surgery"][data-klr="8"]','surgery on the arm'); go('#medw [data-kone="sk:Limb Saver"]','limb saver'); go('#medw [data-kone="sk:Pain Management"]','pain'); go('#medw .wd [data-kone=dress]','bandage on the heavy bleed')
    H.evaluate("([a,b])=>{const u=byId(a),p=byId(b);u.sau={};p.sol.st.limbs[6].cur=0;LINK.show(p);ui()}",ids); g.wait_for_timeout(1200); print('down',H.evaluate("b=>byId(b).hp",ids[1])); go('#medw [data-kone="sk:Combat Lifesaver"]','wake up'); print('awake',H.evaluate("b=>byId(b).hp",ids[1]))
    f.evaluate("()=>PL.close()"); g.wait_for_timeout(300); E(g,"window.switchTab?0:0"); f.evaluate("()=>PL.vit()"); g.wait_for_timeout(500); print('from the Vitals tab',f.evaluate("()=>$('#medw').hidden?'closed':$('#medw .ban').innerText.replace(/\\s+/g,' ')"))
    # the sheet itself, outside the board: one item, one injury
    print('sheet',E(SH[1],"(()=>{const o={};for(const[r,x]of[[10,'Arterial Bleed'],[7,'Heavy Bleeding'],[10,'Comminuted Fracture'],[6,'Sucking Chest Wound'],[8,'Third Degree Burn'],[8,'Light Bleeding'],[9,'Flesh Wound'],[9,'Deep Gash'],[9,'Frostbite']])o[x]=getProceduresForInjury(r,x).map(q=>q.label+' ['+q.action+']').join(' / ');const L=state.limbs[11];L.cur=20;L.inj='Comminuted Fracture\\nFlesh Wound';L.stages={'Comminuted Fracture':'Stabilized'};executeLimbMedicalProcedure(11,'Comminuted Fracture','treat');o.after=[L.cur,L.max,L.inj,JSON.stringify(L.stages)];return JSON.stringify(o)})()"))
    # blood loss without an open wound: no icon, the timer stands still and it passes. With one it goes on
    print('blood loss',E(SH[1],"(()=>{const o=[];for(let r=5;r<=11;r++){state.limbs[r].inj='';state.limbs[r].cur=state.limbs[r].max;state.limbs[r].stages={}}state.g15_circulation='Significant Blood Loss';state.z15_circulationProgress=2;for(let i=0;i<3;i++){processMedicalTicks();o.push([state.g15_circulation,state.z15_circulationProgress,state.limbs[11].cur])}state.limbs[10].inj='Arterial Bleed';state.g15_circulation='Blood Loss';for(let i=0;i<5;i++){processMedicalTicks();o.push([state.g15_circulation,state.z15_circulationProgress,state.limbs[11].cur])}return JSON.stringify(o)})()"))
    print('   icon',H.evaluate("b=>{const p=byId(b),s=p.sol.st;for(let r=5;r<=11;r++){s.limbs[r].inj='';s.limbs[r].cur=s.limbs[r].max}s.g15_circulation='Hemorrhagic Shock';LINK.show(p);const a=ICO.conds(p).join();s.limbs[10].inj='Arterial Bleed';LINK.show(p);const c=ICO.conds(p).join();s.limbs[10].inj='';s.g15_circulation='Normal';LINK.show(p);return[a,c]}",ids[1]))
    print('small screen'); g.set_viewport_size({'width':900,'height':700}); g.wait_for_timeout(700); g.screenshot(path='/tmp/cb_vs3.png')
    # the DM's bar at the bottom
    H.evaluate("b=>{S.view='dm';document.body.classList.add('dm');S.sel=byId(b);S.ctl=null;ui()}",ids[1]); dm.wait_for_timeout(600); h1=H.evaluate("()=>$('#bar').offsetHeight"); H.click('#bar [data-barmin]'); dm.wait_for_timeout(800); print('bar',h1,'>',H.evaluate("()=>[$('#bar').offsetHeight,$('#bar').innerText.replace(/\\s+/g,' '),!!$('#end').offsetWidth]")); dm.screenshot(path='/tmp/cb_bar1.png'); H.click('#bar [data-barmin]'); dm.wait_for_timeout(600); print('   back',H.evaluate("()=>$('#bar').offsetHeight")); dm.screenshot(path='/tmp/cb_bar2.png')
    print('errors',er)
finally: hub.kill(); shutil.rmtree(T,ignore_errors=True)
