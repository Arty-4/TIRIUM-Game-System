/* ===== WHAT THROWN THINGS LEAVE BEHIND: fire, burning people, gas, daze. The words are the item list's own (THROW_DEFS), each effect is counted here in rounds ===== */
const FXT=(function(){
  const inn=(s,u)=>s.k==='gas'?BOARD.fill(B,s).sq.has(Math.round(u.y)*B.w+Math.round(u.x)):lv(s.y)===lv(u.y)&&Math.hypot(s.x-u.x,s.y-u.y)<=s.r+.3,d4=()=>1+Math.floor(Math.random()*4),d6=()=>1+Math.floor(Math.random()*6);
  const add=(k,x,y,r,n)=>(B.fire=B.fire||[]).push({k,x,y,r,until:S.round+n,s:Math.random()*99});
  /* one flat hit on somebody's own sheet */
  function hurt(t,n,type,why){let q=LINK.ask(t,[{dmg:n,type,expo:'open',mat:0,ap:null}]);if(t.side==='p'&&!t.npc&&q.rep.out){const r=GUARD.rule(t);if(r==='miss'||r==='graze')q=LINK.ask(t,[{dmg:1,type,expo:'open',mat:0}]);if(q.rep.out&&(r==='miss'||r==='graze'))q=LINK.ask(t,[])}struck(t,q,{x:t.x+.5,y:t.y+.5,b:1});if(shown(t)){hurtTxt(t,n);say(t.name+' '+why+(t.hp<=0?' and goes down.':'.'))}injuries(t,q)}
  /* right after the blast */
  function after(N,h,T){const d=N.def;if(!d)return;const at=T.filter(t=>t.hp>0);if(d==='wp'){(B.smoke=B.smoke||[]).push({x:h[0],y:h[1],r:5,until:S.round+2+d4(),s:Math.random()*99});at.forEach(t=>light(t))}else if(d==='fire'){add('fire',h[0],h[1],N.full,d4());at.forEach(t=>light(t))}else if(d==='thermite'){add('fire',h[0],h[1],1,2);at.forEach(t=>light(t));const o=B.at(...h);if(o)WRECK.chip(o,null,60)}else if(d==='gas')add('gas',h[0],h[1],N.full,2+d4());else if(d==='nonlethal')at.forEach(t=>{t.ache=S.round+1});vis()}
  const light=t=>{if(!t.burn){t.burn=1;if(shown(t)){HITFX.pop(t,'burn',now()+200);say(t.name+' is on fire.')}}};
  /* his turn starts: he burns, chokes, or shakes it off */
  function turn(u){if(outU(u))return;MEL.bleed(u);if(outU(u))return;const F=(B.fire||[]).filter(s=>inn(s,u));if(F.some(s=>s.k==='fire'))light(u);if(u.burn){hurt(u,SA.has(u,'Firefighter')?Math.ceil(d6()/2):d6(),'f','burns');if(outU(u))return}if(F.some(s=>s.k==='gas')){hurt(u,d4(),'g','chokes on the gas');if(outU(u))return}
    if((u.daze||u.slow)&&SA.has(u,'Iron Nerve'))u.daze=u.slow=0;if(u.daze){u.daze=0;u.act=Math.max(0,u.act-1);if(shown(u))say(u.name+' is still dazed and loses an action.')}if(u.slow){u.slow=0;u.act=Math.max(0,u.act-1);u.mv=Math.floor(u.mv/2);if(shown(u))say(u.name+' is slow and clumsy this turn.')}
    if(u.burn&&(u.side==='e'||u.npc||S.watch)&&u.act>0)douse(u)}
  function douse(u){if(!u.burn||u.act<1)return;u.act--;u.burn=0;if(shown(u))say(u.name+' puts the flames out.')}
  const pen=u=>((B.fire||[]).some(s=>s.k==='gas'&&inn(s,u))?1:0)+(u.ache>=S.round?1:0);
  const round=()=>{if(S.pings)S.pings=S.pings.filter(p=>p.r>=S.round);if(B.fire)B.fire=B.fire.filter(s=>s.until>S.round)};
  /* squares nobody walks into by choice */
  const bad=(x,y)=>(B.fire||[]).some(s=>lv(s.y)===lv(y)&&Math.hypot(s.x-x,s.y-y)<=s.r+.3);
  function draw(L){(B.fire||[]).forEach(s=>{if(lv(s.y)>L)return;const n=s.k==='gas'?30:22;for(let i=0;i<n;i++){const a=H1(s.s,i,1)*6.283,r=Math.sqrt(H1(i,s.s,2))*s.r,x=s.x+.5+Math.cos(a)*r,y=clamp(s.y+.5+Math.sin(a)*r,...rowsOf(s.y));if(s.k==='gas'){const p=pr(x,y,iso()?.15+H1(s.s,i,3)*.8:0),z=cam.z*(.7+.6*H1(i,s.s,4));g.fillStyle='rgba(188,196,120,.17)';g.beginPath();g.ellipse(p[0],p[1],z,z*.7,0,0,7);g.fill()}else{const p=pr(x,y),h=cam.z*(.45+.6*H1(s.s,i,3)),w=h*.32;for(const[k,c]of[[1,'rgba(226,88,34,.7)'],[.62,'rgba(255,190,70,.85)']]){g.fillStyle=c;g.beginPath();g.moveTo(p[0]-w*k,p[1]);g.quadraticCurveTo(p[0]-w*k*.9,p[1]-h*k*.6,p[0],p[1]-h*k);g.quadraticCurveTo(p[0]+w*k*.9,p[1]-h*k*.6,p[0]+w*k,p[1]);g.fill()}}}});}
  return{hurt,after,turn,douse,pen,round,bad,draw}
})();
