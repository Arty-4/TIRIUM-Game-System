# a click on the board only picks a spot, the button over it does it (trackpads): moving, throwing, watching for one action, the DM's own moves. usage: combat_ask.py <build folder> [place]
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
    g.set_viewport_size({'width':1500,'height':850}); H.evaluate("()=>{const u=U.find(u=>u.id===%s);S.now=u;u.act=2;u.mv=mvMax(u);S.busy=false;U.forEach(q=>{if(q.side==='e'){q.act=0;q.mv=0;q.zone=null;q.rx=1;q.sup=1}});vis();ui()}"%json.dumps(ids[0])); g.wait_for_timeout(1500)
    box=g.evaluate("()=>{const r=document.querySelector('#cbx iframe').getBoundingClientRect();return[r.x,r.y]}")
    ST2="()=>{const u=S.sel,e=document.getElementById('askq');return[u.x,u.y,u.act,u.mv,!!u.zone,e&&!e.hidden?e.innerText.replace(/\\s+/g,' '):'']}"
    def sq(n,skip=0): return f.evaluate("""([n,skip])=>{const u=S.sel,r=cv.getBoundingClientRect();for(const[k,v]of RCH){if(v!==n)continue;const x=k%B.w,y=(k-x)/B.w,p=pr(x+.5,y+.5),X=p[0]+r.left,Y=p[1]+r.top,h=cellAt(...p);if(h[0]!==x||h[1]!==y||document.elementFromPoint(X,Y)!==cv||PL.doorAt(u,p)||U.some(q=>q.x===x&&q.y===y))continue;if(skip-->0)continue;return[x,y,X,Y]}}""",[n,skip])
    def click(q): g.mouse.move(box[0]+q[2],box[1]+q[3]); g.wait_for_timeout(120); g.mouse.down(); g.mouse.up(); g.wait_for_timeout(500)
    a=sq(2); print('start',f.evaluate(ST2),'target',a); click(a); print('one click',f.evaluate(ST2)); g.screenshot(path='/tmp/w/a1.png'); click(a); print('again',f.evaluate(ST2))
    g.mouse.move(box[0]+a[2],box[1]+a[3]); g.mouse.down(); g.mouse.move(box[0]+a[2]+60,box[1]+a[3]+30,steps=6); g.mouse.up(); g.wait_for_timeout(400); print('after a drag',f.evaluate(ST2))
    f.locator('#askq [data-ask=n]').click(); print('cancelled',f.evaluate(ST2)); a=sq(2); click(a); f.locator('#askq [data-ask=y]').click(); g.wait_for_timeout(2500); print('confirmed',f.evaluate(ST2),'dm has him at',H.evaluate("()=>[S.now.x,S.now.y]"))
    def rc(q): g.mouse.move(box[0]+q[2],box[1]+q[3]); g.wait_for_timeout(120); g.mouse.click(box[0]+q[2],box[1]+q[3],button='right'); g.wait_for_timeout(400)
    Z="()=>[S.zoning,S.hov,ASK.on,S.sel.act]"
    a=sq(3); rc(a); print('menu',f.evaluate("()=>$('#cmenu').innerText.replace(/\\s+/g,' ')")[:260]); f.locator('#cmenu [data-cm=watch]').click(); g.wait_for_timeout(300); print('picking',f.evaluate(Z)); b=sq(4,3) or sq(4) or sq(5) or sq(1); g.mouse.move(box[0]+b[2],box[1]+b[3]); g.wait_for_timeout(300); print('follows',b[:2],f.evaluate(Z)); g.screenshot(path='/tmp/w/a3.png')
    rc(b); print('right click cancels',f.evaluate(Z),f.evaluate("()=>$('#cmenu').hidden")); rc(a); f.locator('#cmenu [data-cm=watch]').click(); g.wait_for_timeout(200); click(b); print('asks',f.evaluate(ST2)); rc(b); print('right click cancels the question',f.evaluate(Z)); rc(a); f.locator('#cmenu [data-cm=watch]').click(); g.wait_for_timeout(200); click(b); f.locator('#askq [data-ask=y]').click(); g.wait_for_timeout(1500); print('on watch',f.evaluate(ST2),'dm',H.evaluate("()=>[S.now.name,S.now.act,!!S.now.zone,cur().name]"))
    a=sq(2) or sq(1); click(a); f.locator('#askq [data-ask=y]').click(); g.wait_for_timeout(2500); print('moves after watch',f.evaluate(ST2))
    f.locator('#rig [data-inv]').click(); g.wait_for_timeout(300); id=f.evaluate("()=>PL.items(S.sel).find(x=>x.k==='s'&&/M18|Smoke/.test(x.name)).id"); f.locator('#rig [data-it="%s"]'%id).first.click(); f.locator('#rig [data-throw]').click(); g.wait_for_timeout(300); f.locator('#rig [data-inv]').click(); g.wait_for_timeout(300)
    a=f.evaluate("""()=>{const u=S.sel,r=cv.getBoundingClientRect();for(let d=6;d>1;d--)for(let j=-d;j<=d;j++)for(let i=-d;i<=d;i++){const x=u.x+i,y=u.y+j;if(!B.in(x,y)||B.at(x,y)||!open(u,x,y)||BOARD.dist(u,{x,y})>ND(u,S.nade).rng)continue;const p=pr(x+.5,y+.5),h=cellAt(...p);if(h[0]===x&&h[1]===y&&document.elementFromPoint(p[0]+r.left,p[1]+r.top)===cv)return[x,y,p[0]+r.left,p[1]+r.top]}}"""); click(a); print('throw asks',f.evaluate(ST2)); g.screenshot(path='/tmp/w/a2.png'); g.keyboard.press('Enter'); g.wait_for_timeout(4500); print('thrown',f.evaluate(ST2),H.evaluate("()=>(B.smoke||[]).length"))
    dm.wait_for_timeout(300); print('DM view',H.evaluate("""()=>{const u=U.find(q=>isPl(q)&&q!==cur());select(u);let h=null;for(let i=1;i<5&&!h;i++)for(const[a,b]of[[i,0],[0,i],[-i,0],[0,-i]])if(!block([u.x+a,u.y+b],u)){h=[u.x+a,u.y+b];break}const o=[u.x,u.y];go(h,pr(h[0]+.5,h[1]+.5),{});const t=$('#askq').innerText.replace(/\\s+/g,' '),st=o[0]===u.x&&o[1]===u.y;ASK.yes();return[t,st,u.x===h[0]&&u.y===h[1]]}"""))
    print('errors',[e for e in er if 'decode' not in e][:5])

finally: hub.kill(); shutil.rmtree(T,ignore_errors=True)
