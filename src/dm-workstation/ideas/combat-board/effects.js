/* ===== WHAT THROWN THINGS LEAVE BEHIND: fire, burning people, gas, daze. The words are the item list's own (THROW_DEFS), each effect is counted here in rounds ===== */
const FXT=(function(){
  /* the ground a fire covers. Fuel runs out in tongues, never through a wall or a closed door; thermite stays where it lies */
  const CE=new WeakMap();function cells(s){const hot=s.t==='therm'||s.t==='melt',P=CE.get(s)||{},src=P.src||{x:s.x,y:s.y,r:hot?s.r:s.r*1.22};const F=BOARD.fill(B,src);if(P.F===F)return P.C;const half=new Map(),sq=new Map(),W2=B.w*2,sx=Math.round(s.x)*2+.5,sy=Math.round(s.y)*2+.5;let R=0;F.half.forEach((d,k)=>{const i=k%W2,j=(k-i)/W2,a=Math.atan2(j-sy,i-sx)/6.283*9+9,q=Math.floor(a),f=a-q,h=n=>H1((n+9)%9,s.s||1,31),e=h(q)+(h(q+1)-h(q))*f*f*(3-2*f);if(!hot&&d>.8&&d>s.r*(.68+.6*e))return;half.set(k,d);R=Math.max(R,d);const n=(j>>1)*B.w+(i>>1);sq.set(n,(sq.get(n)||0)+1)});for(const[k,n]of sq)if(n<2)sq.delete(k);const C={half,sq,R:R+.3};CE.set(s,{src,F,C});return C}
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
    if((u.daze||u.slow)&&SA.has(u,'Iron Nerve'))u.daze=u.slow=0;if(u.daze){u.daze=0;u.act=Math.max(0,u.act-1);if(shown(u))say(u.name+' is still dazed and loses an action.')}if(u.slow){u.slow=0;u.act=Math.max(0,u.act-1);u.mv=Math.floor(u.mv/2);if(shown(u))say(u.name+' is slow and clumsy this turn.')}
    if(u.burn&&(u.side==='e'||u.npc||S.watch)&&u.act>0)douse(u)}
  function douse(u){if(!u.burn||u.act<1)return;u.act--;u.burn=0;if(shown(u))say(u.name+' puts the flames out.')}
  const pen=u=>((B.fire||[]).some(s=>s.k==='gas'&&inn(s,u))?1:0)+(u.ache>=S.round?1:0);
  const round=()=>{if(S.pings)S.pings=S.pings.filter(p=>p.r>=S.round);if(B.fire){B.fire.forEach(s=>{if(s.k==='fire'&&s.until<=S.round&&B.scars)B.scars.push({x:s.x+.5,y:s.y+.5,r:s.t==='fuel'?s.r*.8:1.2,s:B.scars.length})});B.fire=B.fire.filter(s=>s.until>S.round)}};
  /* squares nobody walks into by choice */
  const bad=(x,y)=>(B.fire||[]).some(s=>lv(s.y)===lv(y)&&Math.hypot(s.x-x,s.y-y)<=s.r+.3&&(s.k==='gas'||cells(s).sq.has(Math.round(y)*B.w+Math.round(x))));
  return{hurt,cells,step,hot,mol,fiery,FIRES,after,turn,douse,pen,round,bad}
})();
