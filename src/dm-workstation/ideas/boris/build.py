import json,re
sc=json.load(open('scene.json')); T=open('tx.js').read(); p=open('/home/claude/st/player.html',encoding='utf8').read()
g=lambda n,c,pr,q,l=0,d='':[n,d,pr,'USD',q,l,0,pr,None,{'c':c,'n':n}]
B={'id':'t9','name':'Boris','type':'trader','remote':1,'fac':'Online only','facId':'','unit':'','accent':'#4cc9ff','logo':'','scene':'boris','side':'l','accepts':['USD','RUB'],'markup':10,'pay':'acct','loc':'Secure line','x':0,'y':0,'range':40,
 'openLL':['Hello. I am Boris. This is my picture.','','You are back. Good.','My favorite customer. I say this to three people.'],
 'lines':{'open':['Hello. Connection is good today.'],'leave':['Goodbye. Delete history.'],'buy':['Okay. I send it today.','Good. Check the tracking.'],'noFunds':['Your card says no. I say also no.'],'order':['I will arrange it.']},
 'tabs':[{'id':'a','name':'Bombs','type':'goods','line':'Do not smoke near the box.','items':[g('C4 Stick','supplies',25,40),g('Breaching Charge','supplies',400,8),g('Claymore','supplies',25,12),g('Det Cord (ft.)','supplies',25,60),g('Blasting Caps','supplies',25,30),g('AN-M14 Thermite Grenade','throwables',120,10),g('M15 WP Smoke Grenade','throwables',40,10),g('RKG-3 Anti-Tank Grenade','throwables',250,6),g('M67 Frag Grenade','throwables',120,20)]},
 {'id':'b','name':'Launchers','type':'goods','line':'Please stand to the side. Not behind.','items':[g('RPG-7','weapons',1500,5),g('PG-7V HEAT Rocket','supplies',25,20),g('OG-7V Frag Rocket','supplies',25,20),g('Panzerfaust 3','weapons',8000,2),g('Milkor MGL-140','weapons',6000,2,1),g('Carl Gustaf M4','weapons',25000,1,2),g('FGM-148 Javelin','weapons',200000,1,3)]},
 {'id':'d','name':'Drones','type':'goods','line':'It comes with a small manual. It is in Chinese.','items':[g('FPV Drone (frag warhead)','throwables',1200,8),g('FPV Drone (HEAT warhead)','throwables',1800,6),g('FPV Heavy Bomber (thermobaric)','throwables',8000,2,1),g('Lancet-3 Loitering Munition','throwables',35000,1,2),g('Switchblade 600','throwables',100000,1,3)]},
 {'id':'e','name':'Big Guns','type':'goods','line':'No, there is no paperwork.','items':[g('PKM','weapons',14000,2),g('ASVK / KSVK','weapons',17000,1,1),g('Barrett M82A1','weapons',9500,1,1),g('VSS Vintorez','weapons',5000,2,1),g('Mk 48','weapons',28000,1,2)]},
 {'id':'c','name':'Talk','type':'talk','items':[],'talk':{'greet':'Yes. Type slowly, I am eating.','topics':[{'id':'1','q':'Is that really you?','a':'It is my picture. I drew it myself.','parent':'','once':False,'fx':{}},{'id':'4','q':'Where do you get all this?','a':'A man had a warehouse. Now he has less in the warehouse.','parent':'','once':False,'fx':{}},{'id':'2','q':'Where are you?','a':'Serbia. I will not say which kitchen.','parent':'','once':False,'fx':{}},{'id':'3','q':'How does a dead drop work?','a':'My guy hides the box. You get the place. You pick it up. Nobody meets anybody.','parent':'','once':False,'fx':{}}]}}]}
