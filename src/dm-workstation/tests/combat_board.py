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
        if '--ubgl' in sys.argv and i==2:  # an M203 under his rifle, and rounds for it
            g.evaluate("c=>__E(c)","(()=>{const w=lootCatMake('weapons','Colt M4A1');EQUIP_SLOTS.pri.clear();EQUIP_SLOTS.pri.set(w.data);const m=lootCatMake('weapons','M203 Grenade Launcher');m.data.AmmoCur=1;state.stash.push(Object.assign({qty:1,cost:0},m));attachFromStash(state.stash.length-1,'pri');addStackable('ammo','40x46mm Fragmentation Grenade',3,3);UBGL.on('pri');saveAndRender()})();0"); print('launcher up',g.evaluate("c=>__E(c)","JSON.stringify([state.priName,state.priAmmoCur])"))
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
    same="()=>JSON.stringify(U.filter(isPl).map(u=>[u.id,u.x,u.y,u.stance,Math.ceil(u.hp),u.ammo,u.act]))"; lat=[]
    for t in range(turns):
        w=None
        for i in range(120):
            st=H.evaluate("()=>[S.over,S.busy,S.now&&S.now.id,!$('#ask').hidden]")
            if st[3]: H.evaluate("()=>{const q=$('#ask').querySelector('[data-r=\"y\"],[data-r=\"ok\"],button');q&&q.click()}")
            if st[0]: break
            if not st[1] and st[2] in ids: w=ids.index(st[2]); break
            dm.wait_for_timeout(300)
        if w is None: print('stop',st); break
        dm.wait_for_timeout(900); r=F[w].evaluate("""async()=>{const wt=ms=>new Promise(r=>setTimeout(r,ms)),u=S.sel,L=[];const idle=async()=>{const t=performance.now();for(let i=0;i<150&&S.busy;i++)await wt(40);const d=performance.now()-t;await wt(400);for(let i=0;i<100&&S.busy;i++)await wt(100);return Math.round(d)};
          if(u.hp<=0||cur()!==u)return ['not up',0];vis();const c=[...RCH].filter(q=>q[1]>1&&q[1]<=u.mv&&free0(q[0]%B.w,Math.floor(q[0]/B.w),u));let ms=0;if(c.length){const k=c[Math.floor(Math.random()*c.length)][0],h=[k%B.w,Math.floor(k/B.w)];const t0=performance.now(),x0=u.x+','+u.y;go(h,null,null);for(let i=0;i<200&&u.ax==null&&x0===u.x+','+u.y;i++)await wt(10);ms=Math.round(performance.now()-t0);await idle();L.push('moved to '+[u.x,u.y])}
          const e=U.find(e=>e.side==='e'&&!outU(e)&&shown(e)&&sees(u,e));if(e&&u.act){const a=u.ammo;PL.openFC(e.id);const q=document.querySelector('#fc [data-go]');if(q){q.click();await idle();L.push('fired '+a+'->'+u.ammo)}}document.querySelector('#end').click();await wt(500);return [L.join(', '),ms]}"""); lat.append(r[1]); print(t,'player',w,r)
        if t==1: SH[w].screenshot(path='/tmp/cb_player.png'); dm.screenshot(path='/tmp/cb_dm.png')
    # a player's sheet is closed and opened again, then the DM's Dashboard is
    def board(g):
        for _ in range(60):
            g.wait_for_timeout(400); q=[f for f in g.frames if f.url.startswith('blob:')]
            try:
                if q and q[-1].evaluate("()=>typeof NET!=='undefined'&&NET.on"): return q[-1]
            except Exception: pass
    if '--drop' in sys.argv:
        g=SH[0]; g.reload(wait_until='domcontentloaded'); g.wait_for_timeout(3500); E(g,"MG.net='ok';0"); f=board(g); print('player back',bool(f)); F[0]=f or F[0]; dm.wait_for_timeout(1500)
        k0=H.evaluate("()=>JSON.stringify([S.round,U.map(u=>[u.id,u.x,u.y,Math.ceil(u.hp),u.ammo]),B.objs.length,Object.keys(B.holes).length])"); dm.wait_for_timeout(2500); dm.reload(wait_until='domcontentloaded'); dm.wait_for_timeout(2500); dm.keyboard.press('x'); dm.wait_for_timeout(3000); dm.evaluate("WK.open('board')"); dm.wait_for_timeout(5000)
        print('saved fight offered',dm.evaluate("(()=>{const b=document.querySelector('[data-w=board] [data-k=go]');return b.style.display==='none'?'no':b.textContent})()")); dm.evaluate("document.querySelector('[data-w=board] [data-k=go]').click()"); dm.wait_for_timeout(4000); H=[f for f in dm.frames if f.url.startswith('blob:')][-1]; k1=H.evaluate("()=>JSON.stringify([S.round,U.map(u=>[u.id,u.x,u.y,Math.ceil(u.hp),u.ammo]),B.objs.length,Object.keys(B.holes).length])"); print('same fight',k0==k1,'' if k0==k1 else k0[:300]+' | '+k1[:300]); 
        if k0!=k1: print(' before',k0[:400]); print(' after ',k1[:400])
        F=[board(g) or F[i] for i,g in enumerate(SH)]; dm.wait_for_timeout(1500); print('now',H.evaluate("()=>[S.now&&S.now.name,S.busy,S.over]"))
    H.evaluate("()=>{S.pause=true}")  # the computer's turns stop, so both sides can be compared
    for i in range(60):
        dm.wait_for_timeout(300); h=H.evaluate(same)
        if all(h==f.evaluate(same) for f in F): break
    print('screens match',all(h==f.evaluate(same) for f in F),'' if all(h==f.evaluate(same) for f in F) else [h]+[f.evaluate(same) for f in F]); H.evaluate("()=>{S.pause=false}")
    for i,g in enumerate(SH):
        dm.wait_for_timeout(300); a=F[i].evaluate("()=>{const u=S.sel;return[u.guns.map(g=>g.am),Object.values(u.sol.st.limbs).map(l=>l.cur+(l.inj?'*':'')),u.stance]}"); c=E(g,"JSON.stringify([[state.priAmmoCur,state.secAmmoCur],[5,6,7,8,9,10,11].map(r=>state.limbs[r].cur+(state.limbs[r].inj?'*':'')),state.posture])"); print('sheet has it',json.loads(c)==a,a if json.loads(c)==a else (a,c))
    if '--ubgl' in sys.argv:
        i=0; H.evaluate("(i)=>{const u=byId(i);S.busy=false;S.run++;S.over='';live('e').forEach(e=>{e.zone=null;e.ammo=0});S.now=u;S.hand=null;S.gf=null;S.live=true;u.act=2;u.mv=mvMax(u);$('#ask').hidden=true;S.sel=u;ui()}",ids[i]); dm.wait_for_timeout(1500)
        print('launcher on the board',F[i].evaluate("()=>[...document.querySelectorAll('.ubg')].map(x=>x.innerText)")); F[i].evaluate("()=>document.querySelector('[data-gl]').click()"); dm.wait_for_timeout(500)
        print('fired',F[i].evaluate("""async()=>{const u=S.sel,m=S.nade;let h=null;for(let r=16;r>7&&!h;r--)for(let X=0;X<B.w&&!h;X++)for(let y=0;y<BH();y++)if(!B.at(X,y)&&Math.abs(BOARD.dist(u,{x:X,y})-r)<1&&open(u,X,y)){h=[X,y];break}if(!h)return'no room';go(h,null,null);await new Promise(r=>setTimeout(r,5000));return[m,h,S.nade,u.act,[...document.querySelectorAll('.ubg')].map(x=>x.innerText)]}"""))
        F[i].evaluate("()=>document.querySelector('[data-glr]').click()"); dm.wait_for_timeout(2500); dm.wait_for_timeout(3000); print('loaded',F[i].evaluate("()=>[...document.querySelectorAll('.ubg')].map(x=>x.innerText)"),'sheet',E(SH[i],"JSON.stringify([state.priName,state.priUb,looseTypesFor('40x46mm')])"))
    if '--gear' in sys.argv:
        def up(i): H.evaluate("(i)=>{const u=byId(i);S.busy=false;S.run++;S.over='';live('e').forEach(e=>{e.zone=null});S.now=u;S.hand=null;S.gf=null;S.live=true;u.act=2;u.mv=mvMax(u);$('#ask').hidden=true;S.sel=u;ui()}",i); dm.wait_for_timeout(1500)
        def kit(g): return E(g,"JSON.stringify([].concat(...[].concat(state.gearSlots,(state.front||{}).grids||[]).map(c=>(c.supplies||[]).concat(c.mags||[]).map(x=>(x.name||x.caliber)+':'+x.current))))")
        i=0; H.evaluate("(i)=>{const u=byId(i),q=LINK.ask(u,[{dmg:9,type:'b',expo:'open',mat:0,noap:0,d:15,row:'8'}]);LINK.commit(q);u.hp<1&&(u.hp=1);live('e').forEach(e=>e.g&&(e.ammo=0))}",ids[i]); up(ids[i]); print('before',kit(SH[i]))
        print('throw, then treat',F[i].evaluate("""async()=>{const wt=ms=>new Promise(r=>setTimeout(r,ms)),u=S.sel,L=[],B1=d=>{const b=document.createElement('button');Object.assign(b.dataset,d);document.body.append(b);b.click();b.remove()},idle=async()=>{await wt(400);for(let i=0;i<120&&S.busy;i++)await wt(100);await wt(900)};if(u.hp<=0)return 'down';
          const x=PL.items(u).find(x=>/M18|Smoke/.test(x.name)&&x.n>0)||PL.items(u).find(x=>x.k==='s'&&LINK.throwDef(x.name)&&x.n>0);if(x){B1({it:x.id});B1({throw:x.id});const N=ND(u,S.nade);let h=null;for(let X=0;X<B.w&&!h;X++)for(let y=0;y<BH();y++)if(!B.at(X,y)&&BOARD.dist(u,{x:X,y})>2&&BOARD.dist(u,{x:X,y})<=Math.min(9,N.rng)&&open(u,X,y)){h=[X,y];break}go(h,null,null);await idle();L.push('threw '+x.name+', left '+x.n+', smoke '+(B.smoke||[]).length)}
          document.querySelector('[data-ptab=vitals]').click();await wt(300);const b=[...document.querySelectorAll('#page [data-kdo],#page [data-kone]')].find(b=>!b.disabled);if(b){L.push('treat: '+b.textContent.slice(0,40));b.click();await idle()}else L.push('no treatment, act '+u.act);document.querySelector('[data-ptab=combat]').click();return L.join(' | ')}""")); dm.wait_for_timeout(1500); print('after ',kit(SH[i])); print('sheet wounds',E(SH[i],"JSON.stringify([5,6,7,8,9,10,11].map(r=>state.limbs[r].cur+' '+state.limbs[r].inj))"))
        SH[i].evaluate("()=>document.querySelector('#sheet-tabs-nav [data-tab=home]').click()"); SH[i].wait_for_timeout(400); SH[i].screenshot(path='/tmp/cb_sheet.png')
    if '--npc' in sys.argv: print('npcs',H.evaluate("()=>[U.filter(u=>u.ai).map(u=>u.name+' '+u.job+' at '+u.x+','+u.y+' hp '+u.hp.toFixed(1)+' ammo '+u.ammo),(window.SALOG||[]).slice(-8)]"),'sides',H.evaluate("()=>U.filter(u=>u.ai).map(u=>u.name+' '+u.side+' player rules '+isPl(u))"),'boss leaks to a player',F[0].evaluate("()=>{const L=U.filter(u=>u.side==='e');return L.some(u=>u.rig||u.sol||u.guns||u.sa||u.pers||u.op!=null)||OPS.some(o=>o.foe)}"),'boss picture on the DM screen, on a player screen, seen',H.evaluate("()=>U.filter(u=>bossPic(u)).length"),F[0].evaluate("()=>U.filter(u=>bossPic(u)).length"),H.evaluate("()=>U.filter(u=>bossPic(u)&&(u.vis||u.last)).length"),'on a player screen',F[0].evaluate("()=>U.filter(u=>u.ai).map(u=>u.name+' '+u.x+','+u.y)"))
    if '--npc' in sys.argv:  # walk the boss up to a player: now his picture has to arrive
        H.evaluate("()=>{const b=U.find(u=>bossPic(u)),p=U.find(u=>isPl(u)&&!u.ai&&u.hp>0)||U.find(isPl);for(const[a,c]of[[1,0],[0,1],[-1,0],[0,-1],[1,1]]){const x=p.x+a,y=p.y+c;if(!U.some(u=>u.x===x&&u.y===y)&&BOARD.sight(p,{...b,x,y})!==false){b.x=x;b.y=y;break}}b.az=0;vis();ui()}") if H.evaluate("()=>!!BOARD.sight") else H.evaluate("()=>{const b=U.find(u=>bossPic(u)),p=U.find(isPl);b.x=p.x+1;b.y=p.y;vis();ui()}")
        dm.wait_for_timeout(2500); print('seen now',H.evaluate("()=>U.filter(u=>bossPic(u)).map(u=>[u.vis,u.x,u.y])"),'player has the picture',F[0].evaluate("()=>U.filter(u=>bossPic(u)).map(u=>[u.name,u.x,u.y,bossPic(u).length,!!bossIm(u),!!u.rig])"))
        F[0].evaluate("()=>{const b=U.find(u=>bossPic(u));if(b){cam.z=44;lookAt(b);draw()}}"); SH[0].wait_for_timeout(700); SH[0].screenshot(path='/tmp/cb_boss.png')
    H.evaluate("()=>openSetup()"); dm.wait_for_timeout(2500);
    if '--npc' in sys.argv: print('kept',dm.evaluate("S.boardNpcs.map(n=>n.op.call+' '+n.op.guns.map(g=>g.cur)+' '+Object.values(n.op.st.limbs).map(l=>l.cur))"))
   
    if '--own' in sys.argv: print('squad card after',dm.evaluate("S.squads[0].members.map(m=>m.name+' '+Object.values(m.st.limbs).map(l=>l.cur).join('/'))"))
    print('closed',[E(g,"CBX.live") for g in SH],'delay ms',lat); print('errors',len(er),er[:6]); b.close()
finally: hub.kill(); shutil.rmtree(T,ignore_errors=True)
