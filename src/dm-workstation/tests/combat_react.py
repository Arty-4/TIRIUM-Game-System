# an enemy steps into the open: first the question, then the full fire control, on the player's screen, when the DM fires for them, and when nobody plays the character. usage: combat_react.py <build folder> [place]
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
    # an enemy walks through the line a player watches: the player is asked
    H.evaluate("""()=>{window.WK=(full,only)=>{DM.full=full;const w=U.find(q=>isPl(q)&&q.id===ID0),e=U.find(q=>q.side==='e'&&q.hp>0&&!q.gone&&!q.quit);U.forEach(q=>{q.zone=null;q.rx=1;q.sup=0});let b=null;for(let r=3;r<9&&!b;r++)for(const[i,j]of[[1,0],[0,1],[-1,0],[0,-1]]){const x=w.x+i*r,y=w.y+j*r;const ok=k=>{const X=x+(j?k:0),Y=y+(i?k:0);return B.in(X,Y)&&!B.at(X,Y)&&!U.some(q=>q!==e&&q.x===X&&q.y===Y)};if(ok(-1)&&ok(0)&&open(w,x,y)&&(e.x=x,e.y=y,e.stance='standing',sees(w,e))){b=[x,y,i,j];break}}if(!b)return'no place';const[x,y,i,j]=b;w.zone={to:[x+.5,ry(y)+.5],w:.8};w.rxd={};w.ammo=w.g.am=20;e.x=x-(j?1:0);e.y=y-(i?1:0);e.hp=Math.max(e.hp,5);S.busy=true;vis();ui();window.AM=w.g.am;window.DONE=0;walk(e,[[x,y]]).then(()=>{DONE=1;S.busy=false;ui()});return b}}""".replace('ID0',json.dumps(ids[0])))
    AK="()=>{const e=document.getElementById('ask');return e.hidden?'':e.innerText.replace(/\\s+/g,' ')}"
    FC="()=>[PL.rx?1:0,$('#fc').hidden?'':$('#fc').innerText.replace(/\\s+/g,' ')]"; AMM="()=>[AM,U.find(q=>q.id===%s).g.am,DONE]"%json.dumps(ids[0])
    bad=0
    def must(n,a,b):
        global bad
        ok=b(a) if callable(b) else a==b; bad=bad or not ok; print('ok   ' if ok else 'WRONG',n,a)
    OPEN=lambda q:q.evaluate("()=>[!$('#ask').hidden,!$('#fc').hidden]")
    SET="n=>{const r=$('#fcn');r.value=n;r.dispatchEvent(new Event('input'))}"
    def go(full=''):
        H.evaluate("()=>{S.round++;U.forEach(q=>{if(q.side==='e'){q.hp=Math.max(q.hp,5)}})}"); print('walks',H.evaluate("a=>WK(a)",full)); g.wait_for_timeout(1700)
    def fired(): dm.wait_for_timeout(4500); a=H.evaluate(AMM); return a[0]-a[1]
    go(); must('player: question first',OPEN(f),[True,False]); print(f.evaluate(AK)); g.screenshot(path='/tmp/react1.png')
    f.locator('#ask [data-r=y]').click(); g.wait_for_timeout(500); must('player: then fire control',OPEN(f),[False,True]); must('rounds to choose',f.evaluate("()=>+$('#fcn').max"),lambda v:v>3); f.evaluate(SET,9); g.wait_for_timeout(300); g.screenshot(path='/tmp/react2.png'); f.locator('#fc [data-go]').click(); must('player: 9 rounds',fired(),9)
    go(); f.locator('#ask [data-r=n]').click(); must('player: holds fire',fired(),0); must('closed',OPEN(f)+OPEN(H),[False]*4)
    go(); must('DM sees it too',OPEN(H),[True,False]); H.evaluate("()=>$('#ask [data-r=y]').click()"); dm.wait_for_timeout(600); must('DM for the player: fire control',OPEN(H),[False,True]); must('gone from the player',OPEN(f),[False,False]); H.evaluate(SET,8); dm.wait_for_timeout(300); dm.screenshot(path='/tmp/react3.png'); print(H.evaluate("()=>{const r=$('#fc').getBoundingClientRect();return[r.x,r.y,r.width,r.height]}")); dm.frame_locator('[data-w=board] iframe').locator('#fc [data-go]').click(); must('DM for the player: 8 rounds',fired(),8)
    H.evaluate("()=>{NET.asks=()=>false}"); go(); must('nobody plays them: question',OPEN(H),[True,False]); H.evaluate("()=>$('#ask [data-r=y]').click()"); dm.wait_for_timeout(500); must('fire control',OPEN(H),[False,True]); H.evaluate(SET,7); H.evaluate("()=>$('#fc [data-go]').click()"); must('7 rounds',fired(),7)
    go(); H.evaluate("()=>$('#ask [data-r=y]').click()"); dm.wait_for_timeout(500); H.evaluate("()=>$('#fc .tb[data-fcx]').click()"); must('changed their mind: none',fired(),0); print('open question',H.evaluate(AK)); must('fire control closed',OPEN(H)[1],False)
    er=[e for e in er if 'decode' not in e]; print('errors',er[:5]); bad=bad or len(er)
finally: hub.kill(); shutil.rmtree(T,ignore_errors=True)
sys.exit(1 if bad else 0)
