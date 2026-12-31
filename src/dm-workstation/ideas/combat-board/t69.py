# shotgun shells and range, deployed by itself
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1300,'height':860}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:500])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(900)
print(g.evaluate("""async()=>{const o=[];const T=window.setTimeout;S.light='day';S.lay='field';S.seed=3;newFight();$('#setup').hidden=true;S.live=true;const a=U[3],e=U.filter(u=>u.side==='e')[0],G=a.g;const L0=m=>({expo:'open',mat:null,what:null,d:m/1.524,lean:null});a.stance='standing';e.stance='standing';e.arm=0;
for(const am of['Buckshot','Flechette','Slug','Sabot','Magnesium Pellets']){G.w.ammo=am;const r=[4,20,40,60,100,150,190,210].map(m=>{const q=BOARD.odds(a,e,L0(m),{n:1});return m+' m '+(q.far?'-':Math.round(q.hit*100)+'%')});o.push(am+' (max '+LINK.shell(G).m+' m): '+r.join(', '))}
G.w.ammo='Buckshot';o.push('rolled at 60 m: '+rollRounds(a,e,L0(60),{pen:0,n:4,from:0,adj:0}).out.join());
/* deployed */
const c={open:0,wall:0,low:0,prone:0},ex={};S.lay='offices';S.seed=4;newFight();const p=U[0],q=U.filter(u=>u.side==='e')[0];p.stance='crouched';let wrong=0;for(let k=0;k<6000;k++){p.x=Math.floor(Math.random()*B.w);p.y=Math.floor(Math.random()*B.h);q.x=Math.floor(Math.random()*B.w);q.y=Math.floor(Math.random()*B.h);if(B.at(p.x,p.y)||B.at(q.x,q.y)||BOARD.dist(p,q)<3)continue;const L=sees(p,q);if(!L)continue;const r=LINK.brace(p,q,L);c[r==='corner'?'wall':r==='top'?'low':'open']++;ex[r||'none']=[p.x,p.y,q.x,q.y]}
p.stance='prone';if(LINK.brace(p,q,{})==='prone')c.prone=1;p.stance='crouched';o.push('shots in an office: leaning out '+c.wall+', over something low '+c.low+', nothing to rest on '+c.open+', prone '+c.prone);
const mean=(x,n)=>{[p.x,p.y,q.x,q.y]=x;const L=sees(p,q);let s=0;for(let i=0;i<4000;i++)s+=rollRounds(p,q,L,{pen:0,n,from:0,adj:0}).out.filter(z=>z==='hit').length;return(s/40/n).toFixed(0)+'%'};
window.EX=ex;const hold=LINK.brace;return o.join('\\n')}"""))
for k,x in (('top','low'),('none','open')):
    g.evaluate("""k=>{const x=EX[k];S.view='player';S.live=true;const a=U[0],q=U.filter(u=>u.side==='e')[0];U.forEach(u=>{if(u!==a&&u!==q){u.gone=true}});[a.x,a.y,q.x,q.y]=x;a.stance='crouched';S.now=a;a.act=2;select(a);S.gf=null;vis();ui();const p=pr(q.x+.5,q.y+.5);PL.openFC?PL.openFC(q.id):0}""",k)
    g.evaluate("k=>{const q=U.filter(u=>u.side==='e')[0];PL.tap&&0;}",k); g.wait_for_timeout(300)
    print(k,g.evaluate("()=>{const q=U.filter(u=>u.side==='e')[0];const w=why(U[0],q);return w.br+' '+w.hit+'% '+($('#fc')?$('#fc').innerText.replace(/\\n+/g,' | ').slice(0,300):'no panel')}")); g.screenshot(path='dep_%s.png'%k)
print(er[:3]); b.close()
