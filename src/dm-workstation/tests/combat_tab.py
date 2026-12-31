# the Combat tab in the sheet (with the Windows title bar on), the rounds slider, and how a fight ends: beaten, started again, won, called off. usage: combat_tab.py <build folder> [place]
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
    for n,(w,h) in enumerate([(2560,1080),(1366,700),(1100,720),(1024,600),(820,900),(1920,1000)]):
        g.set_viewport_size({'width':w,'height':h}); g.wait_for_timeout(900); g.screenshot(path='/tmp/w/s%d.png'%n)
        print(w,h,'frame hidden buttons',f.evaluate(AUD),'sheet',g.evaluate(AUD)[2][:6],g.evaluate("()=>{const r=document.querySelector('#cbx iframe').getBoundingClientRect();return [r.top,r.bottom,innerHeight]}"))

    print('head/board',g.evaluate("()=>[document.querySelector('body>header').getBoundingClientRect().bottom,document.getElementById('cbx').getBoundingClientRect().top]"),'floating over the board',g.evaluate("()=>[...document.querySelectorAll('body *')].filter(e=>getComputedStyle(e).position==='fixed'&&e.offsetWidth&&e.offsetWidth<200&&e.offsetHeight<200&&e.offsetHeight>8&&e.getBoundingClientRect().top>100).map(e=>e.tagName+'#'+e.id+'.'+e.className).slice(0,6)"))
    g.set_viewport_size({'width':1600,'height':900}); g.wait_for_timeout(500)
    # the slider: his turn, an enemy next to him
    H.evaluate("()=>{const u=U.find(u=>u.id===%s);const e=U.find(e=>e.side==='e');e.x=u.x+2;e.y=u.y;S.now=u;u.act=2;S.busy=false;U.forEach(q=>{if(q.side==='e')q.act=0});vis();ui()}"%json.dumps(ids[0])); g.wait_for_timeout(1500)
    print('fc',f.evaluate("()=>{const e=U.find(e=>e.side==='e'&&shown(e));if(!e)return 'nobody seen';PL.openFC(e.id);return [!$('#fc').hidden,!!$('#fcn'),$('#fcn')&&$('#fcn').max]}"))
    sl=f.locator('#fcn')
    if sl.count():
        b=sl.bounding_box(); y=b['y']+b['height']/2; g.mouse.move(b['x']+6,y); g.mouse.down(); L=[]
        for k in range(1,9): g.mouse.move(b['x']+6+(b['width']-12)*k/8,y); g.wait_for_timeout(90); L.append(f.evaluate("()=>S.sel.n"))
        for k in range(7,3,-1): g.mouse.move(b['x']+6+(b['width']-12)*k/8,y); g.wait_for_timeout(90); L.append(f.evaluate("()=>S.sel.n"))
        g.mouse.up(); print('drag',L); g.screenshot(path='/tmp/w/fc.png')
        a0=f.evaluate("()=>S.sel.ammo"); f.locator('#fc [data-go]').click(); g.wait_for_timeout(3500); print('fired',a0,f.evaluate("()=>S.sel.ammo"))
    ST=lambda q:q.evaluate("()=>[(document.getElementById('cbx-over')||{}).innerText||'',!!document.getElementById('cbx-tab'),document.documentElement.classList.contains('cbx-on')]")
    def wt(c,n=60):
        for _ in range(n):
            if c(): return True
            dm.wait_for_timeout(250)
        return False
    sheetam=lambda:E(g,"JSON.stringify([state.priAmmoCur,state.limbs[6].cur,(state.gearSlots||[]).reduce((a,c)=>a+((c&&c.supplies)||[]).length,0)])")
    # everybody down
    print('before',sheetam()); H.evaluate("()=>{const L=U.filter(isPl);L.forEach(u=>{u.sol.st.limbs[6].cur=0;u.sol.st.z5_totalDamage=99;u.hp=0;const x=PL.items(u).find(x=>x.k==='s');if(x)x.n=0});vis();over();ui()}")
    print('lost',wt(lambda:ST(g)[0]),ST(g),ST(SH[1])); dm.wait_for_timeout(900); print('sheet now',sheetam()); g.screenshot(path='/tmp/w/lost.png'); dm.screenshot(path='/tmp/w/dmlost.png')
    H.evaluate("()=>document.querySelector('#ovr [data-ovr=again]').click()"); dm.wait_for_timeout(2500); print('restarted',ST(g),H.evaluate("()=>[S.round,S.over,U.filter(isPl).map(u=>[u.name,Math.round(u.hp),u.ammo]),document.querySelector('#ini')&&!document.querySelector('#ini').hidden]"),'sheet',sheetam())
    H.evaluate("()=>INI.click('go')"); dm.wait_for_timeout(2500); print('goes on',H.evaluate("()=>[S.live,S.now&&S.now.name]"),f.evaluate("()=>[NET.on,S.live,S.round]"))
    # win
    H.evaluate("()=>{U.forEach(u=>{if(u.side==='e'){u.hp=0;u.dead=true}});over();ui()}"); print('won',wt(lambda:'EXIT' in ST(g)[0]),ST(g)); g.screenshot(path='/tmp/w/won.png')
    g.click('#cbx-over button'); g.wait_for_timeout(500); print('left',ST(g),g.evaluate("document.querySelector('main').offsetHeight>50")); print('other still in',ST(SH[1]))
    k="()=>[S.seed,SN.on,AC&&AC.state,!document.getElementById('setup').hidden,S.live,document.getElementById('ovr').hidden,U.filter(u=>u.hp<=0).length]"; print('dm before exit',H.evaluate(k),H.evaluate("()=>document.getElementById('ovr').innerText.replace(/\\s+/g,' ')")); dm.screenshot(path='/tmp/cb_exit.png')
    H.evaluate("()=>document.querySelector('#ovr [data-ovr=end]').click()"); dm.wait_for_timeout(2500); print('dm exit',H.evaluate(k)); print('dm ended',ST(g),ST(SH[1]),dm.evaluate("WK.FN.board.live"))
    # a second fight, cancelled by the DM
    H.evaluate("()=>{S.en=4;newFight();$('#play').click()}"); dm.wait_for_timeout(2500); H.evaluate("()=>INI.click('go')"); print('second',wt(lambda:ST(g)[1]),ST(g)); dm.on('dialog',lambda d:d.accept()); dm.click('[data-w=board] [data-k=end]'); print('cancelled',wt(lambda:ST(g)[0]),ST(g),dm.evaluate("WK.FN.board.live")); g.click('#cbx-over button'); g.wait_for_timeout(400); print('out',ST(g))
    print('dm after cancel',H.evaluate(k))
    print('errors',[e for e in er if 'decode' not in e][:5])

finally: hub.kill(); shutil.rmtree(T,ignore_errors=True)
