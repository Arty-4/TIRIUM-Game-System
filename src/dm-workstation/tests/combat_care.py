# treating wounds (pop-up on a teammate, Vitals tab of the sheet) and the DM/Player view switch. usage: combat_care.py <build folder> <place> 1 --npc
# the real thing: Dashboard, hub and two character sheets. usage: combat_board.py <build folder with page/dm.html and sheet.html> [place] [turns]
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
        c=b.new_context(viewport=kw.get('v',{'width':1500,'height':900})); g=c.new_page(); g.on('pageerror',log(n)); g.on('console',lambda m:er.append(n+' C '+m.text[:300]) if m.type=='error' and 'ERR_' not in m.text and '404' not in m.text and 'CORS' not in m.text else None); g.route(lambda u:u.startswith('https://'),lambda r:r.abort()); g.goto(u,wait_until='domcontentloaded',timeout=120000); return g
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
    g=SH[0]; f=F[0]; g.set_viewport_size({'width':1600,'height':900}); g.wait_for_timeout(500); toast=lambda q=None:g.evaluate("()=>[...document.querySelectorAll('#toast-container>*,.toast,[id*=toast]>*')].map(e=>e.innerText.replace(/\\s+/g,' ')).slice(-1)")
    HU="U.find(u=>u.id===%s)"%json.dumps(ids[0])
    H.evaluate("()=>{const u=%s,n=U.find(m=>m.ai&&m.side==='p');n.x=u.x+1;n.y=u.y;for(const q of[u,n]){const L=q.sol.st.limbs;L[8].cur=Math.round(L[8].max*.5);L[8].inj='Light Bleeding\\nMinor Laceration';LINK.show(q)}S.now=u;u.act=2;S.busy=false;vis();ui()}"%HU); g.wait_for_timeout(1800)
    # popup stays open
    xy=f.evaluate("()=>{const u=S.sel,m=U.find(q=>q.side==='p'&&q!==u&&Math.abs(q.x-u.x)+Math.abs(q.y-u.y)<=1);cam.z=44;lookAt(m);draw();const p=pr(px(m)+.5,py(m)+.5,0),r=cv.getBoundingClientRect();return [p[0]+r.left,p[1]+r.top]}"); fr=g.evaluate("()=>{const r=document.querySelector('#cbx iframe').getBoundingClientRect();return [r.left,r.top]}")
    g.mouse.click(fr[0]+xy[0],fr[1]+xy[1],button='right'); g.wait_for_timeout(500)
    for k in range(2):
        b=f.locator('#medw [data-kdo]:not([disabled])'); n=b.count(); b.nth(1 if k==0 else 0).click(); g.wait_for_timeout(3500); print('popup treat',n,'open after',f.evaluate("()=>!document.getElementById('medw').hidden"),H.evaluate("()=>{const n=U.find(m=>m.ai&&m.side==='p');return [n.sol.st.limbs[8].inj,n.sol.st.limbs[8].cur,%s.act]}"%HU))
    g.screenshot(path='/tmp/w/med2.png')
    # the Vitals tab: no actions, then with one
    g.click('#sheet-tabs-nav [data-tab=vitals]'); g.wait_for_timeout(400)
    def treat(lbl):
        E(g,"openExamineMed(...(()=>{for(const i of carriedContainers()){const c=slotRef(i);const k=(c&&c.supplies||[]).findIndex(x=>/IFAK/.test(x.name));if(k>=0)return [i,k]}})())"); g.wait_for_timeout(500)
        t=g.get_by_text('Treat injuries').first
        if not t.is_visible(): E(g,"window.__exT('act')"); g.wait_for_timeout(300)
        g.get_by_text('Treat injuries').first.click(); g.wait_for_timeout(400); a=g.locator('#mag-modal-body button',has_text='Apply').first; print(lbl,'apply',a.count(),a.get_attribute('onclick') if a.count() else '')
        a.click(); g.wait_for_timeout(2500)
    S1=lambda:[E(g,"JSON.stringify([state.limbs[8].inj,state.limbs[8].cur])"),H.evaluate("()=>{const u=%s;return [u.sol.st.limbs[8].inj,u.sol.st.limbs[8].cur,u.act,PL.items(u).filter(x=>/IFAK/.test(x.name)).map(x=>x.n)]}"%HU)]
    print('start',S1()); treat('no actions'); print(S1(),toast())
    H.evaluate("()=>{const u=%s;S.now=u;u.act=2;S.busy=false;ui()}"%HU); g.wait_for_timeout(1500); treat('two actions'); print(S1(),'on vitals tab',g.evaluate("!document.documentElement.classList.contains('cbx-on')"))
    E(g,"document.getElementById('modal-mag-manager').classList.add('hidden')"); g.evaluate("window.tiriumApp.openFireModal(true)"); g.wait_for_timeout(400); print('fire goes back',g.evaluate("document.documentElement.classList.contains('cbx-on')"))
    # DM's side
    dm.screenshot(path='/tmp/w/dm1.png'); dm.click('[data-w=board] [data-k=more]'); dm.wait_for_timeout(300); dm.screenshot(path='/tmp/w/dm2.png'); dm.click('[data-w=board] [data-k=more]')
    dm.click('[data-w=board] [data-v=pl]'); dm.wait_for_timeout(9000); dm.screenshot(path='/tmp/w/dm3.png')
    SP=lambda:[dm.query_selector('#cbspy').content_frame()] if dm.query_selector('#cbspy') else []
    def spy():
        L=SP(); return [x.evaluate("()=>[S.view,S.sel&&S.sel.name,U.length,NET.on,document.body.dataset.tab,U.filter(u=>u.side==='e'&&shown(u)).length,U.some(u=>u.side==='e'&&u.guns)]") for x in L]
    print('spy',spy()); 
    if SP(): SP()[0].evaluate("()=>{NET.ask({k:'end'})}"); dm.wait_for_timeout(600); print('cannot act, still his turn',H.evaluate("()=>S.now===%s"%HU))
    dm.select_option('[data-w=board] [data-v=who]',index=1); dm.wait_for_timeout(1500); print('other',spy())
    H.evaluate("()=>{const u=%s;u.x+=1;vis();ui()}"%HU); dm.wait_for_timeout(1200); print('follows',H.evaluate("()=>%s.x"%HU),SP()[0].evaluate("()=>%s.x"%HU))
    dm.click('[data-w=board] [data-v=dm]'); dm.wait_for_timeout(500); H.locator('[data-dmoff]').click(); dm.wait_for_timeout(800); dm.screenshot(path='/tmp/w/dm4.png')
    print('errors',[e for e in er if 'decode' not in e][:6])

finally: hub.kill(); shutil.rmtree(T,ignore_errors=True)
