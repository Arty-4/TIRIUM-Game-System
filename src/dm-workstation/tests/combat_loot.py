# alone at the Dashboard: a fight ends by itself, End combat, settings are kept, the bodies become loot, and a player takes it. usage: combat_loot.py <build folder> [place]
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
    dm=page('dm','file://'+os.path.abspath(rel+'/page/dm.html')); dm.wait_for_timeout(2500); dm.keyboard.press('x'); dm.wait_for_timeout(2500)
    E=lambda g,c:g.evaluate('c=>__E(c)',c); fr=lambda:[f for f in dm.frames if f.url.startswith('blob:')][-1]
    dm.evaluate("WK.open('board')"); dm.wait_for_timeout(4500); H=fr(); BAR="()=>[...document.querySelectorAll('[data-w=board] button[data-k]')].filter(b=>b.offsetParent).map(b=>b.textContent)"
    print('bar at set-up',dm.evaluate(BAR))
    # settings the way he sets them
    H.evaluate("(l)=>{const q=(s,v)=>{const e=document.querySelector(s);e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}))};q('#sL',l);q('#sF','cn');q('#sR','veteran');q('#sQ','5');DM.nade='let';DM.diff='hard';}",lay); H.evaluate("()=>{BHV.set('nade',2);BHV.set('aggr',.9);localStorage.setItem('cb_dm',JSON.stringify(DM))}"); dm.wait_for_timeout(1500); print('kept in the campaign',dm.evaluate("Object.keys(S.boardSet||{})"))
    dm.reload(wait_until='domcontentloaded'); dm.wait_for_timeout(5000); dm.evaluate("WK.open('board')"); dm.wait_for_timeout(4500); H=fr(); print('after a restart',H.evaluate("()=>[S.lay,S.fac,S.rank,S.en,DM.nade,DM.diff,BHV.val('nade'),BHV.val('aggr'),document.querySelector('#sF').value]"))
    H.evaluate("()=>$('#play').click()"); dm.wait_for_timeout(3000); H.evaluate("()=>INI.click('go')"); dm.wait_for_timeout(1500); print('bar in a solo fight',dm.evaluate(BAR),dm.evaluate("document.querySelector('[data-w=board] span').textContent"))
    dm.click('[data-w=board] [data-v=pl]'); dm.wait_for_timeout(1500); dm.screenshot(path='/tmp/cb_soloview.png'); print('player view',H.evaluate("()=>[S.view,U.filter(u=>u.side==='e'&&shown(u)).length]")); dm.click('[data-w=board] [data-v=dm]'); dm.wait_for_timeout(900); print('dm view',H.evaluate("()=>[S.view,U.filter(u=>u.side==='e'&&shown(u)).length]")); dm.click('[data-w=board] [data-v=pl]'); dm.wait_for_timeout(500)
    dm.click('[data-w=board] [data-k=end]'); dm.wait_for_timeout(1500); print('ended by hand',H.evaluate("()=>[!$('#setup').hidden,SN.on]"),dm.evaluate(BAR))
    H.evaluate("()=>$('#play').click()"); dm.wait_for_timeout(3000); H.evaluate("()=>INI.click('go')"); dm.wait_for_timeout(800)
    H.evaluate("()=>{U.filter(u=>u.side==='e').forEach((u,i)=>{const L=u.sol.st.limbs;L[i%2?5:6].cur=0;u.hp=0;u.dead=true});over();ui()}"); dm.wait_for_timeout(1500); print('ends by itself',H.evaluate("()=>document.getElementById('ovr').innerText.replace(/\\s+/g,' ')")); dm.screenshot(path='/tmp/cb_solo.png')
    H.evaluate("()=>document.querySelector('[data-ovr=loot]').click()"); dm.wait_for_timeout(1500); dm.screenshot(path='/tmp/cb_loot.png')
    W="()=>{const L=lmS(),o={};L.items.forEach(i=>{const c=i.spec.c+(/ Box/.test(i.lbl)?' box':'');o[c]=(o[c]||0)+1});return[L.fields.map(f=>f.n+' '+f.w+'x'+f.h),o,L.items.map(i=>i.lbl+(i.spec.q>1?' x'+i.spec.q:'')).slice(0,60),L.items.filter(i=>!lmIco(i.spec)).map(i=>i.lbl)]}"
    for q in dm.evaluate(W): print('  ',q)
    dm.evaluate("()=>{ACT.flmake()}"); print('again',dm.evaluate("lmS().items.length"),dm.evaluate("(()=>{const L=lmS();let n=0;L.items.forEach(a=>L.items.forEach(b=>{if(a!==b&&a.f===b.f&&a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h)n++}));L.fields.forEach(a=>{L.items.filter(i=>i.f===a.id).forEach(i=>{if(i.x+i.w>a.w||i.y+i.h>a.h)n+=1000})});return n})()"),'overlaps')
    H.evaluate("()=>document.querySelector('[data-ovr=end]').click()"); dm.wait_for_timeout(1200); print('bar after',dm.evaluate(BAR))
    # one player takes things
    g=page('sheet','file://'+T+'/sheet.html'); g.wait_for_timeout(2500); g.evaluate("d=>{window.__d=d}",R[2]['data']); g.evaluate("c=>__E(c)","(()=>{switchCharacter(libAddRaw(window.__d));const c=mgCfg();c.addr='http://127.0.0.1:47300';c.auto=0;mgSetCfg(c);MG.net='ok'})();0"); g.wait_for_timeout(5000)
    dm.evaluate("()=>{const L=lmS();MG.peers.forEach(p=>L.to[p.cid]=1);WK.open('lm');ACT.lmopen()}"); g.wait_for_timeout(3000); g.screenshot(path='/tmp/cb_loot_sheet.png')
    print('sheet sees',E(g,"[__lootmenu.st.cur&&__lootmenu.st.cur.items.length,__lootmenu.st.cur&&__lootmenu.st.cur.items.filter(o=>!lootResolve(o.sp)).map(o=>o.n)]"),'money before',E(g,"JSON.stringify(cashAll())"))
    want=dm.evaluate("()=>['cash','helmets','weapons','mags','ammo','plates','carriers'].map(c=>lmS().items.find(i=>i.spec.c===c)).filter(Boolean).map(i=>[i.id,i.spec.c,i.lbl])")
    for i,c,l in want:
        E(g,"(()=>{const x=window.__mgx;return x.fetch('/reply?cid='+encodeURIComponent(x.cid())+'&name=t',{method:'POST',headers:{'Content-Type':'text/plain'},body:JSON.stringify({type:'lootclaim',id:'z'+Math.random(),rid:'r'+Math.random(),lid:__lootmenu.st.cur.lid,item:'%s',qty:99999999})}).then(()=>0)})()"%i); g.wait_for_timeout(1800)
        print('  took',c,'|',l,'|',E(g,"(()=>{const h=__lootmenu.hand().slice(-1)[0];return h?JSON.stringify([h.it.name,h.it.kind,h.it.qty,h.it.data&&h.it.data.n,h.it.data&&h.it.data.wr,h.it.data&&h.it.data.dur,h.it.data&&h.it.data.current,h.it.data&&h.it.data.AmmoCur,h.it.data&&String(h.it.data.AmmoType).slice(0,20)]):''})()"))
    print('in hand',E(g,"JSON.stringify(__lootmenu.hand().map(h=>[h.it.name,h.it.data&&h.it.data.wr&&h.it.data.wr.main]))")); print('money after',E(g,"JSON.stringify(cashAll())"),'left',dm.evaluate("lmS().items.length")); g.screenshot(path='/tmp/cb_loot_sheet2.png')
    print('errors',er[:6])
finally: hub.kill(); shutil.rmtree(T,ignore_errors=True)