J=lambda o:json.dumps(o,ensure_ascii=False).replace('</','<\\/')
css='''<style>#avB,#avF{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
#avF{z-index:4}#txb{position:fixed;left:50%;bottom:12px;transform:translateX(-50%);z-index:99;width:max-content;max-width:calc(100vw - 24px);display:flex;flex-wrap:wrap;justify-content:center;gap:6px;padding:10px;background:rgba(8,14,28,.9);border:1px solid #2b6f9a;font:14px system-ui,sans-serif;color:#dff3ff}
#txb button{font:inherit;color:#dff3ff;background:#14304a;border:1px solid #2f5f82;padding:8px 11px;cursor:pointer;border-radius:3px}#txb button:hover,#txb button:focus-visible{background:#1f4b72;outline:2px solid #4cc9ff}#txb button.on{background:#4cc9ff;color:#04121d;border-color:#4cc9ff}#txb .big{background:#ffd23a;color:#1a1300;border-color:#ffd23a;font-weight:700}#txb b{flex:1 0 100%;text-align:center;font-weight:400;font-size:13px;color:#9cc9e2}
#txb.min>:not(.tg){display:none}body #demoBack{display:none!important}.ship{display:flex;gap:6px;align-items:center;flex-wrap:wrap}</style>'''
js='''<script>'''+T+'''</script><script>
{const SC9='''+J(sc['scene'])+''',BOX='''+J(sc['box'])+''',BORIS='''+J(B)+''';
LAYSETS.boris=SC9;
const im=new Image();let ready=false,ph={k:'',u:0,to:0,m:1,wait:0},ship='del',cb,cf,last=performance.now(),frozen=false;
im.onload=()=>{TX.init(im);ready=true};im.src='''+J(sc['cut'])+''';
const still=matchMedia('(prefers-reduced-motion:reduce)').matches;
function canv(){if(cb&&cb.isConnected)return;const b=$('layers'),a=$('LY2');if(!a||curScene!=='boris')return;cb=document.createElement('canvas');cb.id='avB';cf=document.createElement('canvas');cf.id='avF';a.after(cb);$('ap').before(cf);if(ph.u===0&&!ph.to)come('',.9)}
const come=(k,w=0)=>{const key=k||TX.pick();ph={k:key,u:0,to:1,m:Math.random()<.5?-1:1,wait:w};mark()},go=()=>{if(ph.u>0)ph={k:TX.pick(),u:1,to:0,m:Math.random()<.5?-1:1,wait:0};mark()};
function mark(){document.querySelectorAll('#txb [data-k]').forEach(b=>b.classList.toggle('on',b.dataset.k===ph.k))}
function frame(now){requestAnimationFrame(frame);const dt=Math.min(.05,(now-last)/1000);last=now;if(!ready)return;canv();if(!cb)return;const dp=Math.min(1.5,devicePixelRatio||1),vw=innerWidth,vh=innerHeight;for(const c of[cb,cf])if(c.width!==Math.round(vw*dp)||c.height!==Math.round(vh*dp)){c.width=Math.round(vw*dp);c.height=Math.round(vh*dp)}
 if(!frozen){if(ph.wait>0)ph.wait-=dt;else if(ph.u!==ph.to){const d=still?.4:(TX.X[ph.k]||{d:1}).d/(ph.to?1:1.35);ph.u=ph.to?Math.min(1,ph.u+dt/d):Math.max(0,ph.u-dt/d)}}
 const S=K*SCS,mm=SC.l[2][1],mx=(SC.w*S-vw)/2*.92,my=(SC.h*S-vh)/2*.92,dx=Math.max(-mx,Math.min(mx,-cx*MAXX*K*mm)),dy=Math.max(-my,Math.min(my,-cy*MAXY*K*mm));
 TX.setSize(BOX[2]*S,BOX[3]*S);TX.draw(still?'':ph.k,still?(ph.u>.5?1:0):ph.u,ph.to||frozen?ph.m:-ph.m,cb,cf,vw/2+(BOX[0]+BOX[2]/2-SC.w/2)*S+dx,vh/2+(BOX[1]+BOX[3]/2-SC.h/2)*S+dy,vw,vh,dp)}
requestAnimationFrame(frame);
const _s=apShow;apShow=function(){_s();come('',.5)};const _l=apLeave;apLeave=function(){if(!apOn||apLeaving)return;go();_l()};$('apLv').onclick=apLeave;
const _d=dealBar;dealBar=function(){_d();const t=CUR.tabs[selTab];if(!t||t.type!=='goods')return;const s=document.createElement('div');s.className='ship';s.innerHTML='<button class="btn sm '+(ship==='del'?'on':'')+'" data-sh="del">Delivery</button><button class="btn sm '+(ship==='dd'?'on':'')+'" data-sh="dd">Dead drop</button>';s.querySelectorAll('button').forEach(b=>b.onclick=()=>{ship=b.dataset.sh;dealBar()});const d=$('deal'),h=d.querySelector('.dim');if(h)h.textContent=ship==='del'?'Arrives in 2 to 5 days.':'Ready in about a day. You collect it.';d.prepend(s)};
const _r=renderPlayer0;renderPlayer0=function(){_r();$('loc').textContent='CONNECTED BY PHONE'};
const bar=document.createElement('div');bar.id='txb';bar.innerHTML='<b>Preview controls. Players would get a random one each time.</b><button class="big" data-a="rnd">Surprise me</button>'+TX.keys.map(k=>'<button data-k="'+k+'">'+TX.X[k].n+'</button>').join('')+'<button data-a="out">Make him leave</button><button class="tg" data-a="min">Hide</button>';document.body.appendChild(bar);
bar.onclick=e=>{const b=e.target.closest('button');if(!b)return;const a=b.dataset.a;if(b.dataset.k)come(b.dataset.k);else if(a==='rnd')come('');else if(a==='out')go();else if(a==='min'){bar.classList.toggle('min');b.textContent=bar.classList.contains('min')?'Preview controls':'Hide'}};
window.__tx={set:(k,u,m=1)=>{frozen=true;ph={k,u,to:1,m,wait:0}},ready:()=>ready,run:()=>{frozen=false},st:()=>ph,back:()=>{apDismissed=false;renderPlayer()}};
window.addEventListener('keydown',e=>{if(e.key==='r'||e.key==='R')come('')});
setInterval(()=>{if(apDismissed&&!apOn&&ph.u===0&&!open){apDismissed=false;renderPlayer()}},3200);
setTimeout(()=>{window.postMessage({tr:1,t:'init',mode:'player',packs:[{k:'tirium-trader',v:1,trader:BORIS,scene:{key:'boris',set:SC9}}],player:{name:'Player',w:{USD:9000,RUB:0},acct:12000,st:{}},cur:null},'*')},60)}
</script>'''
i=p.rindex('</body>'); p=p[:i]+js+p[i:]; p=re.sub(r'<title>.*?</title>','<title>Boris preview</title><meta name="claude:search" content="Interactive preview of Boris, an online-only trader for a tabletop game shop screen. Pick one of twelve over-the-top transitions, such as an origami bird or a paper airplane, and watch his sketched avatar arrive and leave a neon lounge. The shop menu also opens.">',p,1); p=p.replace('</head>',css+'</head>',1)
if not p.lstrip().lower().startswith('<!doctype'): p='<!DOCTYPE html>'+p
open('index.html','w',encoding='utf8').write(p); print(len(p)//1024,'KB')
