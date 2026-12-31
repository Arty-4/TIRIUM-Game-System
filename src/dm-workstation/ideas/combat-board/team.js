/* ===== FIRETEAMS: both sides fight in groups of up to four. They stay near each other, one half watches while the other half moves, each covers his own direction,
   and they close in when somebody's fire keeps heads down. Only factions that were trained for it (TRAINED in state.js): militias, gangs, conscripts, fanatics, guards and creatures fight for themselves. How well it works depends on rank and on the Teamwork setting ===== */
const TEAM=(function(){
  let run=null,T=new Map();const solo=u=>u.beast||u.rk==='sniper'||u.quit;
  function form(){run=S.run;T=new Map();let id=0;for(const s of['p','e']){const L=U.filter(u=>u.side===s&&!solo(u)&&!u.gone);const n=L.length<=5?L.length:L.length%4===1?3:4;while(L.length){const a=L.find(u=>/leader/.test(u.rk||''))||L[0],g=[a].concat(L.filter(u=>u!==a).sort((p,q)=>BOARD.dist(p,a)-BOARD.dist(q,a)).slice(0,(L.length===5&&s==='e'?3:L.length<=5?5:n)-1));g.forEach((u,i)=>{T.set(u.id,{k:id,i,g});L.splice(L.indexOf(u),1)});id++}}}
  const me=u=>{if(run!==S.run||!T.size)form();return T.get(u.id)},of=u=>{const t=me(u);return t?t.g.filter(m=>m===u||!outU(m)&&m.hp>0):[u]},mates=u=>of(u).filter(m=>m!==u),lead=u=>of(u)[0];
  /* 0 everyone for himself, 1 like one body */
  const str=u=>u.beast?0:isPl(u)?1:!trained(facU(u))?0:u.side==='p'?clamp(.45+.18*(u.t||0),0,1):clamp((dcU(u)[3]+.2)/.4,0,1)*clamp(.35+.18*(u.t||0),0,1);
  /* whose turn it is to stay and watch: every second one, and they change over every round */
  const base=u=>{const L=of(u);return L.length>1&&(L.indexOf(u)+S.round)%2===0};
  const works=u=>u.g&&u.ammo>0&&!GUNW.stuck(u);
  /* somebody's fire or eyes are on them right now */
  const backed=(u,L)=>live(u.side).some(m=>m!==u&&works(m)&&BOARD.dist(m,u)<34&&(m.zone||m.shotR>=S.round-1&&(L||[]).some(p=>BOARD.look(B,m,p).expo!=='unseen')));
  /* how much he wants to close in: only with somebody behind him */
  function push(u,L){const k=str(u);if(k<.2||!mates(u).length)return 1;if(L.length&&L.every(p=>p.sup||p.stun))return 1+.5*k;return backed(u,L)?1+.3*k:1-.45*k}
  function score(u,c,tgt){const k=str(u);if(k<.15)return 0;const M=mates(u);if(!M.length||u.fk)return 0;let d=99;M.forEach(m=>d=Math.min(d,BOARD.dist(m,c)));let s=-Math.min(3.5,Math.max(0,d-8)*.24)*k;if(base(u)&&c.x===u.x&&c.y===u.y)s+=.6*k;
    /* two guns on one man from two sides */
    if(tgt)for(const m of M){if(!works(m)||BOARD.dist(m,tgt)>50)continue;let a=Math.abs(Math.atan2(ry(c.y)-ry(tgt.y),c.x-tgt.x)-Math.atan2(ry(m.y)-ry(tgt.y),m.x-tgt.x));if(a>Math.PI)a=2*Math.PI-a;if(a>.6&&a<2.2){s+=.55*k;break}}return s}
  /* nobody in sight, but it is not over: half of them stay where they are and keep their guns up while the others go. true: he stays */
  function stays(u){const k=str(u);if(k<.35||!S.contact||(u.idle||0)>6||!works(u)||!base(u))return false;const M=mates(u).filter(m=>!base(m)&&BOARD.dist(m,u)<15);if(!M.length||!(MIND.recall(u).length||U.some(m=>m.shotR>=S.round-3)))return false;return Math.random()<.35+.6*k}
  /* the others go where the first one goes. Null: he picks his own way */
  function goal(u,all){const k=str(u),l=lead(u);if(k<.3||l===u||!l||outU(l))return null;const near=(x,y,r0,r1)=>{let b=null;all.forEach((n,q)=>{const X=q%B.w,Y=(q-X)/B.w,d=BOARD.dist({x:X,y:Y},{x,y});if(d<r0||d>r1||!free0(X,Y,u)||MIND.doorway(X,Y))return;const s=n+of(u).reduce((a,m)=>a+(m!==u&&BOARD.dist(m,{x:X,y:Y})<1.6?4:0),0);if(!b||s<b[0])b=[s,X,Y]});return b&&[b[1],b[2]]};
    if(BOARD.dist(l,u)>9)return near(l.x,l.y,2,5);return l.hg?near(l.hg[0],l.hg[1],1.5,5):null}
  /* which way to point his gun: not where somebody next to him already looks */
  function sector(u){const f=MIND.facing(u);if(!f||str(u)<.25)return f;const an=p=>Math.atan2(p[1]-ry(u.y)-.5,p[0]-u.x-.5),W=live(u.side).filter(m=>m!==u&&m.zone&&BOARD.dist(m,u)<14).map(m=>Math.atan2(m.zone.to[1]-ry(m.y)-.5,m.zone.to[0]-m.x-.5)),df=(a,b)=>Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b))),n=a=>W.filter(w=>df(w,a)<.55).length,a0=an(f);if(n(a0)<1)return f;let best=[n(a0)*2,f];for(const o of[.9,-.9,1.7,-1.7,2.6,-2.6]){const q=MIND.facing(u,a0+o);if(!q)continue;const a=an(q),L=Math.hypot(q[0]-u.x-.5,q[1]-ry(u.y)-.5);if(L<4||df(a,a0+o)>.8)continue;const s=n(a)*2+Math.abs(o)*.35;if(s<best[0])best=[s,q]}return best[1]}
  /* said out loud once a round, so you can see it is teamwork */
  let said='';function call(u){if(!shown(u))return;const m=mates(u).find(m=>m.zone&&BOARD.dist(m,u)<20),k=S.run+':'+S.round+':'+(me(u)||{}).k;if(!m||said===k)return;said=k;say(m.name+' covers '+u.name+' while he moves.')}
  return{of,mates,lead,str,base,backed,push,score,stays,goal,sector,call,form}
})();
