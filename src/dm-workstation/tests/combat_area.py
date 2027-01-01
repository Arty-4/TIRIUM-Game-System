# fire at an area: right click, point, click, confirm with the number of rounds; the rounds stay in the cone. usage: combat_area.py <build folder>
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
        g=page('sheet%d'%i,'file://'+T+'/sheet.html'); g.wait_for_timeout(2500); g.evaluate("d=>{window.__d=d}",R[i]['data']); g.evaluate("c=>__E(c)","(()=>{switchCharacter(libAddRaw(window.__d));const c=mgCfg();c.addr='http://127.0.0.1:47300';c.auto=0;mgSetCfg(c);MG.net='ok'})();0"); g.wait_for_timeout(600); g.evaluate("c=>__E(c)","state.priName='Colt M4A1';state.priFirerate='Auto (20)';state.priAmmoCur=30;state.priAmmoMax=30;state.priMods={};state.priGroup='rifles';state.priRange='Close - Far';state.posture='standing';saveAndRender();0") if i==2 else 0; SH.append(g)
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
    F0=F[0]; F0.evaluate("()=>{PL.close()}")
    H.evaluate("a=>{const u=byId(a);S.order=[u,...U.filter(q=>q!==u)];S.turn=0;S.now=u;S.sel=u;u.act=2;S.busy=false;S.contact=true;U.filter(e=>e.side==='e').forEach((e,i)=>{e.x=B.w-1;e.y=i});vis();ui();NET.tick&&NET.tick(1)}",ids[0]); g.wait_for_timeout(2000)
    print('at',F0.evaluate("()=>[S.sel.name,S.sel.x,S.sel.y,B.w,B.h]"))
    # the longest clear way from where he stands
    h=F0.evaluate("()=>{const u=S.sel;let b=null;for(let x=0;x<B.w;x++)for(let y=0;y<B.h;y++){if(lv(y)!==lv(u.y)||!free0(x,y,u)||lineTo(u,{x,y}).length)continue;const d=Math.hypot(x-u.x,y-u.y);if(d<9&&(!b||d>b[2]))b=[x,y,d]}return b}"); print('spot',h)
    F0.evaluate("h=>{PL.menu(h,pr(h[0]+.5,h[1]+.5));ui()}",h[:2]); g.wait_for_timeout(300); g.screenshot(path='/tmp/area1.png')
    must('menu',F0.evaluate("()=>{const b=document.querySelector('[data-cm=area]');if(!b)return 0;b.click();return S.zoning}"),'fire')
    F0.evaluate("h=>{S.hov=h;draw()}",h[:2]); g.wait_for_timeout(300); g.screenshot(path='/tmp/area2.png')
    F0.evaluate("h=>go(h,pr(h[0]+.5,h[1]+.5),null)",h[:2]); g.wait_for_timeout(300)
    must('question',F0.evaluate("()=>[ASK.kind,S.busy,!!document.querySelector('#askn')]"),['zone',False,True])
    F0.evaluate("()=>{const r=document.querySelector('#askn');r.value=8;r.oninput()}"); print('text',F0.evaluate("()=>document.querySelector('#askq').innerText")); g.screenshot(path='/tmp/area3.png')
    # somebody in the cone and somebody out of it, on the DM's side: no fixed numbers, only who can be hit
    H.evaluate("()=>{window.__r=[];const o=GLASS.shot;GLASS.shot=function(p,b){__r.push([p,b]);return o.apply(this,arguments)}}")
    am=H.evaluate("a=>byId(a).ammo",ids[0]); F0.evaluate("()=>document.querySelector('#askq [data-ask=y]').click()"); g.wait_for_timeout(4000)
    must('used',H.evaluate("a=>{const u=byId(a);return[u.act]}",ids[0])+[am-H.evaluate("a=>byId(a).ammo",ids[0])],[1,8])
    q=H.evaluate("([a,h])=>{const u=byId(a),a0=AREA.a(u,h);return __r.map(([p,b])=>{let d=Math.atan2(b[1]-p[1],b[0]-p[0])-a0;if(d>Math.PI)d-=6.2832;if(d<-Math.PI)d+=6.2832;return+d.toFixed(2)})}",[ids[0],h[:2]]); print('directions',q); must('in the cone',[len(q),all(abs(x)<=.19 for x in q)],[8,True])
    must('back to moving',F0.evaluate("()=>[S.zoning,S.mode,S.busy]"),[False,'move',False])
    # friends are named, enemies in it can be hit and duck
    r=H.evaluate("async([a,h])=>{const u=byId(a),e=U.find(q=>q.side==='e'),m=U.find(q=>q.side==='p'&&q!==u),hp=e.hp;e.x=h[0];e.y=h[1];e.stance='standing';const o=[m.x,m.y];m.x=h[0];m.y=h[1];const F=AREA.friends(u,h).map(x=>x.name);m.x=B.w-1;m.y=B.h-1;let hit=0,sup=0;for(let i=0;i<6;i++){u.ammo=30;u.act=2;u.n=12;if(u.g.jam)u.g.jam=0;e.sup=0;e.supR=0;e.stance='standing';e.x=h[0];e.y=h[1];S.over=false;await areaFire(u,h);if(e.sup)sup++;if(e.hp<hp){hit=1}if(outU(e))break}return[F,hit,sup>0||outU(e)]}",[ids[0],h[:2]]); must('friends, hit, suppressed',r,[['Bricklayer'],1,True])
    must('no errors',[x for x in er if 'decode audio' not in x],[])
    print('errors',er)
finally: hub.kill(); shutil.rmtree(T,ignore_errors=True)
sys.exit(0 if ok else 1)
