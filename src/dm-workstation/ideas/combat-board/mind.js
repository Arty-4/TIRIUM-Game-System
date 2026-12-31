/* ===== WHAT EACH OF THEM KNOWS: only what he saw, heard, was told, or can work out. Nobody thinks with the true position of a man he has not noticed, and to begin with he does not even know there is anybody ===== */
const MIND=(function(){
  /* rooms that were looked into are called out, so those are shared by a side. Where people are is not: everybody has his own memory of that */
  const of=side=>{const M=S.minds&&S.minds.run===S.run&&S.minds.B===B?S.minds:(S.minds={run:S.run,B,radio:[],p:{clr:new Map()},e:{clr:new Map()}});return M[side]},key=(x,y)=>y*B.w+x,foes=side=>live(side==='p'?'e':'p');
  const RANK={saw:3,told:2,heard:1,guess:0},ang=(a,b)=>Math.atan2(ry(b.y)-ry(a.y),b.x-a.x);let V=0;
  /* at: where he thinks they are. nt: who he sees right now. aw: 0 suspects nothing, 1 on guard, 2 knows there is a fight. dir: which way he looks */
  const me=u=>{if(u.mi&&u.mi.run===S.run&&u.mi.B===B)return u.mi;const k=u.side==='e'?BHV.val('alert'):'',m=u.mi={run:S.run,B,at:new Map(),nt:new Set(),rl:new Map(),told:new Map(),fnd:new Set(),aw:isPl(u)?2:u.side==='p'?1:k==='no'?0:k==='known'?2:1,dir:u.side==='p'?0:Math.PI+(k==='no'?(Math.random()-.5)*3.4:(Math.random()-.5)*.8),at0:[u.x,u.y]};
    if(k==='known')live('p').forEach(p=>{const q=jig(p.x,p.y,6);m.at.set(p.id,{x:q[0],y:q[1],r:S.round,k:'guess'})});return m};
  const sees1=(m,x,y)=>BOARD.look(B,m,{x,y,stance:'crouched',lean:null,side:'z'}).expo!=='unseen';
  /* a square near there he could really be on */
  function jig(x,y,e){if(e)for(let k=0;k<14;k++){const X=x+Math.round((Math.random()*2-1)*e),Y=y+Math.round((Math.random()*2-1)*e),o=B.in(X,Y)&&B.at(X,Y);if(B.in(X,Y)&&(!o||o.pass)&&lv(Y)===lv(y)&&!isVoid(X,Y))return[X,Y]}return[x,y]}
  const dice1=(m,k)=>{const q=m.rl.get(k);if(q&&q[0]===S.round)return q[1];const v=Math.random();m.rl.set(k,[S.round,v]);return v};
  /* ---- eyes. Having a line of sight is not the same as noticing somebody: distance, light, how he moves, how much of him shows, and which way the other one looks */
  function chance(w,f,L){const m=me(w),d=BOARD.dist(w,f),night=S.light==='night',lit=!night||LIGHT.lit(f.x,f.y),shot=f.shotR===S.round;let R=lit?75:w.nvOn||!w.drk?45:12;if(/rain|storm|snow/.test(S.wx))R*=.8;if(shot&&!(f.g&&f.g.sup))R=Math.max(R,70);
    let p=(1.35-d/R)*({standing:1,crouched:.8,prone:.5})[f.stance]*({open:1,partial:.8,hides:.45})[L.expo];if(!(p>0))p=0;p*=f.dash===2?1.35:f.dash?1.2:f.care?.55:1;p*=[.75,1.1,1.5][m.aw]*(.8+.1*(w.t==null?2:w.t));if(shot)p*=f.g&&f.g.sup?1.6:3;/* a laser gives him away: a visible one to everybody, an IR one to whoever has night vision */if(night&&f.laser&&f.beam&&f.aim&&hasLaser(f)&&(f.laser!=='ir'||w.nvOn))p=Math.max(p*1.5,.45);const q=m.at.get(f.id);if(q&&BOARD.dist(q,f)<4)p*=2;
    const a=Math.abs(Math.atan2(Math.sin(ang(w,f)-m.dir),Math.cos(ang(w,f)-m.dir)));p*=a<1.05?1:a<1.8?.6:[.08,.35,.55][m.aw];if(f.sa&&f.sa.length)p*=SA.stealth(f);if(f.ef&&f.ef.length&&(EF.has(f,'ghost')||EF.has(f,'nest')))p*=EF.has(f,'ghost')?.12:.4;if(d<3&&a<1.2)p=1;return Math.min(p,d<4&&a<1.8?1:.97)}
  function note(w,f){const m=me(w),L=!w.stun&&sees(w,f);if(!L){if(m.nt.delete(f.id))V++;return false}if(m.nt.has(f.id)){const q=m.at.get(f.id);if(!q||q.x!==f.x||q.y!==f.y||q.r!==S.round||q.k!=='saw')learn(w,f,'saw',f.x,f.y);return true}
    if(!human(w)&&chance(w,f,L)<=dice1(m,f.id))return false;m.nt.add(f.id);V++;const was=m.aw;learn(w,f,'saw',f.x,f.y);if(was===2)tell(w);return true}
  /* what he takes in. Better information is not replaced by worse */
  function learn(w,f,k,x,y,o){const m=me(w),q=m.at.get(f.id);o=o||{};if(!o.aw)m.aw=2;else m.aw=Math.max(m.aw,o.aw);if(q&&(q.r===S.round&&RANK[q.k]>RANK[k]||k==='guess'&&S.round-q.r<=1&&q.k!=='guess'))return false;
    m.at.set(f.id,{x,y,r:o.r==null?S.round:o.r,k,sure:k==='saw'||k==='told',gun:o.gun,sp:q&&BOARD.dist(q,{x,y})<3?q.sp:0,sx:k==='saw'?x:q&&q.sx,sy:k==='saw'?y:q&&q.sy});V++;if(!m.nt.size||k==='saw')m.dir=ang(w,{x,y});return true}
  /* the one who is moving, against everybody else: both ways */
  function scan(u){foes(u.side).forEach(f=>{note(f,u);note(u,f)})}
  const spots=(w,f)=>human(w)?!!sees(w,f):me(w).nt.has(f.id),eyes=u=>foes(u.side).filter(f=>me(u).nt.has(f.id));
  /* ---- ears. Walls swallow a lot of it, and it only tells him roughly where */
  const wallsBetween=(a,b)=>lv(a.y)!==lv(b.y)?8:Math.min(12,BOARD.ray(B,a.x+.5,a.y+.5,b.x+.5,b.y+.5).filter(h=>h.o.tall&&h.o.mat).length*3);
  function noise(at,R,by,kind){if(kind!=='gun'&&S.gunR===S.run+':'+S.round)R*=.6;live(by.side==='p'?'e':'p').forEach(w=>{if(human(w)||w===by)return;const m=me(w);if(m.nt.has(by.id))return;const d=BOARD.dist(w,at);if(d>R)return;const e=d+wallsBetween(w,at);if(e>R)return;if(kind==='gun'){const p=jig(at.x,at.y,1+Math.round(3*e/R));learn(w,by,'heard',p[0],p[1],{gun:1});return}
    /* steps could be one of his own. Somebody who suspects nothing often thinks so */if(!m.aw&&dice1(m,'n'+by.id)<.5)return;const p=jig(at.x,at.y,e<R*.5?1:2);learn(w,by,'heard',p[0],p[1],{aw:1})})}
  const step=(u,careful)=>{if(!human(u)&&u.side==='e'&&!S.watch&&!U.some(w=>w.npc))return;{const q=u.sa&&u.sa.length?SA.quiet(u,careful,'step'):1;if(q<.1)return;if(q<1)return noise(u,1.2,u,'step')}noise(u,u.dash===2?12:u.dash?9:careful?1.5:u.stance==='standing'?6.5:u.stance==='prone'?2:4.5,u,'step')};
  /* a shot: the other side hears where it came from, his friends hear that it has started, and whoever sees him fire can guess what he is firing at */
  function heard(a,T){S.gunR=S.run+':'+S.round;const R=a.g&&a.g.sup?SA.has(a,'Silent Weapon')?4:14:isMG(a.g)?70:55;noise(a,R,a,'gun');live(a.side).forEach(m=>{if(m===a||human(m))return;const d=BOARD.dist(m,a);if(d>R||d+wallsBetween(m,a)>R)return;me(m).aw=2;if(!T||d>40||!sees1(m,a.x,a.y))return;T.forEach(t=>{if(t&&t.side!==a.side&&!me(m).nt.has(t.id)){const p=jig(t.x,t.y,2+Math.round(BOARD.dist(a,t)*.08));learn(m,t,'guess',...p)}})});
    (T||[]).forEach(t=>t&&under(t,a))}
  /* shot at by somebody he does not see: he knows the direction, not the place */
  function under(t,a){if(human(t)||outU(t)||t.side===a.side)return;const m=me(t);m.aw=2;if(m.nt.has(a.id))return;learn(t,a,'guess',...jig(a.x,a.y,2+Math.min(4,Math.round(BOARD.dist(a,t)*.12))))}
  function boom(x,y){S.gunR=S.run+':'+S.round;U.forEach(w=>{if(!human(w)&&!outU(w)&&Math.hypot(w.x-x,ry(w.y)-ry(y))<80)me(w).aw=2})}
  /* a friend goes down in front of him */
  function fell(t){live(t.side).forEach(m=>{if(m!==t&&!human(m)&&BOARD.dist(m,t)<40&&sees1(m,t.x,t.y)){me(m).aw=2;me(m).fnd.add(t.id)}})}
  /* ---- mouths. By voice as far as it carries, by radio when they have been taught to. The radio message arrives when the other one has his turn, and not at all if the man who sends it is down by then */
  const radio=u=>!(u.side==='e'&&S.jam===S.run)&&!u.beast&&(u.side==='p'||/sof|west|east|pmc|police|ghost|guard/.test(docOf(facU(u))))&&(u.t==null||u.t>0||isPl(u));
  function tell(u){if(u.beast||outU(u))return;const m=me(u),L=[];m.at.forEach((q,id)=>{if(q.r!==S.round||q.k!=='saw'&&q.k!=='heard')return;const o=m.told.get(id);if(o&&o[0]===S.round&&Math.hypot(o[1]-q.x,o[2]-q.y)<3)return;m.told.set(id,[S.round,q.x,q.y]);L.push([byId(id),q])});if(!L.length)return;if(u.t===0&&!isPl(u)&&Math.random()<.25)return;of(u.side);
    live(u.side).forEach(w=>{if(w===u||human(w)||w.beast)return;const d=BOARD.dist(u,w),v=d<=16&&d+wallsBetween(u,w)<=16;if(v)L.forEach(([f,q])=>{const g=me(w);if(!g.nt.has(f.id))learn(w,f,'told',...jig(q.x,q.y,q.k==='saw'?1:2),m.aw<2?{aw:1}:{})});else if(radio(u)&&radio(w))L.forEach(([f,q])=>S.minds.radio.push({to:w.id,by:u.id,f:f.id,r:S.round,at:jig(q.x,q.y,2),aw:m.aw}))})}
  function listen(u){of(u.side);const R=S.minds.radio;if(!R.length)return;S.minds.radio=R.filter(q=>{if(q.to!==u.id)return S.round-q.r<3;const f=byId(q.f),b=byId(q.by);if(f&&b&&!outU(f)&&!outU(b)&&!me(u).nt.has(f.id))learn(u,f,'told',q.at[0],q.at[1],{r:q.r,aw:q.aw});return false})}
  /* ---- and thinking. He looks at the place where somebody was, and nobody is there: he must have gone behind the closest thing that hides him */
  function moveOn(u,id,q){if(q.mv){me(u).at.delete(id);V++;return}const R=BOARD.reach(B,{x:q.x,y:q.y,side:'z'},6,new Map());let b=null,n=0;for(const[k,c]of[...R].sort((a,z)=>a[1]-z[1])){if(n>45||b&&c>b[0]+2)break;const x=k%B.w,y=(k-x)/B.w;if(!c||lv(y)!==lv(q.y))continue;n++;if(sees1(u,x,y))continue;const s=c+Math.random()*2;if(!b||s<b[0])b=[s,x,y]}if(!b){me(u).at.delete(id);V++;return}q.sx=q.sx==null?q.x:q.sx;q.sy=q.sy==null?q.y:q.sy;q.x=b[1];q.y=b[2];q.k='guess';q.sure=0;q.mv=1;V++}
  function mull(u){const m=me(u);m.at.forEach((q,id)=>{const f=byId(id);if(!f||outU(f)){m.at.delete(id);m.nt.delete(id);V++;return}if(m.nt.has(id))return;if(S.round-q.r>({saw:6,told:5,heard:4,guess:4})[q.k]){m.at.delete(id);V++;return}if((f.x!==q.x||f.y!==q.y)&&BOARD.dist(u,q)<30&&sees1(u,q.x,q.y))moveOn(u,id,q)});
    /* one of his own lies there */U.forEach(t=>{if(t.side===u.side&&t.hp<=0&&!t.gone&&!m.fnd.has(t.id)&&BOARD.dist(t,u)<16&&sees1(u,t.x,t.y)){m.fnd.add(t.id);const was=m.aw;m.aw=2;if(was<2){if(shown(u))say(u.name+' finds '+t.name+'.');live(u.side).forEach(w=>{if(w!==u&&BOARD.dist(w,u)<=16)me(w).aw=Math.max(me(w).aw,2)})}}})}
  /* what a side sees now */
  function update(side){const T=live(side),F=foes(side);T.forEach(w=>{if(!human(w)||U.some(x=>x.npc))F.forEach(f=>note(w,f))})}
  /* the start and the end of his turn */
  function wake(u){listen(u);mull(u);tell(u)}
  /* the ground one man can look over from where he stands */
  function sweep(u){const M=of(u.side),R=WX.indoor(u.x,u.y)?14:18,o=lv(u.y)*(B.fh?stepY():0);for(let y=Math.max(o,u.y-R);y<=Math.min(o+BH()-1,u.y+R);y++)for(let x=Math.max(0,u.x-R);x<=Math.min(B.w-1,u.x+R);x++){if((x-u.x)**2+(y-u.y)**2>R*R)continue;if(!BOARD.ray(B,u.x+.5,u.y+.5,x+.5,y+.5).some(h=>h.o.tall&&h.o.mat))M.clr.set(key(x,y),S.round)}}
  /* stand-ins for the people he does not see but thinks he can place. fr: from this round or the last one, good enough to plan around */
  const ghost=(id,q)=>{const f=byId(id);return f&&!outU(f)?Object.assign(Object.create(f),{x:q.x,y:q.y,stance:'crouched',lean:null,ghost:1,sure:q.sure,q,fr:S.round-q.r<=1&&(q.k!=='guess'||q.r===S.round)}):null};
  const recall=u=>[...me(u).at].map(([id,q])=>ghost(id,q)).filter(Boolean).sort((a,b)=>BOARD.dist(a,u)-BOARD.dist(b,u));
  function known(u){const m=me(u),k=V+':'+S.round;if(m.k!==k){m.k=k;m.L=foes(u.side).filter(f=>m.nt.has(f.id)).concat([...m.at].filter(([id])=>!m.nt.has(id)).map(([id,q])=>ghost(id,q)).filter(g=>g&&g.fr))}return m.L.filter(p=>!outU(p))}
  /* nobody told him, he saw nothing, he heard nothing */
  const calm=u=>u.side==='e'&&!u.ord&&(me(u).aw===0||me(u).aw===1&&!S.contact&&!me(u).at.size);
  /* he does his rounds: a few steps, a look around, never far from his post */
  async function patrol(u){const m=me(u),h=u.home||m.at0,far=m.aw?13:8,post=u.rk==='sniper'||doc().obj==='defend';u.stance=u.rk==='sniper'?u.stance:'standing';u.care=false;if(!post&&Math.random()<.6){const R=BOARD.reach(B,u,Math.max(3,Math.ceil(u.mv*.6)),occ()),C=[...R].filter(([k,c])=>{const x=k%B.w,y=(k-x)/B.w;return c>1&&Math.hypot(x-h[0],y-h[1])<=far&&!doorway(x,y)&&free0(x,y,u)}),c=pick(C);if(c){await walk(u,pathTo(R,c[0]%B.w,Math.floor(c[0]/B.w)));return}}
    m.dir+=(Math.random()-.5)*2.6;const f=facing(u,m.dir);if(f)m.dir=Math.atan2(f[1]-u.y-.5,f[0]-u.x-.5)}
  /* for the DM: what the person under the pointer believes */
  const mood=u=>{const m=me(u),n=eyes(u).length,L=[...m.at.values()].filter(q=>q.k!=='saw'||q.r<S.round).length;return n?'Sees '+(n===1?'one of them':n+' of them')+'.':m.aw===0?'Suspects nothing.':L?'Does not see anybody. Thinks he knows where '+(L===1?'one of them is':L+' of them are')+'.':m.aw===1?'On guard, but has not noticed anybody.':'Knows there is a fight, not where they are.'};
  function draw(){if(S.view!=='dm'||!S.hov||!S.live)return;const u=U.find(x=>x.x===S.hov[0]&&x.y===S.hov[1]&&!outU(x)&&!human(x));if(!u)return;const m=me(u),a=pr(u.x+.5,u.y+.5,iso()?.5:0);m.at.forEach((q,id)=>{const f=byId(id);if(!f||outU(f))return;const c={saw:'#ff6b60',told:'#f3b63f',heard:'#78bef5',guess:'#c9ced3'}[q.k],p=pr(q.x+.5,q.y+.5,0);poly(quad(q.x+.06,q.y+.06,.88,.88),null,c,2.5);g.strokeStyle=c;g.lineWidth=1.6;g.setLineDash([4,5]);g.beginPath();g.moveTo(...a);g.lineTo(...p);g.stroke();g.setLineDash([]);g.fillStyle='#0a0d10';g.font='700 12px Inter,Arial';g.textAlign='center';g.textBaseline='middle';const t=({saw:'Seen',told:'Told',heard:'Heard',guess:'Guess'})[q.k],w=g.measureText(t).width+10;g.fillStyle=c;g.fillRect(p[0]-w/2,p[1]-8,w,16);g.fillStyle='#0a0d10';g.fillText(t,p[0],p[1])})}
  /* where to look next: the last place somebody was, otherwise the closest room nobody has checked lately. Everybody takes a different one */
  function goal(u,all){const M=of(u.side),mates=live(u.side).filter(m=>m!==u&&m.hg),taken=(x,y)=>mates.reduce((a,m)=>a+(Math.hypot(m.hg[0]-x,m.hg[1]-y)<7?1:0),0),h=u.hg;let b=null;
    for(const f of recall(u)){let n=null;for(let j=-2;j<3;j++)for(let i=-2;i<3;i++){const k=key(f.x+i,f.y+j);if(B.in(f.x+i,f.y+j)&&all.has(k)&&(n==null||all.get(k)<n[0]))n=[all.get(k),f.x+i,f.y+j]}if(!n)continue;const s=n[0]*.8+taken(n[1],n[2])*5-12;if(!b||s<b[0])b=[s,n[1],n[2]]}
    if(b)return[b[1],b[2]];if(h&&all.has(key(...h))&&!(S.round-(M.clr.get(key(...h))??-99)<9))return h;
    all.forEach((n,k)=>{if(n<2||S.round-(M.clr.get(k)??-99)<9)return;const x=k%B.w,y=(k-x)/B.w;if((x+y)%2)return;const s=n+taken(x,y)*11+(u.hj=u.hj||Math.random())*((x*7+y*13)%5);if(!b||s<b[0])b=[s,x,y]});return b?[b[1],b[2]]:null}
  const doorway=(x,y)=>{const V=(a,b)=>B.V[a+','+b],H=(a,b)=>B.H[a+','+b],t=e=>e&&e.tall&&!e.glass,op=k=>B.dr[k];return!!(op('V'+x+','+y)||op('V'+(x+1)+','+y)||op('H'+x+','+y)||op('H'+x+','+(y+1)))||t(V(x,y-1))&&t(V(x,y+1))&&!t(V(x,y))||t(V(x+1,y-1))&&t(V(x+1,y+1))&&!t(V(x+1,y))||t(H(x-1,y))&&t(H(x+1,y))&&!t(H(x,y))||t(H(x-1,y+1))&&t(H(x+1,y+1))&&!t(H(x,y+1))};
  /* nobody in sight: go and find them. Returns the plan for this turn, or the one he had when he is meant to stay put */
  function hunt(u,b,stay){if(!b||u.beast||b.brk||u.fk||known(u).length)return b;const R0=recall(u);if(stay){return b}
    /* friends of the players keep close to them unless there is somebody to go after */
    let all=null,full=null;const lead=u.npc&&!S.watch&&live('p').filter(isPl).sort((a,c)=>BOARD.dist(a,u)-BOARD.dist(c,u))[0];if(lead&&!R0.length){if(BOARD.dist(lead,u)<=7)return Object.assign({},b,{path:[],x:u.x,y:u.y});all=BOARD.reach(B,u,999,occ());let n=null;all.forEach((d,k)=>{const x=k%B.w,y=(k-x)/B.w,q=BOARD.dist(lead,{x,y});if(q>=2&&q<=5&&(!n||d<n[0]))n=[d,x,y]});if(!n)return b;full=pathTo(all,n[1],n[2])}
    else{if(!S.contact&&!R0.length&&u.side==='e'&&(u.idle||0)<2)return b;all=BOARD.reach(B,u,999,occ());const g=(!R0.length||BOARD.dist(TEAM.lead(u),u)>9)&&TEAM.goal(u,all)||goal(u,all);u.hg=g;if(!g)return b;full=pathTo(all,...g)}
    if(!full.length)return b;const far=full.length>u.mv*3&&!R0.length&&S.contact&&sprint(u);let care=!far&&(u.t==null||u.t>0)&&RX.blind(u.x,u.y,full.slice(0,u.mv))>=0,max=care?Math.max(2,Math.floor(u.mv/2)):u.mv,p=full.slice(0,max);
    /* never stop in a doorway: one step further in, or one step short of it */
    const ok=q=>free0(q[0],q[1],u);if(p.length){const e=p[p.length-1];if(doorway(...e)){const n=full[p.length];if(n&&!doorway(...n)&&p.length+1<=u.mv&&!care)p.push(n);else while(p.length>1&&doorway(...p[p.length-1]))p.pop()}}while(p.length&&!ok(p[p.length-1]))p.pop();if(!p.length){p=full.slice(0,u.mv);while(p.length&&!ok(p[p.length-1]))p.pop();if(!p.length)return b}
    if(!far)u.care=care;const e=p[p.length-1];return Object.assign({},b,{path:p,x:e[0],y:e[1],st:far?'standing':'crouched',tgt:null,hunt:1})}
  /* which way to point the gun when there is nobody to see: the way they are likely to come, never at a wall */
  function facing(u,want){const m=recall(u)[0],ga=want!=null?want:m?Math.atan2(ry(m.y)-ry(u.y),m.x-u.x):u.hg?Math.atan2(ry(u.hg[1])-ry(u.y),u.hg[0]-u.x):null;let b=null;for(let i=0;i<32;i++){const a=i*Math.PI/16,X=u.x+.5+Math.cos(a)*22,Y=clamp(u.y+.5+Math.sin(a)*22,...rowsOf(u.y)),w=BOARD.ray(B,u.x+.5,u.y+.5,X,Y).find(h=>h.o.tall&&h.o.mat),L=Math.hypot(X-u.x-.5,Y-u.y-.5),d=Math.min(22,w?w.t*L:Math.min(L,B.w));let t=ga==null?0:Math.abs(Math.atan2(Math.sin(a-ga),Math.cos(a-ga)));const s=Math.min(d,14)-t*2.6;if(d>2.5&&(!b||s>b[0]))b=[s,u.x+.5+Math.cos(a)*d,u.y+.5+Math.sin(a)*d]}return b?[b[1],b[2]]:null}
  const learnSaw=(w,f)=>{const m=me(w);if(m.nt.has(f.id))return;m.nt.add(f.id);V++;learn(w,f,'saw',f.x,f.y);tell(w)};
  const alarm=u=>{me(u).aw=2};
  return{alarm,learnSaw,of,me,update,scan,note,spots,eyes,noise,step,heard,under,boom,fell,tell,wake,sweep,recall,goal,hunt,facing,doorway,known,calm,patrol,mood,draw,aw:u=>me(u).aw,look1:sees1,turn(u,a){me(u).dir=a}}
})();
