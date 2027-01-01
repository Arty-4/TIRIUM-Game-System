/* ===== WHAT THROWN THINGS LEAVE BEHIND: fire, burning people, gas, daze. The words are the item list's own (THROW_DEFS), each effect is counted here in rounds ===== */
const FXT=(function(){
  /* the ground a fire covers: only what the splash can reach in a straight line from where it broke. Walls of any height, closed doors, windows, furniture and cars stop it, so nothing burns behind them */
  const CE=new WeakMap();
  const shutE=e=>!!e&&!(e.door&&e.open),blockO=(x,y)=>{if(!B.in(x,y)||isVoid(x,y))return true;const o=B.at(x,y);return!!(o&&!o.pass&&!o.pit)},gap=(a,b,c,d)=>shutE(a!==c?B.V[Math.max(a,c)+','+b]:B.H[a+','+Math.max(b,d)]);
  function clear(x0,y0,x1,y1){const n=Math.max(1,Math.ceil(Math.hypot(x1-x0,y1-y0)/.08));let a=Math.floor(x0),b=Math.floor(y0);const L=lv(b);for(let i=1;i<=n;i++){const c=Math.floor(x0+(x1-x0)*i/n),d=Math.floor(y0+(y1-y0)*i/n);if(c===a&&d===b)continue;if(lv(d)!==L||blockO(c,d))return false;if(c!==a&&d!==b){/* over a corner: both ways around have to be open */if(blockO(c,b)||blockO(a,d)||gap(a,b,c,b)||gap(c,b,c,d)||gap(a,b,a,d)||gap(a,d,c,d))return false}else if(gap(a,b,c,d))return false;a=c;b=d}return true}
  const splash=(h,t)=>clear(Math.round(h[0])+.5,Math.round(h[1])+.5,t.x+.5,t.y+.5);
  function cells(s){const k=(B.ver||0)+'|'+(B.dr?Object.values(B.dr).reduce((a,d)=>a+(d.open?1:0),0):0)+'|'+B.objs.length,c=CE.get(s);if(c&&c.k===k)return c.C;const hot=s.t==='therm'||s.t==='melt',X=Math.round(s.x),Y=Math.round(s.y),half=new Map(),sq=new Map(),W2=B.w*2,q0=Math.ceil(s.r)+1;let R=0;
    for(let j=(Y-q0)*2;j<(Y+q0+1)*2;j++)for(let i=(X-q0)*2;i<(X+q0+1)*2;i++){if(i<0||j<0||i>=W2||j>=B.h*2)continue;const x=i/2+.25,y=j/2+.25,d=Math.hypot(x-X-.5,y-Y-.5);if(d>s.r*1.16)continue;if(hot){if(d>s.r)continue}else if(d>.8){/* it runs out in tongues, not in a neat circle */const a=Math.atan2(y-Y-.5,x-X-.5)/6.283*9+9,q=Math.floor(a),f=a-q,h=n=>H1((n+9)%9,s.s||1,31),e=h(q)+(h(q+1)-h(q))*f*f*(3-2*f);if(d>s.r*(.62+.56*e))continue}if(!clear(X+.5,Y+.5,x,y))continue;half.set(j*W2+i,d);R=Math.max(R,d);const n=(j>>1)*B.w+(i>>1);sq.set(n,(sq.get(n)||0)+1)}
    for(const[n,m]of sq)if(m<2)sq.delete(n);const C={half,sq,R:R+.3,k};CE.set(s,{k,C:c&&c.C.half.size===half.size&&[...half.keys()].every(q=>c.C.half.has(q))?c.C:C});return CE.get(s).C}
  const inn=(s,u)=>(s.k==='gas'?BOARD.fill(B,s):cells(s)).sq.has(Math.round(u.y)*B.w+Math.round(u.x)),d4=()=>1+Math.floor(Math.random()*4),d6=()=>1+Math.floor(Math.random()*6);
  const add=(k,x,y,r,n,t)=>{const s={k,x,y,r,until:S.round+n,s:Math.round(Math.random()*9900)/100};if(t)s.t=t;(B.fire=B.fire||[]).push(s);return s};
  /* how each fire treats people. dmg: once per turn for anybody who stands in it or crosses it, p: the chance that he catches fire himself, n: rounds it burns.
     Burning fuel is not very hot but sticks to everybody. Thermite is far hotter, and sets fewer people on fire */
  const FIRES={fuel:{dmg:'1d4',p:.85,n:4},therm:{dmg:'2d6',p:.3,n:3},melt:{dmg:'3d6',p:.35,n:3}},kind=s=>FIRES[s.t]||FIRES.fuel;
  const tkey=()=>S.run+'|'+S.round+'|'+(S.now?S.now.id:'');
  function mark(u,s){const k=tkey();if(!u._ft||u._ft.k!==k)u._ft={k,s:[]};if(u._ft.s.includes(s.s))return false;u._ft.s.push(s.s);return true}
  function touch(u,s,why){if(outU(u)||!mark(u,s))return;const K=kind(s),ff=SA.has(u,'Firefighter');let n=LINK.T.rollDiceExpr(K.dmg).total;if(ff)n=Math.ceil(n/2);hurt(u,n,'f',why);if(!outU(u)&&Math.random()<K.p*(ff?.5:1))light(u)}
  /* one square further: is there fire on it */
  function step(u){for(const s of B.fire||[])if(s.k==='fire'&&inn(s,u))touch(u,s,'goes through the fire')}
  /* every burning square, for finding a way around */
  function hot(){const o=new Set();for(const s of B.fire||[])if(s.k==='fire')cells(s).sq.forEach((n,k)=>o.add(k));return o}
  function lay(t,h,r,T){const s=add('fire',h[0],h[1],r,FIRES[t].n,t),K=FIRES[t];U.filter(u=>!u.gone&&u.hp>0).forEach(u=>{const was=T.includes(u);if(was){mark(u,s);if(Math.random()<(inn(s,u)?K.p:K.p*.4))light(u)}else if(inn(s,u))touch(u,s,'is caught by the fire')})}
  /* one flat hit on somebody's own sheet */
  function hurt(t,n,type,why){let q=LINK.ask(t,[{dmg:n,type,expo:'open',mat:0,ap:null}]);if(t.side==='p'&&!t.npc&&q.rep.out){const r=GUARD.rule(t);if(r==='miss'||r==='graze')q=LINK.ask(t,[{dmg:1,type,expo:'open',mat:0}]);if(q.rep.out&&(r==='miss'||r==='graze'))q=LINK.ask(t,[])}struck(t,q,{x:t.x+.5,y:t.y+.5,b:1});if(shown(t)){hurtTxt(t,n);say(t.name+' '+why+(t.hp<=0?' and goes down.':'.'))}injuries(t,q)}
  /* right after the blast */
  function after(N,h,T){const d=N.def;if(!d)return;const at=T.filter(t=>t.hp>0);if(d==='wp'){(B.smoke=B.smoke||[]).push({x:h[0],y:h[1],r:5,until:S.round+2+d4(),s:Math.random()*99});at.forEach(t=>light(t))}else if(d==='fire'&&mol(N))lay('fuel',h,N.full+.5,at);else if(d==='fire'||d==='thermite'){const m=d==='thermite';lay(m?'melt':'therm',h,m?1.15:1.6,at);const o=B.at(...h);if(o)WRECK.chip(o,null,m?60:25)}else if(d==='gas')add('gas',h[0],h[1],N.full,2+d4());else if(d==='nonlethal')at.forEach(t=>{t.ache=S.round+1});vis()}
  const mol=N=>/molotov/i.test(N.name||''),fiery=N=>N.def==='fire'||N.def==='thermite';
  const light=t=>{if(!t.burn){t.burn=1;if(shown(t)){HITFX.pop(t,'burn',now()+200);say(t.name+' is on fire.')}}};
  /* his turn starts: he burns, chokes, or shakes it off */
  function turn(u){if(outU(u))return;MEL.bleed(u);if(outU(u))return;const F=(B.fire||[]).filter(s=>inn(s,u));for(const s of F)if(s.k==='fire'){touch(u,s,'stands in the fire');if(outU(u))return}if(u.burn){hurt(u,SA.has(u,'Firefighter')?Math.ceil(d6()/2):d6(),'f','burns');if(outU(u))return}if(F.some(s=>s.k==='gas')){hurt(u,d4(),'g','chokes on the gas');if(outU(u))return}
    if((u.daze||u.slow)&&SA.has(u,'Iron Nerve'))u.daze=u.slow=0;if(u.daze&&[u].concat(SA.near(u)).some(m=>m.hp>0&&SA.has(m,'Calm Under Fire'))){u.daze=0;say(u.name+': Calm Under Fire. The blast does not cost an action.')}if(u.daze){u.daze=0;u.act=Math.max(0,u.act-1);if(shown(u))say(u.name+' is still dazed and loses an action.')}if(u.slow){u.slow=0;u.act=Math.max(0,u.act-1);u.mv=Math.floor(u.mv/2);if(shown(u))say(u.name+' is slow and clumsy this turn.')}
    if(u.burn&&(u.side==='e'||u.npc||S.watch)&&u.act>0)douse(u)}
  function douse(u){if(!u.burn||u.act<1)return;u.act--;u.burn=0;if(shown(u))say(u.name+' puts the flames out.')}
  const pen=u=>((B.fire||[]).some(s=>s.k==='gas'&&inn(s,u))?1:0)+(u.ache>=S.round?1:0);
  const round=()=>{if(S.pings)S.pings=S.pings.filter(p=>p.r>=S.round);if(B.fire){B.fire.forEach(s=>{if(s.k==='fire'&&s.until<=S.round&&B.scars)B.scars.push({x:s.x+.5,y:s.y+.5,r:s.t==='fuel'?s.r*.8:1.2,s:B.scars.length})});B.fire=B.fire.filter(s=>s.until>S.round)}};
  /* squares nobody walks into by choice */
  const bad=(x,y)=>(B.fire||[]).some(s=>lv(s.y)===lv(y)&&Math.hypot(s.x-x,s.y-y)<=s.r+.3&&(s.k==='gas'||cells(s).sq.has(Math.round(y)*B.w+Math.round(x))));
  return{hurt,cells,splash,step,hot,mol,fiery,FIRES,after,turn,douse,pen,round,bad}
})();
