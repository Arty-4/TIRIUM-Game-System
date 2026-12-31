/* ===== THE AI USES SPECIAL ACTIONS: the same buttons a player has, on characters the computer plays (a watched fight, a friend's turn). It lies on top of everything else he does ===== */
const SAAI=(function(){
  let deep=0;const on=u=>!!u&&S.aiT===u.id&&S.hand!==u.id&&!deep&&u.sa&&u.sa.length>0&&!outU(u),T=SAX.T;
  function can(u,n,t){const x=T[n],q=SA.LIB[n];if(!x||!SA.has(u,n)||SAX.kindOf(n)!=='act')return false;const c=x.c!=null?x.c:q[0]==='A'?1:0;if(u.act<c||x.o==='fight'&&u.sau[n]||x.o==='round'&&u.sau[n]===S.run+':'+S.round)return false;if(x.t==='self')return!(x.w&&x.w(u));if(!t)return false;if(x.t==='spot')return!(x.w&&x.w(u));const L=SAX.targets(u,x);return!!L&&L.includes(t)}
  async function go(u,n,t){deep++;const b=S.busy;PICK=u;try{if(shown(u))await wait(260);await SAX.fire1(u,n,t||u);u.sauN=(u.sauN||0)+1;(window.SALOG=window.SALOG||[]).push(u.name+': '+n)}finally{deep--;S.busy=b;PICK=null}await wait(420);return true}
  /* shots that are simply better than the usual burst */const SHOT=['Quick Draw','Fan the Room','Mozambique Drill','Corner Slice','Surprise Shot','Dead Center','Called Shot Specialist','Lead the Target','Walking Fire','Pin Them Down','Pop-Up Fire'];
  /* some special actions ask something (where to aim, which item). The computer answers for the people it plays. What is only for the DM's eyes still goes to him */
  let PICK=null;const d0=dialog;dialog=function(html,on1){if(!PICK||/Only you see this/.test(html))return d0(html,on1);const el=document.createElement('div');el.innerHTML=html;const K=[...el.querySelectorAll('[data-r]')].filter(b=>!b.disabled).map(b=>[b.dataset.r,b.textContent]),f=re=>K.find(k=>re.test(k[1])),q=/where at/i.test(html)?(Math.random()<.35?f(/head/i):f(/chest|torso/i))||K[0]:K.find(k=>!/^(no|cancel|never|back)/i.test(k[1]))||K[0];if(!q)return d0(html,on1);const v=on1(q[0],el);return v===undefined?d0(html,on1):Promise.resolve(v)};
  const v0=volley,r0=reload,a0=aid,s0=startTurn,w0=walk;
  volley=async function(a,L,n){if(!on(a)||!L.length||a.ai&&!window.NOTAL)return v0(a,L,n);const t=L[0],mates=live(a.side).filter(m=>m!==a&&m.g&&m.ammo>0&&sees(m,t)).length;
    if(a.act>1&&mates&&t.hp>t.max*.4)for(const k of['Focus Fire','Priority Target'])if(can(a,k,t)&&S.saF!==S.run+':'+S.round){S.saF=S.run+':'+S.round;await go(a,k,t);break}
    /* a machine gun keeps a group of them down before it aims at one */if(a.act>1&&a.g.cap===4){const near=live(a.side==='p'?'e':'p').filter(e=>!e.sup&&!e.beast&&BOARD.dist(e,t)<=3.2);if(near.length>1&&can(a,'Suppressing Volley',t)&&a.saS!==S.round){a.saS=S.round;return go(a,'Suppressing Volley',[t.x,t.y])}const m=live(a.side).find(m=>m!==a&&TACT.hot(m,m.x,m.y,m.stance).length>1);if(m&&a.saS!==S.round&&can(a,'Covering Fire',m)){a.saS=S.round;return go(a,'Covering Fire',m)}}
    if(L.length<2||SA.has(a,'Fan the Room'))for(const k of SHOT)if(can(a,k,t)&&Math.random()<.65)return go(a,k,t);
    return v0(a,L,n)};
  reload=async function(u,m){if(on(u))for(const k of['Tactical Reload','Shell Shuffle'])if(can(u,k))return go(u,k);return r0(u,m)};
  aid=async function(u,m,pick){if(on(u)&&!pick){if(m.rep.crit&&can(u,'CPR Hero',m))return go(u,'CPR Hero',m);if(can(u,'Field Surgery',m)&&!(m.hp<=0&&!m.rep.crit&&BLOOD.level(m)<2&&can(u,'Revive',m)))return go(u,'Field Surgery',m);if(m.hp<=0&&BLOOD.level(m)<2&&can(u,'Revive',m))return go(u,'Revive',m)}return a0(u,m,pick)};
  /* a closed door in the way: through it instead of stopping to open it */
  walk=async function(u,p,why){if(on(u)&&p&&p.length&&S.contact&&u.act>0&&!u.drag){const d=B.dr[WRECK.between([u.x,u.y],p[0])];if(d&&!d.open)for(const k of['Obstacle Crash','Dynamic Entry','Door Kick'])if(can(u,k)){await go(u,k);if(outU(u)||S.hand===u.id)return;p=p.filter((q,i)=>i>0||q[0]!==u.x||q[1]!==u.y);break}}return w0(u,p,why)};
  startTurn=function(u){const r=s0(u);if(r&&u&&(S.watch||u.npc||u.ai)&&u.sa&&u.sa.length&&S.contact&&!deep){const k='Burst of Speed',hot=TACT.hot(u,u.x,u.y,u.stance).length;if(hot>1&&SA.has(u,k)&&!u.sau[k]){u.sau[k]=1;u.mv+=mvMax(u);SA.S1(u,k,'He covers twice the ground.');(window.SALOG=window.SALOG||[]).push(u.name+': '+k)}}return r};
  return{can,go}
})();
