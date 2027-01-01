# burst fire (whole bursts, a pause between them) and posture (one thing on the sheet and on the board). usage: combat_burst_posture.py <build folder>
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
        g=page('sheet%d'%i,'file://'+T+'/sheet.html'); g.wait_for_timeout(2500); g.evaluate("d=>{window.__d=d}",R[i]['data']); g.evaluate("c=>__E(c)","(()=>{switchCharacter(libAddRaw(window.__d));state.baseMovementSpaces=8;const c=mgCfg();c.addr='http://127.0.0.1:47300';c.auto=0;mgSetCfg(c);MG.net='ok'})();0"); g.wait_for_timeout(600); g.evaluate("c=>__E(c)","state.priName='Colt M16A4';state.priFirerate='Burst (3)';state.priAmmoCur=30;state.priAmmoMax=30;state.priMods={};state.priGroup='rifles';state.priRange='Close - Far';state.posture='standing';saveAndRender();0") if i==2 else 0; SH.append(g)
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
    # the fire window on the sheet, away from the fight
    must('sheet window',E(g,"(()=>{window.__cbInfo=1;tiriumApp.openFireModal(true);const s=document.getElementById('fire-modal-slider'),o=[s.max,fireModalState.rounds,fireModalState.ref];s.value=3;s.dispatchEvent(new Event('input'));o.push(fireModalState.rounds,document.getElementById('fire-modal-rounds-val').textContent);state.priAmmoCur=4;updateFireModalUI();o.push(s.max,fireModalState.rounds);state.priAmmoCur=30;s.value=2;s.dispatchEvent(new Event('input'));o.push(fireModalState.rounds);tiriumApp.closeFireModal();window.__cbInfo=0;return o})()"),['3',3,6,9,'3 bursts, 9','2',4,3*2])
    g.evaluate("()=>{const a=window.__snd;a.fire('pri',9)}"); g.wait_for_timeout(1500)
    L=g.evaluate("()=>(window.__gunLast||[]).filter(x=>/^u_/.test(x[0])).map(x=>+x[1].toFixed(2))"); print('sheet sound',L); d=[round(b-a,2) for a,b in zip(L,L[1:])]; must('sheet pauses',[x>.25 for x in d],[False,False,True,False,False,True,False,False])
    must('tails',g.evaluate("()=>(window.__gunLast||[]).filter(x=>/^t_/.test(x[0])).length"),3)
    # on the board
    must('gun',H.evaluate("a=>{const u=byId(a);return[u.g.mode,u.g.rofA,u.g.opt.join()]}",ids[0]),['BURST',9,'3,6,9'])
    H.evaluate("a=>{const u=byId(a),e=U.find(q=>q.side==='e');window.__e=e.id;INI;S.order=[u,...U.filter(q=>q!==u)];S.turn=0;S.now=u;S.sel=u;u.act=2;let D=0;for(let r=3;r<12&&!D;r++)for(const[x,y]of[[r,0],[-r,0],[0,r],[0,-r]]){const X=u.x+x,Y=u.y+y;if(B.in(X,Y)&&free0(X,Y,e)){const o=[e.x,e.y];e.x=X;e.y=Y;if(sees(u,e)){D=1;break}e.x=o[0];e.y=o[1]}}e.sol.evasion=40;S.busy=false;vis();ui();NET.tick&&NET.tick(1)}",ids[0]); g.wait_for_timeout(2000)
    print('turn',H.evaluate("()=>S.now.name"),F[0].evaluate("()=>S.now&&S.now.name"))
    ST=lambda:[E(g,'state.posture'),H.evaluate('a=>byId(a).stance',ids[0]),F[0].evaluate('a=>byId(a).stance',ids[0])]
    def press(v): E(g,"(()=>{document.querySelector('.posture-btn[data-posture=%s]').click();return 0})()"%v); g.wait_for_timeout(2500)
    print('start',ST()); press('prone'); must('sheet to board',ST(),['prone']*3); press('crouched'); must('sheet to board',ST(),['crouched']*3)
    F[0].evaluate("()=>{const b=document.createElement('button');b.dataset.st='standing';document.body.appendChild(b);b.click();b.remove()}"); g.wait_for_timeout(2500); must('board to sheet',ST(),['standing']*3)
    # the fire window on the player's board
    must('board window',F[0].evaluate("()=>{PL.openFC?PL.openFC(byId?U.find(q=>q.side==='e'&&shown(q)).id:0):0;const r=document.querySelector('#fcn');if(!r)return'no window';const o=[r.max];r.value=3;r.oninput();o.push(S.sel.n,document.querySelector('#fc .rl b').textContent);return o}"),['3',9,'3 BURSTS, 9 / 9 RDS'])
    F[0].evaluate("()=>$('#fc')&&0"); g.screenshot(path='/tmp/burst_fc.png')
    H.evaluate("()=>{window.__s=[];const f=shotSound;shotSound=function(a,ms){__s.push(Math.round(ms));return f.apply(this,arguments)}}")
    n=H.evaluate("async a=>{const u=byId(a),am=u.ammo;u.act=2;S.busy=true;await volley(u,[byId(__e)],8);S.busy=false;return am-u.ammo}",ids[0]); must('rounds used',n,9); s=sorted(H.evaluate('()=>__s')); print('board shots',s); must('board pauses',[b-a>200 for a,b in zip(s,s[1:])],[False,False,True,False,False,True,False,False])
    print('split',H.evaluate("a=>[splitN(9,2,byId(a).g),splitN(6,2,byId(a).g),splitN(4,2,byId(a).g)].join(' | ')",ids[0]))
    # moving: shown as if standing; only a move that needs it makes you stand
    F0=F[0]
    def setup(st):
        r=H.evaluate("([a,st])=>{const u=byId(a);window.__p=window.__p||[u.x,u.y];[u.x,u.y]=__p;U.filter(e=>e.side==='e').forEach((e,i)=>{e.x=B.w-1;e.y=i});u.act=2;u.dash=0;u.care=false;u.drag=null;u.sup=0;u.pnd=0;S.contact=true;u.stance=st;u.mv=mvMax(u);S.mode='move';S.busy=false;S.zoning=S.nade=S.cone=null;S.gf=null;vis();ui();NET.tick&&NET.tick(1);return[mvMax(u),stand(u),farthest(u)]}",[ids[0],st])
        g.wait_for_timeout(900); F0.evaluate("()=>{if(document.querySelector('#fc [data-fcx]'))document.querySelector('#fc [data-fcx]').click();S.mode='move';vis();draw()}"); return r
    must('Move as on the sheet',E(SH[0],"(()=>{const p=state.posture;state.posture='standing';saveAndRender();const n=+document.getElementById('effective-move-spaces').textContent;state.posture=p;saveAndRender();return n})()"),H.evaluate("a=>stand(byId(a))",ids[0]))
    setup('crouched'); print('after a dash',H.evaluate("a=>{const u=byId(a),o=[mvMax(u),stand(u)];dash(u);o.push(u.mv,getsUp(u));return o}",ids[0]))
    for st in('prone','crouched'):
        lo,hi,far=setup(st); g.wait_for_timeout(1500); print(st,'own',lo,'standing',hi,'farthest',far)
        must('shown on the player screen',F0.evaluate("()=>{const u=S.sel,o=[0,0,0];RCH.forEach((d,k)=>{if(d)o[band(u,d)]=Math.max(o[band(u,d)],d)});return o}")[0],hi)
        for want,kind,up in((lo,'move',False),(lo+1,'move',True),(hi,'move',True),(hi+lo+1 if st=='prone' else hi+1,'dash',st=='prone'),(2*hi,'dash',True)):
            setup(st); h=F0.evaluate("d=>{for(const[k,v]of RCH)if(v===d){const x=k%B.w;return[x,(k-x)/B.w]}return null}",want)
            if not h: print('no square',want); continue
            k=F0.evaluate("h=>{const u=S.sel;u.nocare=true;const k=moveKind(u,h).k;u.nocare=false;go(h,null,null,'fast');return k}",h); g.wait_for_timeout(1000)
            for _ in range(40):
                if not H.evaluate("()=>S.busy"): break
                g.wait_for_timeout(200)
            q=[k]+H.evaluate("([a,h])=>{const u=byId(a),o=[u.stance,u.act,u.mv,u.x===h[0]&&u.y===h[1]];return o}",[ids[0],h])
            left=(hi if up else lo)*(2 if kind=='dash' else 1)-want
            if kind=='dash' and not up: left=2*lo-want
            must('%s %d SP'%(st,want),q,[kind,'standing' if up else st,1 if kind=='dash' else 2,left,True])
    # not your turn: nothing changes anywhere
    H.evaluate("()=>{S.now=U.find(q=>q.side==='e');S.sel=S.now;ui();NET.tick&&NET.tick(1)}"); g.wait_for_timeout(1500); a=ST(); press('prone'); must('out of turn',ST(),a)
    must('no errors',[x for x in er if 'decode audio' not in x],[])
    print('errors',er)
finally: hub.kill(); shutil.rmtree(T,ignore_errors=True)
sys.exit(0 if ok else 1)
