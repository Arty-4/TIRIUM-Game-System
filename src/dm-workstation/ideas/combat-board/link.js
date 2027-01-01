/* ===== LINK: the only place the board and the character sheets touch =====
   The board never works out an injury. It sends the raw damage, the type, the armor piercing and what the person is behind.
   Whoever owns that person answers:
     players  -> their own sheet      (its Hit box: cover, armor, body zone, injury, pain, medical tick)
     enemies  -> the DM Dashboard     (dmApply and tickSoldier on the soldier's card)
   In this preview both answers come from engine.js, which is the Dashboard's own code copied by a script. In the real build engine.js
   goes away, and ask/commit/tick/treat become messages to the sheet and calls into the Dashboard. */
const LINK=(function(){
  const T=TIRIUM,LV={new:['As created, level 1'],seasoned:['A few levels in, +3 Vit, +2 attack'],veteran:['Experienced, +6 Vit, +4 attack']};
  const soldier=(fid,role,rank)=>{const f=T.facById(fid);return T.genSoldier(f,role,T.resolveSkill(f,rank))};
  /* how somebody is doing, in the words the Dashboard uses */
  function report(sol){const st=sol.st,s=T.solStatus(sol),Z=[];for(let r=5;r<=11;r++){const l=st.limbs[r];Z.push({n:T.LIMB[r],f:Math.max(0,l.cur/l.max),cur:Math.round(l.cur),max:l.max,inj:(l.inj||'').split('\n').filter(Boolean).map(x=>x+(l.stages&&l.stages[x]?', stabilized':''))})}
    const sys=[['Airway',st.g13_airway],['Breathing',st.g14_breathing],['Circulation',st.g15_circulation],['Temperature',st.g16_temperature]].filter(x=>x[1]&&x[1]!=='Normal');
    return{code:s.code,out:s.cls==='dead',gone:s.code==='DOWN',why:s.note,f:T.soldierHealth(sol),vit:st.totalVitality,move:Number(st.z1_movePenalty)||0,pain:(st.e13_pain||'').split('\n').filter(Boolean),sys,zones:Z,hurt:Z.some(z=>z.inj.length||z.f<1)||sys.length>0}}
  const copy=o=>JSON.parse(JSON.stringify(o)),COV=['none','light','cover','hard'],CARM=[0,2,5,9],CNUM=[0,4,16,26],MIT=['b','p','sh'];
  /* one entry, exactly what a player would type: "6b ap 2". Cover is checked first, the way each side does it today */
  function enter(sol,h){const o={dmg:h.dmg,k:'hit',lines:[],loss:0},ap=h.noap?'no':h.ap==='+'?'+':h.ap||null,apn=ap==='+'?6:ap==='no'?0:Number(ap)||0;let d=h.dmg;
    /* a shotgun through drywall: nothing stops it, it only loses force */if(h.dry){if(h.expo==='full'||h.expo==='partial'&&Math.random()<.5){d=Math.max(1,Math.floor(d/2));o.k='slow'}h=Object.assign({},h,{mat:0})}
    if(h.mat>0&&(h.expo==='partial'||h.expo==='full')&&(MIT.includes(h.type)||h.type==='e'&&ap!=null)){
      if(sol.player){if(h.expo==='full'||Math.random()<.5){const a=Math.max(0,CARM[h.mat]-apn);if(ap==='no'||h.solid||Math.random()>=T.armorPenetrationChance(d,a))return Object.assign(o,{k:'stop'});const k=Math.max(0,Math.min(d-1,Math.round(a*(h.type==='p'?.25:.5))));d-=k;o.k='slow';o.soak=k}}
      else if(h.d!==20&&(h.expo==='full'||Math.random()<.5)){if(h.solid||h.noap||1+Math.floor(Math.random()*20)+apn<CNUM[h.mat])return Object.assign(o,{k:'stop'});d=Math.max(1,Math.floor(d/2));o.k='slow'}}
    const r=T.dmApply(sol,d,h.type,ap,h.row||'random');o.lines=r.lines;o.armor=/^Armor stops/.test(r.lines.find(x=>/^Armor/.test(x))||'');o.pierce=r.lines.some(x=>/^Armor fails/.test(x));o.loss=r.hp;o.zone=r.row?T.LIMB[r.row]:'';return o}
  /* ask: work it out on a copy, so the DM can look before it counts. commit: it counts */
  function ask(u,hits){if(typeof GUARD!=='undefined')GUARD.hold(u);const s=copy(u.sol),out=[];for(const h of hits)out.push(T.isOut(s)?{k:'hit',dmg:h.dmg,lines:[],loss:0,extra:1}:enter(s,h));return{u,s,out,hits,rep:ours(u,report(s)),was:u.rep}}
  function take(u,sol){u.sol=sol;show(u)}
  /* nobody on the players' side is ever dead. What would kill an enemy leaves them in critical condition: still down, still possible to bring back, very hard to do */
  const ours=(u,r)=>{if((u.side==='p'||u.fate&&u.fate.a)&&r.gone){r.gone=false;r.crit=true;r.why='In critical condition.'}return r};
  /* a limb at 0 HP is destroyed: one word for it, also for characters saved with the old ones */
  const words=sol=>{for(let r=5;r<=11;r++){const l=sol.st.limbs[r],t=String(l&&l.inj||'');if(!/disabled|limb destroyed/i.test(t))continue;const out=[];t.split(/\r?\n/).map(x=>x.trim()).filter(Boolean).forEach(x=>{const y=/^disabled$/i.test(x)?'Destroyed':/^limb destroyed$/i.test(x)?l.cur>0?'Mangled Limb':'Destroyed':x;if(y!=='Destroyed'||!out.includes(y))out.push(y)});l.inj=out.join('\n')}};
  function show(u){words(u.sol);const r=u.rep=ours(u,report(u.sol));if(u.wake&&r.out){r.out=false;r.f=Math.max(r.f,.12)}u.max=r.vit;u.hp=r.out?0:Math.max(.1,r.vit*r.f);u.dead=r.gone}
  const isMed=m=>!!m.sol.med||/medic/i.test(m.sol.label||m.role||'');
  /* an enemy who takes a killing hit is not always dead: often he lies there in critical condition, and his friends can still save him. Heads, blasts and the heaviest rounds leave little hope, and whoever is shot again on the ground is gone */
  function fate(q){const u=q.u;if(u.side!=='e'||u.beast)return;const hit=q.out.some(o=>o.loss>0);if(!hit)return;if(u.fate&&u.fate.a&&u.rep&&u.rep.out){if(Math.random()<.75)u.fate.a=0;return}if(u.fate)return;const r=report(q.s);if(!r.gone)return;const L=q.s.st.limbs,H=q.hits||[];let c=L[5].cur<=0?.5:.74;if(H.some(h=>h.type==='e'))c-=.22;if(H.some(h=>h.dmg>=15))c-=.15;if(q.heavy)c-=.4;if(H.length>6)c-=.1;if(u.up1)c*=.55;u.fate={a:Math.random()<c?1:0,n:3+Math.floor(Math.random()*4)}}
  /* he runs out of time when nobody gets to him. True when this was the end */
  function fading(u){if(!u.fate||!u.fate.a||!u.rep||!u.rep.out||!u.rep.crit)return false;if(--u.fate.n>0)return false;u.fate.a=0;show(u);return u.dead}
  const commit=q=>{fate(q);if(q.out.some(o=>o.loss>0)){q.u.stab=0;q.u.wake=0}q.u.sol=q.s;show(q.u);return q.u.rep};
  /* one medical tick, the same as the button on the Vitals tab */
  function tick(u){if(u.stab)return{L:[],fell:false,died:false};const b=u.rep;T.tickSoldier(u.sol);show(u);const a=u.rep,L=[];a.sys.forEach(s=>{const o=b.sys.find(x=>x[0]===s[0]);if(!o||o[1]!==s[1])L.push(s[0].toLowerCase()+': '+s[1].toLowerCase())});return{L,fell:!b.out&&a.out,died:b.out&&!b.gone&&a.gone}}
  /* one action, one item, the item his injuries need first */
  function withKit(m,p,f){if(m===p)return f(p.sol);const a=p.sol.meds,b=p.sol.med;p.sol.meds=T.medsOf(m.sol);p.sol.med=m.sol.med||/medic/i.test(m.sol.label||'');try{return f(p.sol)}finally{m.sol.meds=p.sol.meds;p.sol.meds=a;p.sol.med=b}}
  /* Bringing somebody back is never a roll. Items take away what is wrong with him, and when he is stable he comes back. No classes: whoever has the item can use it */
  const LAST=[['npa',/airway/i],['needle',/respir|breath/i],['txa',/circul/i],['blanket',/hypotherm/i]],LIFE=['gauze','seal','tq','burn','dress','suture','splint'],SUB=['dress','gauze','seal','suture','burn'],core=(s,k)=>{const c=T.aidPick(s,k);return c&&(c.row===5||c.row===6)&&!c.stab&&/bleed|chest|generic|burn/.test(c.kind||'')?c:null};
  const next=(m,p)=>{if(p.beast||p.rep.gone||!p.rep.hurt||p.rep.crit&&m===p&&p.rep.out)return null;const b=typeof KIT!=='undefined'&&KIT.best(m,p);if(b&&b.v>=6)return{k:'kit',n:b.x.name,x:b.x,o:b.o};const q=next0(m,p);return q||(b?{k:'kit',n:b.x.name,x:b.x,o:b.o}:null)};
  const next0=(m,p)=>withKit(m,p,s=>{const M=T.medsOf(s),has=k=>(M[k]||0)>0;let k=null;
    if(p.rep.crit){k=LIFE.find(k=>has(k)&&core(s,k))||SUB.find(has);return k?{k,n:T.MEDS.find(x=>x.k===k).n}:null}
    const urgent=p.rep.out?LAST.filter(q=>q[1].test(p.rep.why||'')).map(q=>q[0]):[];k=urgent.concat(T.MED_ORDER).find(k=>has(k)&&T.aidPick(s,k));return k?{k,n:T.MEDS.find(x=>x.k===k).n}:null});
  function treat(m,p,n){n=n||next(m,p);if(!n)return null;if(n.k==='limb')return KIT.limb(m,p,n.r);const crit=p.rep.crit;let line=n.k==='kit'?KIT.use(m,n.x,p,n.o):withKit(m,p,s=>{if(T.aidPick(s,n.k,n.row)){let L,g=0;/* the released sheet has no slipping tourniquet, only the Dashboard's soldiers do */do{const keep=copy({st:s.st,meds:s.meds});L=T.aidUse(s,n.k,n.row).line;if(p.side==='p'&&/slipped/.test(L)&&g++<40){s.st=keep.st;s.meds=keep.meds;continue}break}while(1);return L}const M=T.medsOf(s);M[n.k]--;return n.n+': bleeding packed, airway clear.'});
    if(line&&line.line){KIT.last=line.line;if(line.no)return{item:n.n,line:line.line};line=line.line}else KIT.last=line;
    /* nothing left on the head or chest that would kill him: he is stable */
    if(crit){if(p.fate)p.fate.n+=2;if(!LIFE.some(k=>core(p.sol,k))){steady(p);if(p.fate){p.fate=null;p.up1=1}}show(p);if(!p.rep.crit)line+=' He is stable.'}show(p);return{item:n.n,line}}
  const steady=p=>{for(const l of[5,6]){const z=p.sol.st.limbs[l];if(z.cur<=0)z.cur=1}};
  const spend=u=>{/* whatever there is most of */const M=T.medsOf(u.sol),k=Object.keys(M).filter(k=>M[k]>0).sort((a,b)=>M[b]-M[a])[0];if(k)u.sol.meds=Object.assign({},M,{[k]:M[k]-1})};
  const kit=u=>Object.values(T.medsOf(u.sol)).reduce((a,b)=>a+b,0)+(typeof KIT!=='undefined'?KIT.list(u).length:0);
  /* ---- shooting: the attack roll from the handbook, one line per round ---- */
  /* SHOTGUNS: how far they reach depends on the shell. Ideal bands (0 contact, 1 close, 2 near), and the distance in meters where it stops doing anything. 20 gauge carries a little less far, 23 mm further */
  const SHELL=[[/buckshot/i,'Buckshot',0,1,55],[/flechette/i,'Flechette',0,1,75],[/sabot/i,'Sabot',0,2,125],[/slug/i,'Slug',0,2,140],[/magnesium/i,'Magnesium',0,0,25]];
  const shell=g=>{if(!g||g.snd!=='sg'||!g.w)return null;const a=String(g.w.ammo||'Buckshot'),k=a+g.w.caliber;if(g._sh&&g._sh.key===k)return g._sh;const s=SHELL.find(q=>q[0].test(a))||SHELL[0],m=Math.round(s[4]*(/20 ?ga/i.test(g.w.caliber)?.85:/23x75/i.test(g.w.caliber)?1.3:1)/5)*5;return g._sh={key:k,n:s[1],band:[s[2],s[3]],m,sp:m/1.524}};
  /* too far for what is in the gun: nothing arrives */
  const far=(g,d)=>{const s=shell(g);return!!s&&d>s.sp},bandG=g=>g?(shell(g)||g).band:null;
  /* DEPLOYED, by itself: prone, leaning out round something, or resting the gun on something low right in front of him */
  const brace=(a,t,L)=>!a||a.beast?'':a.stance==='prone'?'prone':a.ef&&a.ef.length&&EF.has(a,'brace')?'top':L&&L.lean?'corner':t&&BOARD.rest(window.CURB,a,t)?'top':'';
  /* his rule: Watch and opportunity shots only inside the range bands of the gun in hand, in squares. An SMG not from far away, a sniper rifle not at arm's length */
  const EDGE=[0,3.281,16.404,52.493,196.85,1e9],reach=g=>{if(!g)return[1,0];const q=bandG(g)||[0,4],s=shell(g);return[EDGE[q[0]],Math.min(EDGE[q[1]+1],s?s.sp:1e9)]},inBand=(g,d)=>{const r=reach(g);return d>=r[0]&&d<=r[1]};
  const off=(g,b)=>{const q=bandG(g);if(!q)return 0;return b<q[0]?q[0]-b:b>q[1]?b-q[1]:0},dN=n=>1+Math.floor(Math.random()*n);
  function dmgOf(g,b){const r=T.weaponDamage(g.w,g.w.ammo,T.RANGE_BANDS[b]);return{dmg:r.total,ap:r.ap||0,noap:r.noap}}
  const C=new Map(),memo=(k,f)=>{let v=C.get(k);if(v===undefined){v=f();C.set(k,v)}return v};
  /* what a gun does on average, for the AI and for the words on screen */
  const S0=(g,b)=>memo('s|'+g.w.id+'|'+g.w.ammo+'|'+b,()=>Array.from({length:160},()=>dmgOf(g,b)));
  const thru=(g,b,mat,player)=>memo('t|'+g.w.id+'|'+g.w.ammo+'|'+b+'|'+mat+'|'+!!player,()=>S0(g,b).reduce((a,h)=>a+(player?h.noap?0:T.armorPenetrationChance(h.dmg,Math.max(0,CARM[mat]-h.ap)):Math.max(0,Math.min(1,(21-CNUM[mat]+h.ap)/20))),0)/160);
  const bite=(g,b,arm)=>memo('b|'+g.w.id+'|'+g.w.ammo+'|'+b+'|'+arm,()=>S0(g,b).reduce((a,h)=>{const r=Math.max(0,arm-h.ap),p=h.noap&&r?0:T.armorPenetrationChance(h.dmg,r);return a+p*h.dmg+(1-p)*Math.min(h.dmg*.7,h.dmg*h.dmg/16)},0)/160);
  const rec=(g,i,prone,mit)=>T.computeGradualRecoilPenalty(i+1,g.ref||g.rof,prone,mit||0);
  /* drywall does not stop a shotgun, whatever it fires (burning pellets aside). Other guns roll against light cover */
  const DRY=o=>!!o&&/drywall/i.test(o.stuff||'')&&!o.solid,dry=(g,o)=>{const s=shell(g);return!!s&&s.n!=='Magnesium'&&(o===true||DRY(o))};
  const word=p=>p<.1?'stop':p<.55?'slow':'thru';
  return{DRY,dry,fading,shell,far,reach,inBand,bandG,brace,steady,spend,T,LV,soldier,report,ask,commit,tick,next,treat,kit,show,off,dN,dmgOf,thru,bite,rec,word,COV,CARM,CNUM,move:u=>u.rep?u.rep.move:0,throwDef:n=>T.nadeDef(n)}
})();
