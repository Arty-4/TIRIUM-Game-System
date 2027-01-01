# a right click closes the menu again; Enter confirms: moving, watching, firing, a shot he is asked about. usage: combat_keys.py <build folder> [place]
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
    g,f=SH[0],F[0]; i0=json.dumps(ids[0])
    def turn(): H.evaluate("()=>{const u=U.find(u=>u.id===%s);S.now=u;u.act=2;u.mv=mvMax(u);u.zone=null;S.busy=false;U.forEach(q=>{if(q.side==='e'){q.act=0;q.mv=0;q.zone=null;q.rx=1;q.sup=1}});vis();ui()}"%i0); g.wait_for_timeout(1000)
    turn(); box=g.evaluate("()=>{const r=document.querySelector('#cbx iframe').getBoundingClientRect();return[r.x,r.y]}")
    def sq(n,skip=0): return f.evaluate("""([n,skip])=>{const u=S.sel,r=cv.getBoundingClientRect();for(const[k,v]of RCH){if(v!==n)continue;const x=k%B.w,y=(k-x)/B.w,p=pr(x+.5,y+.5),X=p[0]+r.left,Y=p[1]+r.top,h=cellAt(...p);if(h[0]!==x||h[1]!==y||document.elementFromPoint(X,Y)!==cv||PL.doorAt(u,p)||U.some(q=>q.x===x&&q.y===y))continue;if(skip-->0)continue;return[x,y,X,Y]}}""",[n,skip])
    def click(q): g.mouse.move(box[0]+q[2],box[1]+q[3]); g.wait_for_timeout(120); g.mouse.down(); g.mouse.up(); g.wait_for_timeout(500)
    def rc(q): g.mouse.click(box[0]+q[2],box[1]+q[3],button='right'); g.wait_for_timeout(300)
    M=lambda:f.evaluate("()=>[!$('#cmenu').hidden,!$('#fc').hidden,(q=>!!q&&!q.hidden&&q.innerText)($('#askq'))]"); Z="()=>{const u=S.sel;return[u.x,u.y,u.act,!!u.zone,u.g.am]}"
    q=sq(2); rc(q); print('right click',M()); g.screenshot(path='/tmp/cb_menu.png'); rc(q); print('again',M()); rc(q); f.locator('#cmenu .ban').click(button='right'); g.wait_for_timeout(300); print('on the menu',M()); rc(q); f.click('#cmenu [data-cmx]'); g.wait_for_timeout(300); print('cross',M()); rc(q); g.keyboard.press('Escape'); g.wait_for_timeout(300); print('escape',M())
    print('before',f.evaluate(Z)); click(q); print('picked',M()); g.keyboard.press('Enter'); g.wait_for_timeout(2500); print('enter: moved',f.evaluate(Z))
    turn(); q=sq(2); rc(q); f.click('#cmenu [data-cm=watch]'); g.wait_for_timeout(300); click(q); print('watch',M()); g.evaluate("()=>{document.activeElement.blur();focus()}"); g.keyboard.press('Enter'); g.wait_for_timeout(1500); print('enter in the header: watching',f.evaluate(Z))
    turn(); H.evaluate("()=>{const u=byId(%s),e=U.find(q=>q.side==='e');for(const d of[[2,0],[0,2],[-2,0],[0,-2],[1,1],[-1,1],[1,-1],[-1,-1],[3,0],[0,3]]){e.x=u.x+d[0];e.y=u.y+d[1];const c=B.at(e.x,e.y);if((!c||c.pass)&&sees(u,e))break}e.hp=e.max;vis();ui()}"%i0); g.wait_for_timeout(1000)
    e=f.evaluate("()=>{const e=U.find(q=>q.side==='e'&&shown(q)&&q.hp>0);if(!e)return null;PL.openFC(e.id);return e.id}"); g.wait_for_timeout(500); print('fire control',e,M(),f.evaluate(Z)); f.evaluate("()=>{const r=$('#fcn');r&&r.focus()}"); g.keyboard.press('Enter'); g.wait_for_timeout(2500); print('enter: fired',f.evaluate(Z))
    a=f.evaluate(Z); f.click('#endw [data-act=nv]') if f.evaluate("()=>!!document.querySelector('#endw [data-act=nv]')") else 0; c0=H.evaluate("()=>S.now&&S.now.id"); g.keyboard.press('Enter'); g.wait_for_timeout(500); print('enter with nothing open: same turn',H.evaluate("()=>S.now&&S.now.id")==c0)
    H.evaluate("()=>{const u=byId(%s),e=U.find(q=>q.side==='e');window.__an=undefined;NET.askPl(u,e,'steps out in front of you').then(v=>window.__an=v)}"%i0); g.wait_for_timeout(1200); f.locator('#ask [data-r=y]').click(); g.wait_for_timeout(500); print('asked',M(),f.evaluate("()=>[!!PL.rx,$('#fc .rl b')&&$('#fc .rl b').innerText,$('#fc [data-go]')&&!$('#fc [data-go]').disabled]")); g.screenshot(path='/tmp/cb_rx.png'); g.keyboard.press('Enter'); g.wait_for_timeout(700); print('enter: answered',H.evaluate("()=>JSON.stringify(window.__an)"))
    H.evaluate("()=>{U.forEach(u=>{if(isPl(u))u.nvOn=false})}")
    turn(); q=f.evaluate('''()=>{const u=S.sel,r=cv.getBoundingClientRect();let b=null;for(const[k,v]of RCH){if(!v)continue;const x=k%B.w,y=(k-x)/B.w,c=tv(x+.5,y+.5);if(U.some(q=>q.x===x&&q.y===y)||!coverAt([x,y]).length)continue;let n=0;eds().forEach(([a,b2,c2,d,o])=>{if(!o.tall||o.glass)return;const w=tv((a+c2)/2,(b2+d)/2),e=w[0]+w[1]-c[0]-c[1];if(e>.2&&e<2.5&&Math.abs(w[0]-w[1]-c[0]+c[1])<1.15)n++});const p=pr(x+.5,y+.5);if(p[0]<350||p[0]>1000||p[1]<150||p[1]>600)continue;if(!b||n>b[4])b=[x,y,p[0]+r.left,p[1]+r.top,n,coverTxt([x,y])]}return b}'''); print('behind a wall',q)
    f.evaluate('q=>{S.hov=null;draw()}',q); g.wait_for_timeout(500); g.screenshot(path='/tmp/cb_mk0.png'); f.evaluate("q=>{ASK.want([q[0],q[1]],pr(q[0]+.5,q[1]+.5),null)}",q); g.wait_for_timeout(700); print('marked',f.evaluate("()=>[MKD,ASK.on,$('#askq').innerText]")); g.screenshot(path='/tmp/cb_mk1.png'); g.keyboard.press('Escape'); g.wait_for_timeout(500); print('gone',f.evaluate("()=>MKD")); g.screenshot(path='/tmp/cb_mk2.png')
    C="()=>[Math.round(cam.x),Math.round(cam.y),PANK.size]"
    for foc in('board','header'):
        (f if foc=='board' else g).evaluate("()=>{document.activeElement&&document.activeElement.blur();focus()}")
        for k in('d','ArrowLeft','w','ArrowDown'): c0=f.evaluate(C); g.keyboard.down(k); g.wait_for_timeout(400); g.keyboard.up(k); g.wait_for_timeout(150); c1=f.evaluate(C); print('camera',foc,k,c1[0]-c0[0],c1[1]-c0[1],'held',c1[2])
    H.evaluate("()=>{const u=byId(%s),e=U.find(q=>q.side==='e'&&q.hp>0);e.x=0;e.y=0;u.g.am=u.ammo=20;window.__an=undefined;NET.askPl(u,e,'walks into the line you are watching').then(v=>window.__an=v)}"%i0); g.wait_for_timeout(1200); f.locator('#ask [data-r=y]').click(); g.wait_for_timeout(500); print('hidden from his side: fire control',f.evaluate("()=>[sees(S.sel,byId(PL.rx.e))?1:0,$('#fc').hidden,$('#fc .rl b').innerText]")); f.evaluate("()=>{const r=$('#fcn');if(r){r.value=2;r.dispatchEvent(new Event('input'))}}"); f.click('#fc [data-go]'); g.wait_for_timeout(600); print('answer',H.evaluate("()=>JSON.stringify(window.__an)"))
    # an enemy crosses the line: he waits where he was seen, is shot at, and then goes on to where he was going
    print('crosses',H.evaluate("""()=>{const w=byId(ID0),e=U.find(q=>q.side==='e'&&!q.gone&&!q.quit);U.forEach(q=>{q.zone=null;q.rx=1;q.sup=0});let b=null;for(let n=0;n<B.w*B.h&&!b;n++){const wx=n%B.w,wy=(n-wx)/B.w;if(n&&(B.at(wx,wy)||U.some(q=>q.x===wx&&q.y===wy)))continue;if(n){w.x=wx;w.y=wy}for(let r=3;r<9&&!b;r++)for(const[i,j]of[[1,0],[0,1],[-1,0],[0,-1]]){const x=w.x+i*r,y=w.y+j*r,ok=k=>{const X=x+(j?k:0),Y=y+(i?k:0);return B.in(X,Y)&&!B.at(X,Y)&&!U.some(q=>q!==e&&q.x===X&&q.y===Y)&&(k===-1||!WRECK.edge(WRECK.between([x+(j?k-1:0),y+(i?k-1:0)],[X,Y])))};if(ok(-1)&&ok(0)&&ok(1)&&ok(2)&&open(w,x,y)&&(e.x=x,e.y=y,e.stance='standing',sees(w,e))){b=[x,y,i,j];break}}}if(!b)return'no place';const[x,y,i,j]=b,at=k=>[x+(j?k:0),y+(i?k:0)];S.round++;w.zone={to:[x+.5,ry(y)+.5],w:.25};w.rxd={};w.rx=0;w.stun=0;w.ammo=w.g.am=20;[e.x,e.y]=at(-1);e.hp=e.max=900;e.stun=0;(l=>{for(const k in l){l[k].cur=l[k].max=9999;l[k].inj=''}})(e.sol.st.limbs);e.ev=40;e.sup=0;e.vis=false;window.GOAL=at(2);S.busy=true;ui();window.DONE=0;walk(e,[at(0),at(1),at(2)]).then(()=>{DONE=1;S.busy=false;ui()});window.EE=e;return[b,GOAL]}""".replace('ID0',i0))); g.wait_for_timeout(1700)
    PO="()=>[EE.x,EE.y,DONE,byId(%s).g.am]"%i0; f.locator('#ask [data-r=y]').click(); g.wait_for_timeout(500); print('waits',H.evaluate(PO),'player sees them there',f.evaluate("()=>{const e=PL.rx&&byId(PL.rx.e);return e&&[e.x,e.y,shown(e)]}")); g.screenshot(path='/tmp/cb_rx.png'); g.wait_for_timeout(1500); print('still waits',H.evaluate(PO)); f.click('#fc [data-go]'); g.wait_for_timeout(1000); print('a second later',H.evaluate(PO)); g.wait_for_timeout(4500); print('then',H.evaluate(PO),H.evaluate("()=>[EE.hp,EE.quit,EE.gone,EE.stun,EE.sup,EE.act,S.aiT,S.hand,[...document.querySelectorAll('#log *')].map(e=>e.textContent).slice(0,6)]"),'goal',H.evaluate("()=>GOAL"))
    # the free move stays, whatever comes first: shots, a kill, a grenade, a wrong key
    MV="()=>[S.sel.act,S.sel.mv,S.mode,RCH.size,!$('#fc').hidden]"
    def foe(hp): H.evaluate("(hp)=>{const u=byId(%s);S.gf=null;U.forEach(q=>{q.zone=null});u.ammo=u.g.am=20;const e=EE;e.hp=hp;e.max=Math.max(hp,8);e.dead=false;e.quit=false;e.gone=false;if(hp>100){(l=>{for(const k in l){l[k].cur=l[k].max=9999;l[k].inj=''}})(e.sol.st.limbs);e.ev=40;}if(!sees(u,e))for(const[i,j]of[[2,0],[0,2],[-2,0],[0,-2]]){const c=B.at(u.x+i,u.y+j);if(B.in(u.x+i,u.y+j)&&!c){e.x=u.x+i;e.y=u.y+j;if(sees(u,e))break}}vis();ui()}"%i0,hp); g.wait_for_timeout(700)
    def mvto():
        q=sq(1) or sq(2)
        if not q: return 'no square to click'
        a=f.evaluate("()=>[S.sel.x,S.sel.y]"); click(q); g.keyboard.press('Enter'); g.wait_for_timeout(1800); return [a,f.evaluate("()=>[S.sel.x,S.sel.y,S.sel.act,S.sel.mv]")]
    turn(); H.evaluate("()=>{window.EE=U.find(q=>q.side==='e'&&q!==EE&&!outU(q))||EE}") if H.evaluate('()=>EE.hp<=0') else 0; foe(900); f.evaluate("()=>PL.openFC(EEid)".replace('EEid',json.dumps(H.evaluate('()=>EE.id')))); g.wait_for_timeout(300); g.keyboard.press('Enter'); g.wait_for_timeout(3500); print('one shot',f.evaluate(MV)); g.keyboard.press('Enter'); g.wait_for_timeout(3500); print('two shots, no action left',f.evaluate(MV),'moves',mvto())
    turn(); foe(1); H.evaluate("()=>{EE.ev=0}"); f.evaluate("()=>PL.openFC(%s)"%json.dumps(H.evaluate('()=>EE.id'))); g.wait_for_timeout(300)
    for _ in range(2):
        if f.evaluate("()=>!$('#fc').hidden"): g.keyboard.press('Enter'); g.wait_for_timeout(3500)
    print('target down',H.evaluate('()=>EE.hp'),f.evaluate(MV),'moves',mvto()); g.keyboard.press('4'); g.wait_for_timeout(400); print('wrong key',f.evaluate(MV))
    turn(); me=lambda:f.evaluate("()=>{const r=cv.getBoundingClientRect(),p=pr(S.sel.x+.5,S.sel.y+.5);return[0,0,p[0]+r.left,p[1]+r.top]}"); RG=lambda:f.evaluate("()=>!$('#ring').hidden")
    R1=[]
    for _ in range(4): click(me()); R1.append(RG())
    print('wheel: click yourself 4 times',R1); click(me()); rc(me()); print('right click closes it',RG()); click(me()); g.keyboard.press('Escape'); g.wait_for_timeout(300); print('escape',RG())
    print('errors',er)
finally: hub.kill(); shutil.rmtree(T,ignore_errors=True)
