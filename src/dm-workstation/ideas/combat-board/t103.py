# one fight on three screens: the DM and two players. Orders go through the net, the players' screens must match the DM's
import sys,json
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required','--allow-file-access-from-files']); g=b.new_page(viewport={'width':2400,'height':760}); er=[]
g.on('pageerror',lambda e:er.append(e.stack[:400])); g.on('console',lambda m:er.append(m.text[:500]) if m.type=='error' and 'ERR_' not in m.text else None)
g.goto('file:///home/claude/cb/nettest.html'); g.wait_for_timeout(2500)
f=[x for x in g.frames if 'index.html' in x.url]; H,A,Bf=f
lay=sys.argv[1] if len(sys.argv)>1 else 'office'
H.evaluate("(l)=>{S.view='dm';document.body.classList.add('dm');S.lay=l;S.site=BOARD.GEN.PLACE[l]?Object.assign({},BOARD.GEN.PLACE[l]):null;S.seed=7;S.en=3;DM.opp='0';DM.diff='story';S.squad=[0,1];newFight();$('#setup').hidden=true;S.live=false}",lay)
H.evaluate("()=>begin(false)"); g.wait_for_timeout(1500)
g.evaluate("()=>to('h',{op:'host'})"); 
ids=H.evaluate("()=>U.filter(isPl).map(u=>u.id)"); g.evaluate("(i)=>{to('h',{op:'own',list:[['a',i[0]],['b',i[1]]]});to('a',{op:'client',id:i[0]});to('b',{op:'client',id:i[1]})}",ids); g.wait_for_timeout(1500)
A.evaluate("()=>sndOn(true)"); H.evaluate("()=>{INI.click('all');INI.click('go')}"); g.wait_for_timeout(2500)
same="()=>JSON.stringify(U.filter(isPl).map(u=>[u.id,u.x,u.y,u.stance,Math.ceil(u.hp),u.ammo,u.act,u.mv,u.g.name]))"
def cmp(tag):
    for i in range(20):
        g.wait_for_timeout(300)
        h=H.evaluate(same)
        if not H.evaluate("S.busy") and h==A.evaluate(same)==Bf.evaluate(same): break
    ok=h==A.evaluate(same)==Bf.evaluate(same); print(tag,'same' if ok else 'DIFFERENT\n h '+h+'\n a '+A.evaluate(same)); return ok
cmp('start')
def turn(k):
    w,iid=(A,ids[0]) if k=='a' else (Bf,ids[1])
    H.evaluate("(i)=>{const u=byId(i);S.busy=false;S.run++;live('e').forEach(e=>{e.zone=null;e.stun=0});S.now=u;S.hand=null;u.act=2;u.mv=mvMax(u);S.gf=null;S.live=true;S.over='';$('#ask').hidden=true;S.sel=u;ui()}",iid); g.wait_for_timeout(900); return w
def do(w,js,ms=2500):
    r=w.evaluate("async()=>{const u=S.sel,wt=ms=>new Promise(r=>setTimeout(r,ms)),B1=(d)=>{const b=document.createElement('button');Object.assign(b.dataset,d);document.body.append(b);b.click();b.remove()},idle=async()=>{await wt(300);for(let i=0;i<80&&S.busy;i++)await wt(150);await wt(500)};const L=[];"+js+";return L.join(' | ')}"); return r
w=turn('a'); print('reload/gun',do(w,"L.push(u.g.name,u.g.am);B1({gun:'1'});await idle();L.push(u.g.name);B1({gun:'0'});await idle();L.push(u.g.name);H=0;"))
H.evaluate("(i)=>{byId(i).g.am=5}",ids[0]); w=turn('a'); print('reload',do(w,"L.push(u.g.am+' mags '+u.mags);B1({rl:'0'});await idle();L.push(u.g.am+' mags '+u.mags+' act '+u.act)"))
w=turn('b'); print('throw',do(w,"const it=PL.items(u).filter(x=>x.k==='s'&&LINK.throwDef(x.name));L.push(it.map(x=>x.name+x.n));B1({it:it[0].id});B1({throw:it[0].id});L.push('nade '+S.nade);const N=ND(u,S.nade);let h=null;for(let x=0;x<B.w&&!h;x++)for(let y=0;y<B.h;y++){const o=B.at(x,y),d=BOARD.dist(u,{x,y});if(d>4&&d<=Math.min(8,N.rng)&&!o&&open(u,x,y)){h=[x,y];break}}const s0=JSON.stringify(B.scars).length;go(h,null,null);await idle();await wt(1500);L.push('at '+h,'left '+PL.items(u).filter(x=>x.id===it[0].id).map(x=>x.n),'act '+u.act,'marks '+s0+'->'+JSON.stringify(B.scars).length+' smoke '+(B.smoke||[]).length)"))
H.evaluate("(i)=>{const u=byId(i),q=LINK.ask(u,[{dmg:9,type:'b',expo:'open',mat:0,noap:0,d:15}]);LINK.commit(q);u.hp<1&&(u.hp=1);ui()}",ids[1]); w=turn('b'); print('treat',do(w,"L.push(JSON.stringify(u.rep.zones.filter(z=>z.inj.length).map(z=>z.n+':'+z.inj)));document.querySelector('[data-ptab=vitals]').click();await wt(200);const b=[...document.querySelectorAll('#page [data-kdo],#page [data-kone]')].find(b=>!b.disabled);L.push(b?b.textContent.slice(0,60):'no button');if(b)b.click();await idle();L.push('act '+u.act+' '+JSON.stringify(u.rep.zones.filter(z=>z.inj.length||z.f<1).map(z=>z.n+':'+z.cur+z.inj)));document.querySelector('[data-ptab=combat]').click()"))
w=turn('a'); print('special',do(w,"L.push(u.sa);const b=[...document.querySelectorAll('#load [data-sa]')].filter(b=>!b.disabled);L.push('buttons '+b.map(x=>x.dataset.sa));if(b[0]){b[0].click();await idle();L.push('waiting for target: '+NET.rp,'act '+u.act)}"))
w=turn('a'); print('door',do(w,"const k=Object.keys(B.dr).find(k=>!B.dr[k].locked);L.push(k,B.dr[k].open);NET.ask({k:'door',d:k});await idle();L.push(B.dr[k].open)"))
cmp('after')
# drops out and comes back
g.evaluate("()=>{F.b.src=F.b.src}"); g.wait_for_timeout(3000); Bf=[x for x in g.frames if 'index.html' in x.url][-1]
g.evaluate("(i)=>to('b',{op:'client',id:i})",ids[1]); g.wait_for_timeout(1500); cmp('rejoined'); print('errors',len(er),er[:4]); g.screenshot(path='/tmp/net.png'); b.close()
