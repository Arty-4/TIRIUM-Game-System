# fire on the board: a Molotov and a thermite grenade thrown in a real session, seen and heard by the players, and gone when they are burned out. usage: combat_fire.py <build folder> [place]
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
    TB=open(here+'/../../sheet-exe/titlebar.js').read()
    g=SH[0]; f=F[0]
    def tb(q): q.evaluate("c=>{window.__win=()=>{};window.__getRect=()=>Promise.resolve('0,0,1,1');window.__setRect=()=>{};(0,eval)(c);dispatchEvent(new Event('load'));document.dispatchEvent(new Event('DOMContentLoaded'))}",TB)
    print('window bars inside the board',[x.evaluate("document.querySelectorAll('#exe-titlebar').length") for x in F],'board top margin',f.evaluate("getComputedStyle(document.body).marginTop"))
    g.set_viewport_size({'width':1920,'height':1000}); g.wait_for_timeout(1200)
    print('titlebar',g.evaluate("!!document.getElementById('exe-titlebar')"),'tabs',g.evaluate("[...document.querySelectorAll('#sheet-tabs-nav .sheet-tab')].map(t=>t.textContent.trim().replace(/\\s+/g,' ')+(t.classList.contains('active')?'*':''))"))
    AUD="""()=>{const R=[];for(const b of document.querySelectorAll('button')){const r=b.getBoundingClientRect();if(!r.width||!r.height||getComputedStyle(b).visibility==='hidden')continue;let p=b,cl=false;for(;p=p.parentElement;){const q=p.getBoundingClientRect(),o=getComputedStyle(p);if(/auto|scroll|hidden/.test(o.overflowY)&&(r.top>=q.bottom-2||r.bottom<=q.top+2)){cl=true;break}}if(cl)continue;const x=r.x+r.width/2,y=r.y+r.height/2,e=document.elementFromPoint(x,y);if(!e||!(b===e||b.contains(e)))R.push((b.textContent.trim()||b.id||b.title).slice(0,24)+' @'+Math.round(x)+','+Math.round(y)+' by '+(e?e.tagName+'#'+e.id+'.'+String(e.className).slice(0,20):'outside'))}return [innerWidth,innerHeight,R]}"""
    print('head/board',g.evaluate("()=>[document.querySelector('body>header').getBoundingClientRect().bottom,document.getElementById('cbx').getBoundingClientRect().top]"),'floating over the board',g.evaluate("()=>[...document.querySelectorAll('body *')].filter(e=>getComputedStyle(e).position==='fixed'&&e.offsetWidth&&e.offsetWidth<200&&e.offsetHeight<200&&e.offsetHeight>8&&e.getBoundingClientRect().top>100).map(e=>e.tagName+'#'+e.id+'.'+e.className).slice(0,6)"))
    g.set_viewport_size({'width':1600,'height':900}); g.wait_for_timeout(500)
    g.set_viewport_size({'width':1500,'height':850})
    print('throw',H.evaluate("""async id=>{const u=U.find(u=>u.id===id);S.now=u;u.act=2;S.busy=false;U.forEach(q=>{if(q.side==='e'){q.act=0;q.mv=0}});vis();ui();const f=(r0,sx)=>{for(let r=r0;r>2;r--)for(const[i,j]of[[1,0],[0,1],[-1,0],[0,-1],[1,1],[-1,-1],[1,-1],[-1,1]]){const x=u.x+i*r*sx,y=u.y+j*r*sx;if(B.in(x,y)&&!B.at(x,y)&&open(u,x,y))return[x,y]}},x=PL.items(u).filter(x=>x.k==='s'&&LINK.throwDef(x.name));
      const A=f(7,1),C=f(5,-1);x[0].name='Molotov Cocktail';await lob(u,'it:'+x[0].id,A);x[1].name='AN-M14 Thermite Grenade';u.act=1;await lob(u,'it:'+x[1].id,C);ui();return [A,C,B.fire,u.act]}""",ids[0])); g.wait_for_timeout(900)
    for n,q in enumerate(F): print('player %d sees'%n,q.evaluate("()=>[(B.fire||[]).map(s=>[s.t,s.x,s.y,s.until,FXT.cells(s).sq.size]),FIRE.ST.size,FIRE.SO.size,AC&&AC.state]"))
    for i in range(3): g.wait_for_timeout(350); g.screenshot(path='/tmp/w/f%d.png'%i)
    dm.screenshot(path='/tmp/w/fdm.png')
    print('t0 stays',f.evaluate("async()=>{const a=[...FIRE.ST.values()].map(s=>s.t0);await new Promise(r=>setTimeout(r,2500));return JSON.stringify(a)===JSON.stringify([...FIRE.ST.values()].map(s=>s.t0))}"))
    print('rounds',H.evaluate("()=>{const o=[];for(let i=0;i<4;i++){S.round++;FXT.round();o.push((B.fire||[]).map(s=>s.t).join())}ui();return o}")); g.wait_for_timeout(2500); print('out',[q.evaluate("()=>[(B.fire||[]).length,FIRE.ST.size,FIRE.SO.size]") for q in F]); print('log',f.evaluate("()=>[...document.querySelectorAll('#log *')].map(e=>e.textContent).slice(-12)"))
    print('errors',[e for e in er if 'decode' not in e][:5])

finally: hub.kill(); shutil.rmtree(T,ignore_errors=True)
