# destroyed limbs (one word, surgery first, then the wounds), one action for a whole limb, vitals in the wheel, going through a window. usage: combat_limbs.py <build folder>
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
        g=page('sheet%d'%i,'file://'+T+'/sheet.html'); g.wait_for_timeout(2500); g.evaluate("d=>{window.__d=d}",R[i]['data']); g.evaluate("c=>__E(c)","(()=>{switchCharacter(libAddRaw(window.__d));const c=mgCfg();c.addr='http://127.0.0.1:47300';c.auto=0;mgSetCfg(c);MG.net='ok'})();0"); g.wait_for_timeout(600); g.evaluate("c=>__E(c)","state.priName='Colt M16A4';state.priFirerate='Burst (3)';state.priAmmoCur=30;state.priAmmoMax=30;state.priMods={};state.priGroup='rifles';state.priRange='Close - Far';state.posture='standing';state.packName='Assault Pack';state.packCols=6;state.packRows=8;state.packSlots=8;state.packItems=[];state.packMain={item:'',contents:'',mags:[],supplies:[]};lootAddAll({items:['Grizzly First Aid Kit','CMS Surgical Kit','Surv12 Field Surgical Kit'].map(n=>({c:'supplies',n,q:1}))},[true,true,true],'pack');saveAndRender();0") if i==2 else 0; SH.append(g)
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
    print('state',E(SH[0],"[state.priName,state.priFirerate,state.priAmmoMax,state.name]"),H.evaluate("()=>U.filter(isPl).map(u=>[u.name,u.guns.map(g=>g.name+g.rate)])"))
    print('boards open',[f.evaluate("()=>[NET.on,S.sel&&S.sel.name,U.length]") for f in F]); ids=[f.evaluate("()=>S.sel.id") for f in F]
    ids=H.evaluate("()=>['Marrow','Bricklayer'].map(n=>U.find(u=>u.name===n).id)")
    g=SH[0]; ok=1
    def must(n,v,w):
        global ok
        print(n,v,'' if v==w else 'WRONG, wanted %s'%(w,)); ok=ok and v==w
    F0=F[0]
    # the sheet: words and surgery
    must('old words',E(g,"(()=>{const L=state.limbs[10];L.cur=0;L.stages={};L.inj='Arterial Spray\\nLimb Destroyed\\nDisabled';__limbWords();return L.inj})()"),'Arterial Spray\nDestroyed')
    must('other kit',E(g,"(()=>{const L=state.limbs[10];window.__surgKit='CMS Surgical Kit';executeLimbMedicalProcedure(10,'Destroyed','reconstruct');window.__surgKit=null;return[L.cur,L.inj]})()"),[1,'Arterial Spray'])
    must('Surv12',E(g,"(()=>{const L=state.limbs[10];L.cur=0;L.inj='Arterial Spray\\nDestroyed';window.__surgKit='Surv12 Field Surgical Kit';executeLimbMedicalProcedure(10,'Destroyed','reconstruct');window.__surgKit=null;return[L.cur===Math.max(1,Math.round(L.max*.1)),L.inj]})()"),[True,'Arterial Spray'])
    # the kit in the sheet: nothing before surgery, then the bleed and the HP at once
    KT="(()=>{const L=state.limbs[10];const c=(state.packMain=state.packMain&&state.packMain.supplies?state.packMain:{item:'',contents:'',mags:[],supplies:[]});c.supplies.unshift({id:'griz',kind:'med',name:'Grizzly First Aid Kit',current:2000,max:2000});L.cur=0;L.stages={};L.inj='Arterial Spray\\nFractured Bone\\nDestroyed';return 0})()"
    E(g,KT); W="(()=>{const it=state.packMain.supplies.find(x=>x.id==='griz');return medOptions(it).filter(o=>o.r===10).map(o=>(o.inj||o.label)+': '+o.why)})()"
    must('before surgery',E(g,W),['Destroyed: Needs a surgical kit','Arterial Spray: Surgery first','Fractured Bone: Surgery first']); must('no HP either',E(g,"exNeed(10)"),0)
    E(g,"(()=>{window.__surgKit='CMS Surgical Kit';executeLimbMedicalProcedure(10,'Destroyed','reconstruct');window.__surgKit=null;return 0})()")
    must('after it',E(g,W),['Arterial Spray: ','Fractured Bone: ','Treat everything on it: '])
    must('all at once',E(g,"(()=>{const s=PACK_MAIN,i=state.packMain.supplies.findIndex(x=>x.id==='griz');openExamineMed(s,i);const it=state.packMain.supplies[i],n=medOptions(it).findIndex(o=>o.r===10&&o.kind==='all');__exam('proc',n);const L=state.limbs[10];return[L.inj,L.cur===L.max,it.current<1900&&it.current>1400]})()"),['',True,True])
    E(g,"(()=>{state.packMain.supplies=state.packMain.supplies.filter(x=>x.id!=='griz');tiriumApp.closeMedModal();tiriumApp.closeMagModal();return 0})()")
    must('down to 0',E(g,"(()=>{const L=state.limbs[11];L.inj='Flesh Wound';L.cur=0;handleDisabledBodyPart(11);const r=L.inj;L.inj='';L.cur=L.max;state.limbs[10].inj='';state.limbs[10].cur=state.limbs[10].max;saveAndRender();return r})()"),'Flesh Wound\nDestroyed')
    g.wait_for_timeout(1500)
    MK="""a=>{const u=byId(a);S.order=[u,...U.filter(q=>q!==u)];S.turn=0;S.now=u;S.sel=u;u.act=2;u.mf=0;u.sol.med=0;OPS[u.op].medic=0;u.sa=[];u.limbP='';S.busy=false;S.contact=true;U.filter(e=>e.side==='e').forEach((e,i)=>{e.x=B.w-1;e.y=i});
      const it=PL.items(u).filter(x=>x.k==='s');window.KITS=it.filter(x=>/Grizzly|Surgical/.test(x.name)).map(x=>[x.name,x.n,x.max,x.img>=0]);
      const L=u.sol.st.limbs[10];L.cur=0;L.stages={};L.inj='Arterial Spray\\nFractured Bone\\nDestroyed';LINK.show(u);vis();ui();NET.tick&&NET.tick(1);return[KIT.medic(u),L.max]}"""
    print('medic?',H.evaluate(MK,ids[0])); must('real kits, own pictures',sorted(H.evaluate('()=>KITS')),[['CMS Surgical Kit',4,4,True],['Grizzly First Aid Kit',2000,2000,True],['Surv12 Field Surgical Kit',10,10,True]]); g.wait_for_timeout(2000)
    Z="a=>{const u=byId(a),L=u.sol.st.limbs[10];return[u.act,L.cur,L.inj]}"
    E(g,"(tiriumApp.closeMedModal(),0)")
    # the wheel
    F0.evaluate("()=>{PL.close();PL.board([S.sel.x,S.sel.y],[0,0],null);ui()}"); g.wait_for_timeout(500); g.screenshot(path='/tmp/wheel.png')
    must('wheel',F0.evaluate("()=>[...document.querySelectorAll('#ring [data-rs]')].map(x=>x.getAttribute('aria-label').split(',')[0])")[3],'VITALS')
    F0.evaluate("()=>document.querySelector('#ring [data-rs=vt]').dispatchEvent(new MouseEvent('click',{bubbles:true}))"); g.wait_for_timeout(600); g.screenshot(path='/tmp/limb_vit.png')
    must('vitals open',F0.evaluate("()=>[...document.querySelectorAll('.wd')].some(x=>/Destroyed/.test(x.textContent))"),True)
    txt=F0.evaluate("()=>[...document.querySelectorAll('[data-kit]')].map(b=>b.innerText.split('\\n')[0])"); must('kits that can help now',sorted(txt),['CMS Surgical Kit','Surv12 Field Surgical Kit'])
    def pick(n): F0.evaluate("n=>[...document.querySelectorAll('[data-kit]')].find(b=>b.innerText.includes(n)).click()",n); g.wait_for_timeout(400)
    def op(): F0.evaluate("()=>[...document.querySelectorAll('[data-kdo]')].find(b=>/Operate/.test(b.innerText)).click()"); g.wait_for_timeout(2500)
    must('kit waits for surgery',F0.evaluate("()=>{const z=[...document.querySelectorAll('.zn')].find(z=>/LEFT LEG/i.test(z.innerText));return[[...z.querySelectorAll('.wd .no')].map(x=>x.innerText),!!z.querySelector('[data-klimb]')]}"),[['Surgery first','Surgery first'],False])
    pick('CMS'); print('button',F0.evaluate("()=>[...document.querySelectorAll('[data-kdo]')].map(b=>b.innerText)")); op(); must('surgery with the CMS',H.evaluate(Z,ids[0]),[1,1,'Arterial Spray\nFractured Bone'])
    F0.evaluate("()=>document.querySelector('[data-klimb=\"10\"]').click()"); g.wait_for_timeout(2500); r=H.evaluate(Z,ids[0]); must('whole limb, one action',[r[0],r[2]],[0,'']); print('HP',r[1]); must('healed',r[1]>5,True)
    # one by one: the second wound on the same limb is free, another limb is not
    H.evaluate("a=>{const u=byId(a),K=u.sol.st.limbs;u.act=1;u.limbP='';K[10].inj='Arterial Spray\\nFractured Bone';K[10].cur=K[10].max-8;K[9].inj='Fractured Bone';LINK.show(u);ui();NET.tick&&NET.tick(1)}",ids[0]); g.wait_for_timeout(2000); pick('Grizzly'); g.screenshot(path='/tmp/limb_griz.png')
    B1="r=>{const z=[...document.querySelectorAll('.zn')].find(z=>z.innerText.toUpperCase().includes(r));const b=[...z.querySelectorAll('.wd [data-kdo]')].find(b=>!b.disabled);if(!b)return'none';b.click();return 'ok'}"
    must('first wound',F0.evaluate(B1,'RIGHT LEG' if 0 else 'LEFT LEG'),'ok'); g.wait_for_timeout(2500); must('one action gone',H.evaluate("a=>byId(a).act",ids[0]),0)
    must('second is free',F0.evaluate(B1,'LEFT LEG'),'ok'); g.wait_for_timeout(2500); r=H.evaluate(Z,ids[0]); must('both treated',[r[0],r[2]],[0,'']); must('the arm is not',F0.evaluate(B1,'RIGHT ARM'),'none')
    F0.evaluate("()=>{PL.close();ui()}")
    must('sheet agrees',E(g,"[state.limbs[10].inj,state.limbs[9].inj]"),['','Fractured Bone'])
    # through a window
    w=H.evaluate("""a=>{const u=byId(a);for(const[M,T]of[['V',B.V],['H',B.H]])for(const k in T){if(!T[k].glass)continue;const[x,y]=k.split(',').map(Number),c=M==='V'?[[x-1,y],[x,y]]:[[x,y-1],[x,y]];if(!c.every(q=>B.in(...q)&&(!B.at(...q)||B.at(...q).pass)&&free0(...q,u)))continue;return[M+k,c]}
      /* no window between two rooms here: put one in */for(let y=0;y<B.h;y++)for(let x=1;x<B.w;x++){const o=B.V[x+','+y];if(!o||o.door||!o.tall||o.solid)continue;const c=[[x-1,y],[x,y]];if(!c.every(q=>!B.at(...q)&&free0(...q,u)))continue;B.V[x+','+y]={name:'a window',stuff:'Glass',mat:0,tall:1,glass:1,sill:{wn:o.name,name:'the window sill',stuff:o.stuff,mat:2,tall:0}};B.ver=(B.ver||0)+1;return['V'+x+','+y,c]}return null}""",ids[0]); print('window',w)
    H.evaluate("([a,c])=>{const u=byId(a);u.x=c[0];u.y=c[1];u.act=2;u.mv=mvMax(u);u.stance='standing';u.sol.st.limbs[9].inj='';LINK.show(u);u.mv=mvMax(u);S.mode='move';vis();ui();NET.tick&&NET.tick(1)}",[ids[0],w[1][0]]); g.wait_for_timeout(2500)
    q=F0.evaluate("h=>{S.mode='move';vis();return[RCH.get(h[1]*B.w+h[0]),glassOn(S.sel,routeTo(h))]}",w[1][1]); print('reach, windows on the way',q); must('through the window',q[1],1)
    F0.evaluate("h=>go(h,pr(h[0]+.5,h[1]+.5),null)",w[1][1]); g.wait_for_timeout(400); print('asks',F0.evaluate("()=>document.querySelector('#askq').innerText")); F0.evaluate("()=>document.querySelector('#askq [data-ask=y]').click()"); g.wait_for_timeout(3000)
    G="k=>{const o=(k[0]==='V'?B.V:B.H)[k.slice(1)];return!!(o&&o.glass)}"
    must('there, glass gone on both screens',[H.evaluate("a=>[byId(a).x,byId(a).y]",ids[0]),H.evaluate(G,w[0]),F0.evaluate(G,w[0])],[w[1][1],False,False])
    must('no errors',[x for x in er if 'decode audio' not in x],[])
    print('errors',er)
finally: hub.kill(); shutil.rmtree(T,ignore_errors=True)
sys.exit(0 if ok else 1)
