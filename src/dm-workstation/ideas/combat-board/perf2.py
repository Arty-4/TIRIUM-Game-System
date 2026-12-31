import sys,json
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1500,'height':900}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:500])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(900)
c=g.context.new_cdp_session(g); c.send('Profiler.enable')
for k in (sys.argv[1] if len(sys.argv)>1 else 'store,soviet,favela,africa').split(','):
    c.send('Profiler.start')
    r=g.evaluate("""async k=>{const T=window.setTimeout;const R0=window.requestAnimationFrame;window.setTimeout=(f,m)=>T(f,0);window.requestAnimationFrame=f=>T(()=>f(performance.now()),0);const p0=paint,s0=show,u0=ui;paint=()=>{};window.NOPAINT=1;show=()=>{};ui=()=>{vis()};S.spd=9999;$('#setup').hidden=true;S.fac='ru';S.rank='regular';DM.down='let';DM.nade='allow';S.lay=k;const P=BOARD.GEN.PLACE[k];if(P){S.site=Object.assign({},P);S.floors=P.fl||1}else S.floors=1;S.seed=8;newFight();S.watch=true;S.turn=-1;const L=[];let i=0,long=0,last=performance.now(),gap=[];const hb=()=>{const n=performance.now();gap.push(n-last);last=n;if(i<9999)T(hb,0)};T(hb,0);const t0=performance.now();while(!S.over&&i++<90&&performance.now()-t0<14000){const u=step();if(!u||!startTurn(u)){over();continue}const t=performance.now();await turnAI(u);L.push(performance.now()-t);over()}i=1e5;window.setTimeout=T;window.requestAnimationFrame=R0;paint=p0;show=s0;ui=u0;S.watch=false;S.spd=1;L.sort((a,b)=>a-b);gap.sort((a,b)=>b-a);return k+' turns '+L.length+' median '+Math.round(L[L.length>>1])+' ms, worst '+Math.round(L[L.length-1])+' ms, longest freezes '+gap.slice(0,5).map(Math.round).join(' ')}""",k)
    pr=c.send('Profiler.stop')['profile']; N={n['id']:n for n in pr['nodes']}; self={}
    for s,d in zip(pr['samples'],pr['timeDeltas']): f=N[s]['callFrame']; key=f['functionName']+' '+f['url'].split('/')[-1]+':'+str(f['lineNumber']+1); self[key]=self.get(key,0)+d
    t=sum(self.values()); print(r); print('   ',' | '.join(f"{a} {round(100*v/t)}%" for a,v in sorted(self.items(),key=lambda x:-x[1])[:8]))
print(er[:2]); b.close()
