# enemies with a character sheet: a boss against four players, alone and with soldiers
from playwright.sync_api import sync_playwright
import time,sys
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1200,'height':800}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:400])); g.on('console',lambda m:er.append(m.text[:300]) if m.type=='error' and 'ERR_' not in m.text else None); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(500)
g.evaluate("""()=>{const T=window.setTimeout;window.setTimeout=(f,m)=>T(f,0);window.requestAnimationFrame=f=>T(()=>f(performance.now()),0);paint=()=>{};window.NOPAINT=1;show=()=>{};ui=()=>{vis()};S.spd=9999;$('#setup').hidden=true;const n0=OPS.length;window.N1=n0;[17,11,10,6,9].forEach(i=>OPS.push(Object.assign(JSON.parse(JSON.stringify(OPS[i])),{ai:1,foe:1})));
 window.ONE=async(k,boss,en)=>{window.SALOG=[];Object.assign(S,{fac:'ru',rank:'veteran',type:'patrol',lay:['office','farm','mideast'][k%3],size:'m',light:'day',en,squad:[0,1,2,3],foes:boss.map(i=>N1+i),seed:300+k});Object.assign(DM,{diff:'normal',down:'let',nade:'allow',then:'let'});newFight();const F=U.filter(u=>u.ai),n=live('e').length;S.watch=true;S.turn=-1;let g=0,fell=0;const t0=performance.now();while(!S.over&&g++<700&&performance.now()-t0<40000){const u=step();if(!u||!startTurn(u)){over();continue}window.WHO=u.name;await turnAI(u);over();if(!fell&&F[0]&&outU(F[0]))fell=S.round}return{win:S.over?live('p').length?1:0:-1,r:S.round,n,fell,job:F.map(u=>u.name+' '+u.job),pl:F.every(u=>!isPl(u)&&u.side==='e'),down:U.filter(u=>isPl(u)&&u.hp<=0).length,log:SALOG.filter(x=>F.some(u=>x.startsWith(u.name))).map(x=>x.split(': ').slice(1).join(': '))}}}""")
for name,boss,en in [('boss alone (Granite, level 13)',[0],-1),('boss and even squad',[0],0),('three bosses',[0,1,2],-1),('no boss, even squad',[],0)]:
    R=[]
    for k in range(int(sys.argv[1]) if len(sys.argv)>1 else 6):
        g.evaluate("([k,b,e])=>{window.DONE=null;ONE(k,b,e).then(r=>DONE=r).catch(e=>DONE={err:e.stack.slice(0,300)})}",[k,boss,en]); q=time.time(); r=None
        while time.time()-q<50 and not r: g.wait_for_timeout(300); r=g.evaluate("DONE")
        if not r: print('HANG',g.evaluate("WHO+' '+SALOG.slice(-3)+' '+$('#ask').textContent.slice(0,80)")); break
        if 'err' in r: print(r); break
        R.append(r)
    from collections import Counter
    if R: print(name,'| enemies',R[0]['n'],'| players won',sum(r['win']==1 for r in R),'of',len(R),'| rounds',sum(r['r'] for r in R)/len(R),'| boss falls in round',[r['fell'] for r in R],'| players down',[r['down'] for r in R],'|',R[0]['job'],R[0]['pl'],Counter(x for r in R for x in r['log']).most_common(9),flush=True)
print('errors',er[:4]); b.close()
