# Breach & Clear Reflex (free attacks that wait for your turn) and Well Oiled Machine (3 rounds from bolt and pump guns, shot, cycle, shot). usage: combat_freeattack.py <build folder>
import sys
from playwright.sync_api import sync_playwright
bad=0
def must(n,a,b):
    global bad
    ok=a==b; bad=bad or not ok; print('ok   ' if ok else 'WRONG',n,a,'' if ok else 'expected %s'%(b,))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server','--autoplay-policy=no-user-gesture-required']); er=[]
    def page(f):
        g=b.new_page(viewport={'width':1440,'height':820}); g.on('pageerror',lambda e:er.append(str(e)[:300])); g.route(lambda u:u.startswith('http'),lambda r:r.abort()); g.goto('file://'+f,wait_until='domcontentloaded',timeout=120000); g.wait_for_timeout(2500); return g
    g=page(sys.argv[1]+'/page/dm.html'); g.keyboard.press('x'); g.wait_for_timeout(1500); g.evaluate("WK.open('board')"); g.wait_for_timeout(5000)
    H=[f for f in g.frames if f.url.startswith('blob:')][-1]
    H.evaluate("()=>{S.lay='office';S.seed=7;S.en=4;newFight();$('#play').click()}"); g.wait_for_timeout(5500); H.evaluate("()=>INI.click('go')"); g.wait_for_timeout(1500)
    H.evaluate("""()=>{const P=U.filter(isPl),E=U.filter(q=>q.side==='e');window.u=P[0];window.m=P[1];window.E=E;DM.full='1';DM.down='miss';P.forEach(q=>q.sa=[]);u.sa=['Breach & Clear Reflex'];U.forEach(q=>{if(!P.slice(0,2).includes(q)&&q.side==='p')q.gone=true;q.zone=null;q.rx=1});
      for(let j=-4;j<8;j++)for(let i=-4;i<12;i++){const X=5+i,Y=5+j;if(!B.in(X,Y))continue;B.cell[Y*B.w+X]=null;delete B.V[X+','+Y];delete B.H[X+','+Y]}B.ver++;
      window.set=()=>{U.forEach(q=>{q.fa=null;q.stun=q.daze=0});[[u,4,5],[m,4,7],[E[0],9,5],[E[1],9,7],[E[2],8,6],[E[3],B.w-1,BH()-1]].forEach(([q,x,y])=>{q.x=x;q.y=y});E.forEach(q=>{q.quit=q.gone=q.dead=false;for(const r in q.sol.st.limbs){const l=q.sol.st.limbs[r];l.cur=l.max=900;l.inj=''}LINK.show(q);q.hp=99;q.act=q.mv=0});S.gf=null;S.over='';S.busy=false;S.live=true;u.g.am=u.ammo=99;u.g.jam=0;vis()};
      window.FL={k:'flash',def:'flash',name:'M84',dice:'0',full:2,out:3,type:''};window.turnOf=q=>{S.now=q;S.sel=q;q.act=2};
      window.hit=async t=>{S.sel=u;u.tg=[t.id];u.aim=t.id;S.cone=null;S.busy=false;u.n=1;const a=u.act;await fire();return a-u.act}}""")
    must('a mate flashes three, in the mate\'s turn',H.evaluate("async()=>{set();turnOf(m);await blow(FL,[8,6],m);return[E.slice(0,3).map(e=>e.stun),FREE.left(u),u.fa.any]}"),[[1,1,1],3,0])
    must('still there when the turn starts',H.evaluate("()=>{startTurn(u);return[S.now===u,u.act,FREE.left(u)]}"),[True,2,3])
    H.evaluate("()=>{S.view='player';S.sel=u;PL.openFC(E[0].id);ui()}"); g.wait_for_timeout(500); print(H.evaluate("()=>[$('#endw').innerText.replace(/\\s+/g,' '),$('#fc [data-go]')&&$('#fc [data-go]').innerText]")); g.screenshot(path='/tmp/free.png')
    must('one each is free, the fourth costs',H.evaluate("async()=>{const o=[];for(const t of[E[0],E[1],E[2],E[0]]){t.hp=99;o.push(await hit(t))}return[o,FREE.left(u)]}"),[[0,0,0,1],0])
    must('only a flashbang, one target: one',H.evaluate("async()=>{set();turnOf(u);E[1].x=E[2].x=B.w-1;E[1].y=0;E[2].y=1;await blow(FL,[9,5],m);return[FREE.left(u),u.fa.any]}"),[1,0])
    must('no action left: only on the blinded',H.evaluate("async()=>{u.act=0;E[1].x=9;E[1].y=7;vis();S.sel=u;u.tg=[E[1].id];const a=u.g.am;await fire();const b=a-u.g.am;u.tg=[E[0].id];await fire();return[b,a-u.g.am>0,u.act,FREE.left(u)]}"),[0,True,0,0])
    must('only a charge: one on anybody',H.evaluate("async()=>{set();turnOf(u);SA.reflex('charge');return[FREE.left(u),u.fa.any,await hit(E[1]),FREE.left(u)]}"),[1,1,0,0])
    must('charge and flash on one: three, one of them only on them',H.evaluate("async()=>{set();turnOf(u);E[1].x=E[2].x=B.w-1;E[1].y=0;E[2].y=1;SA.reflex('charge');await blow(FL,[9,5],m);return[FREE.left(u),u.fa.any,FREE.on(u,E[0].id)]}"),[3,2,1])
    must('gone after the turn',H.evaluate("()=>{startTurn(m);return[u.fa,FREE.left(u)]}"),[None,0])
    must('without the action: nothing',H.evaluate("async()=>{set();u.sa=[];await blow(FL,[8,6],m);SA.reflex('charge');return FREE.left(u)}"),0)
    # Well Oiled Machine
    r=H.evaluate("""async()=>{const o={};for(const[n,rate,nm]of[['bolt','Bolt','Remington 700'],['pump','Pump','Remington 870']]){set();turnOf(u);const g=u.g;Object.assign(g,{rate,name:nm,snd:n==='pump'?'sg':'sr25',mag:5,mode:'MANUAL'});g.w=Object.assign({},g.w,{name:nm,firerate:rate});u.sa=[];g.rof=9;OIL(u);const a=[g.rof,g.opt];u.sa=['Well Oiled Machine'];OIL(u);a.push(g.rof,g.opt);
      const L=[],p0=playBuf,t0=now(),nm1=b=>Object.keys(BUF).find(k=>BUF[k]===b);playBuf=(b,x,y,d)=>{const k=nm1(b);if(/^(bolt|pump)\\d/.test(k||''))L.push([k,Math.round(now()-t0+(d||0)),Math.round(b.duration*1000)])};const s0=shotSound;shotSound=(a,d)=>L.push(['SHOT',Math.round(now()-t0+(d||0)),0]);u.n=3;u.tg=[E[0].id];g.am=5;S.sel=u;S.busy=false;const am=g.am;await fire();playBuf=p0;shotSound=s0;o[n]=[a,am-g.am,L.sort((a,b)=>a[1]-b[1])]}return o}""")
    for k,parts in(('bolt',['bolt1','bolt2','bolt3','bolt4']),('pump',['pump1','pump2'])):
        a,n,L=r[k]; must(k+' limit without and with',a,[1,[1],3,[1,2,3]]); must(k+' rounds',n,3); print(L)
        must(k+' order',[x[0] for x in L],(['SHOT']+parts)*3); must(k+' next shot after the cycle',all(L[i][1]>=L[i-1][1]+L[i-1][2] for i in range(1,len(L)) if L[i][0]=='SHOT'),True)
    print('library',H.evaluate("()=>[SALIB.length,SALIB.filter(q=>/Oiled|Breach & C/.test(q[0]))]"))
    s=open(sys.argv[1]+'/sheet.html','rb').read(); k=b'const CBX = (function () {'; open('/tmp/fa_sheet.html','wb').write(s.replace(k,b'window.__E=c=>eval(c);\n'+k)); g=page('/tmp/fa_sheet.html'); E=lambda c:g.evaluate('c=>__E(c)',c)
    must('sheet: limit',E("(()=>{const o=[parseMaxRoF('Bolt',5),parseMaxRoF('Pump',7),parseMaxRoF('Single shot',1)],k=state.skills;state.skills=(k||[]).concat([{name:'Well Oiled Machine',kind:'special',active:true}]);o.push(parseMaxRoF('Bolt',5),parseMaxRoF('Pump',7),parseMaxRoF('Single shot',1),parseMaxRoF('Auto (20)',30));state.skills=k;return o})()"),[1,1,1,3,3,1,20])
    must('sheet: old text becomes the new one',E("(()=>{const k=state.skills;state.skills=[{name:'Breach & Clear Reflex',kind:'special',active:true,desc:'Make a free CQB point-blank shot or melee strike immediately after breaching a door or flashbanging a room.'}];__saRefresh();const d=state.skills[0].desc;state.skills=k;return d.slice(0,22)})()"),'Reaction. A flashbang ')
    import os; os.remove('/tmp/fa_sheet.html'); print('errors',er); bad=bad or len(er)
sys.exit(1 if bad else 0)
