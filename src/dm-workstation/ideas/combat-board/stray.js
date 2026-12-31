/* ===== THE LINE OF FIRE: a bullet does not care who it was meant for. Everybody standing in it gets his own check against his own Evasion, friend or enemy.
   In front of the target: he can catch the round, and then it goes no further. Behind the target: only the rounds that miss get to him.
   A gun held above somebody's head shoots over him: crouched people in front of a standing shooter are safe.
   Shotguns: the pellets spread, and everybody the pattern reaches is checked. How much he takes depends on how many pellets go his way ===== */
const STRAY=(function(){
  const TALL={standing:1.12,crouched:.6,prone:.3},W=.4,isSG=a=>!!(a.g&&a.g.snd==='sg'&&!/slug|sabot/i.test((a.g.w&&a.g.w.ammo)||''));
  /* how far the pellets open up, in radians either way: about a meter across at 35 m, flechettes a little less */
  const pat=a=>/flech/i.test(a.g.w&&a.g.w.ammo||'')?.021:.03;
  function around(a,t,not){const L=a.lean||[0,0],ax=a.x+.5+L[0],ay=a.y+.5+L[1],tx=t.x+.5,ty=t.y+.5,D=Math.hypot(tx-ax,ty-ay)||1,ux=(tx-ax)/D,uy=(ty-ay)/D,z0=gunZ(a),z1=gunZ(t)*.8,R=[];if(lv(a.y)!==lv(t.y))return R;
    for(const b of U){if(b===a||b.id===a.id||b===t||not&&not.includes(b)||b.hp<=0||b.gone||b.quit||lv(b.y)!==lv(a.y))continue;const vx=b.x+.5-ax,vy=b.y+.5-ay,f=vx*ux+vy*uy,o=Math.abs(vx*uy-vy*ux);if(f<.6)continue;const z=z0+(z1-z0)*Math.min(1.25,f/D);R.push({u:b,f,o,D,an:Math.atan2(o,f),under:z>TALL[b.stance]})}return R.sort((x,y)=>x.f-y.f)}
  /* who would catch it: in front, and behind within reach */
  const front=(a,t,not)=>around(a,t,not).filter(q=>!(a.sa&&q.u.side===a.side&&SA.has(a,'Trigger Discipline'))&&q.o<W&&q.f<q.D-.4&&!q.under),behind=(a,t,not)=>around(a,t,not).filter(q=>q.o<W+(q.f-q.D)*.05&&q.f>=q.D-.4&&q.f<q.D+14&&!q.under);
  const cone=(a,t,not)=>isSG(a)?around(a,t,not).filter(q=>q.f<Math.max(12,q.D+7)&&q.an<pat(a)+Math.atan(.34/q.f)&&!q.under):[];
  /* the friends he would endanger by firing at t. sure: standing right in it */
  function friends(a,t){if(a.sa&&SA.has(a,'Trigger Discipline'))return[];const S0=new Set(),ok=q=>q.u.side===a.side&&BOARD.look(B,a,q.u).expo!=='unseen';front(a,t).filter(ok).forEach(q=>S0.add(q.u));cone(a,t).filter(q=>ok(q)&&q.f<q.D+3).forEach(q=>S0.add(q.u));return[...S0]}
  /* what everybody who decides for himself checks before he fires, reactions and Watch included. Wider than friends(): nobody just beside the line, and nobody
     further on where the misses go. That is what keeps two halves of a squad from shooting into each other */
  function safe(a,t){const seen=q=>q.u.side===a.side&&(!q.u.vis&&a.side==='p'||BOARD.look(B,a,q.u).expo!=='unseen'),A=around(a,t);for(const q of A){if(q.u.side!==a.side||q.under&&q.f<q.D)continue;if(q.f<q.D+1?q.o<.78:q.f<q.D+18&&q.o<.7+(q.f-q.D)*.06)if(seen(q))return false}return!cone(a,t).some(q=>q.u.side===a.side&&seen(q))}
  /* the lines the others are firing along. Nobody walks into one of those by himself */
  const lanes=u=>live(u.side).filter(m=>m!==u&&m.g&&m.ammo>0&&(m.shotR>=S.round-1||m.zone)).map(m=>{const e=byId(m.aim),q=m.zone?m.zone.to:e&&!outU(e)?[e.x+.5,ry(e.y)+.5]:null;return q&&lv(m.y)===lv(u.y)?[m.x+.5,ry(m.y)+.5,q[0],q[1]]:null}).filter(Boolean);
  const inLane=(L,x,y)=>L.some(l=>{const dx=l[2]-l[0],dy=l[3]-l[1],D=dx*dx+dy*dy||1,k=((x+.5-l[0])*dx+(ry(y)+.5-l[1])*dy)/D;return k>.04&&k<1.15&&Math.hypot(l[0]+dx*k-x-.5,l[1]+dy*k-ry(y)-.5)<.85});
  /* he decides for himself: enemies, friendly soldiers, and the players while you watch */
  const auto=a=>a.side==='e'||a.npc||S.watch;
  /* work it out for one target's rounds. Changes r: rounds somebody else caught are out of it. Gives back one result per person hit or shot at */
  function check(r,z,not){const a=r.a,t=r.t,M=new Map(),see=new Map(),look=u=>{if(!see.has(u))see.set(u,BOARD.look(B,a,u));return see.get(u)},roll=(u,i,k)=>{const L=look(u);if(L.expo==='unseen')return null;const q=rollRounds(a,u,L,{pen:z.pen,n:1,from:z.from+i,adj:z.adj,stray:1}),e=M.get(u)||{u,L,rounds:Array(r.out.length).fill('blk'),hits:[],at:[],shot:0};M.set(u,e);e.shot++;if(!q.hits.length)return false;const h=q.hits[0];if(k!=null)h.dmg=Math.max(1,Math.round(h.dmg*k));e.hits.push(h);e.at.push(i);e.rounds[i]='hit';return true};
    if(isSG(a)){const C=cone(a,t,not);r.out.forEach((o,i)=>{const N=new Map();for(let p=0;p<9;p++){const an=(Math.random()+Math.random()-1)*pat(a);let best=null;for(const q of C){const s=side(a,t,q.u);if(Math.abs(an-s*q.an)<Math.atan(.34/q.f)&&(!best||q.f<best.f))best=q}if(best)N.set(best.u,(N.get(best.u)||0)+1)}N.forEach((n,u)=>roll(u,i,Math.min(1,n/5)))});}
    else{const F=front(a,t,not),H=behind(a,t,not);if(F.length||H.length)for(let i=0;i<r.out.length;i++){let gone=false;for(const q of F)if(roll(q.u,i)){gone=true;break}if(gone){const j=r.at.indexOf(i);if(j>=0){r.at.splice(j,1);r.hits.splice(j,1)}r.out[i]='blk';continue}if(r.out[i]==='miss')for(const q of H)if(roll(q.u,i))break}}
    if(!M.size)return[];settle(r);return[...M.values()].filter(e=>e.hits.length).map(e=>{const q=settle({a,t:e.u,L:e.L,z:{},out:e.rounds,hits:e.hits,at:e.at});q.stray=1;return q})}
  function side(a,t,u){const L=a.lean||[0,0],ax=a.x+.5+L[0],ay=a.y+.5+L[1];return((t.x+.5-ax)*(u.y+.5-ay)-(t.y+.5-ay)*(u.x+.5-ax))>=0?1:-1}
  return{pat,safe,lanes,inLane,auto,check,friends,front,behind,cone,isSG}
})();
