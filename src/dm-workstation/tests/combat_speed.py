# how smoothly the enemies play on the DM's computer with players connected, processor slowed down. usage: combat_speed.py <build folder> [place] [times slower]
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
    slow=float(sys.argv[3]) if len(sys.argv)>3 else 4
    dm.context.new_cdp_session(dm).send('Emulation.setCPUThrottlingRate',{'rate':slow}); s=dm.context.new_cdp_session(H); s.send('Emulation.setCPUThrottlingRate',{'rate':slow}); s.send('Profiler.enable'); s.send('Profiler.setSamplingInterval',{'interval':1000})
    H.evaluate("""()=>{let s=4242;Math.random=()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};DM.full='1';DM.down='';S.contact=true;U.forEach(u=>{if(isPl(u))(l=>{for(const k in l)l[k].cur=l[k].max=9999})(u.sol.st.limbs);if(u.side==='e')live('p').forEach(p=>{try{MIND.learnSaw(u,p)}catch(e){}})});window.LT=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>LT.push(Math.round(e.duration)))).observe({entryTypes:['longtask']});window.FR=[];let l0=performance.now();const fr=()=>{const t=performance.now();if(cur()&&cur().side==='e')FR.push(t-l0);l0=t;requestAnimationFrame(fr)};fr();window.TT=[];const a=turnAI;turnAI=async function(u){const t=performance.now();try{return await a(u)}finally{TT.push(Math.round(performance.now()-t))}};const as=NET.asks;NET.asks=()=>false;DM.opp=0}""")
    s.send('Profiler.start'); t0=time.time()
    while time.time()-t0<32: dm.wait_for_timeout(250); H.evaluate("()=>{if(cur()&&cur().side==='p'&&!S.busy&&!S.over)endTurn()}")
    P=s.send('Profiler.stop')['profile']; N={n['id']:n for n in P['nodes']}; par={c:n['id'] for n in P['nodes'] for c in n.get('children',[])}; tot={}; own={}
    for k,sid in enumerate(P['samples']):
        d=P['timeDeltas'][k]/1000; n=sid; seen=set(); f=N[n]['callFrame']; q=f['functionName']+' '+f['url'][-14:]+':'+str(f['lineNumber']+1)+':'+str(f['columnNumber']); own[q]=own.get(q,0)+d
        while n is not None:
            f=N[n]['callFrame']; q=f['functionName']+' '+f['url'][-14:]+':'+str(f['lineNumber']+1)+':'+str(f['columnNumber'])
            if q not in seen: seen.add(q); tot[q]=tot.get(q,0)+d
            n=par.get(n)
    R1=H.evaluate("()=>{const f=FR.slice().sort((a,b)=>a-b);return{turns:TT,round:S.round,over:S.over,frames:f.length,half:Math.round(f[f.length>>1]),p95:Math.round(f[Math.floor(f.length*.95)]),worst:Math.round(f[f.length-1]),long:LT.length,sum:LT.reduce((a,b)=>a+b,0),top:LT.sort((a,b)=>b-a).slice(0,8)}}"); print(R1)
    if '-v' in sys.argv: print('OWN'); [print('  ',round(v),k) for k,v in sorted(own.items(),key=lambda x:-x[1])[:22]]; print('TOTAL'); [print('  ',round(v),k) for k,v in sorted(tot.items(),key=lambda x:-x[1])[:50]]
    print('errors',er)
finally: hub.kill(); shutil.rmtree(T,ignore_errors=True)
