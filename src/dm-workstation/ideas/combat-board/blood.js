/* ===== BLOOD: what a wound leaves on the ground. The sheet says what the injury is; this only draws what that injury would do.
   Bruises, broken bones and internal bleeding leave nothing. A stabilized wound stops dripping. ===== */
const BLOOD=(function(){
  const N=128,V=6,SET={},MAX=900;
  const internal=/internal|brain|pulmonary rupture|bruis|contusion|cracked|fracture|sprain|concussion|stabilized/i;
  /* 0 nothing, 1 drips, 2 bleeds, 3 pours */
  const grade=s=>/, stabilized/.test(s)?0:/^light bleeding/i.test(s)?1:/arterial|sever|exsang|amput|catastroph/i.test(s)?3:internal.test(s)?0:/sucking|shredded|deep shrapnel|lacerat.*(deep|severe)|hemorrhag|blood loss|bleed/i.test(s)?2:/lacerat|gash|shrapnel|flesh wound|punctur|torn|graze|cut|hemothorax/i.test(s)?1:0;
  const level=u=>{if(u.blv!=null)return u.blv;if(!u.rep||u.dead&&u.dry)return 0;const I=u.rep.zones.flatMap(z=>z.inj);let m=Math.max(0,...I.map(grade));const c=(u.rep.sys.find(s=>s[0]==='Circulation')||[])[1]||'';if(u.open&&/blood loss|shock|collapse/i.test(c)&&!(I.length&&I.every(s=>/, stabilized/.test(s))))m=Math.max(m,/^Blood Loss/i.test(c)?1:2);return m};
  function paint(k,seed){const c=document.createElement('canvas');c.width=c.height=N;const x=c.getContext('2d',{willReadFrequently:true}),R=BOARD.rng(seed*91+k.length*17+k.charCodeAt(1)),m=N/2;x.translate(m,m);
    const COL=['#7d0f10','#8f1414','#6a0b0c'],col=()=>COL[Math.floor(R()*3)],
      dot=(px,py,r,a,len)=>{x.fillStyle=col();x.beginPath();x.ellipse(px,py,r*(len||1),r,a||0,0,7);x.fill()},
      blob=(r,j,n)=>{const p=Array.from({length:n},(_,i)=>{const a=i/n*6.2832,q=r*(1-j+R()*j*2);return[Math.cos(a)*q,Math.sin(a)*q]}),md=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2];x.beginPath();x.moveTo(...md(p[n-1],p[0]));p.forEach((q,i)=>x.quadraticCurveTo(...q,...md(q,p[(i+1)%n])));x.closePath()};
    if(k==='drop'){for(let i=0;i<3+seed%3;i++){const px=(R()-.5)*76,py=(R()-.5)*76,r=5+R()*8;dot(px,py,r);for(let j=0;j<3;j++){const a=R()*6.28,q=r+2+R()*7;dot(px+Math.cos(a)*q,py+Math.sin(a)*q,.8+R()*1.6)}}}
    else if(k==='spat'){/* thrown away from the shooter: heavy near the wound, then long thin tails */
      x.save();x.translate(-34,0);blob(11,.3,9);x.fillStyle=col();x.fill();for(let i=0;i<58;i++){const d=Math.pow(R(),.8)*92,a=(R()-.5)*.95,px=Math.cos(a)*d,py=Math.sin(a)*d;dot(px,py,Math.max(.7,(5.2-d*.045)*R()+.7),a,1.3+d*.022)}x.restore()}
    else if(k==='spray'){/* arterial: beats of it, swinging side to side */
      for(let s=0;s<4;s++){const x0=-52+s*27,sw=(s%2?-1:1);for(let i=0;i<17;i++){const t=i/16,px=x0+t*26,py=sw*Math.sin(t*3.14)*24+(R()-.5)*7;dot(px,py,1.6+R()*3.4*(1-Math.abs(t-.5)),sw*(1.57-t*3.14)*.6,1.5+R());if(R()<.35)dot(px+(R()-.5)*16,py+(R()-.5)*16,.8+R()*1.3)}}}
    else if(k==='speck'){for(let i=0;i<46;i++){const a=R()*6.28,d=Math.sqrt(R())*56;dot(Math.cos(a)*d,Math.sin(a)*d,.8+R()*R()*4,a,1+R()*.9)}}
    else if(k==='smear'){/* dragged along: streaks that run the length of the square and join the next one */
      for(let i=0;i<9;i++){const y=(R()-.5)*50,w=3+R()*8;x.strokeStyle=col();x.globalAlpha=.42+R()*.4;x.lineWidth=w;x.lineCap='round';x.beginPath();x.moveTo(-64+R()*12,y);x.bezierCurveTo(-20,y+(R()-.5)*12,20,y+(R()-.5)*12,64-R()*12,y+(R()-.5)*8);x.stroke()}x.globalAlpha=1;for(let i=0;i<6;i++)dot((R()-.5)*110,(R()-.5)*66,1+R()*2)}
    else if(k==='burst'){/* a blast or a very heavy round: thrown out all around */blob(15,.45,15);x.fillStyle='#5a090a';x.fill();for(let i=0;i<17;i++){const a=R()*6.28,L=24+R()*36;for(let j=0;j<9;j++){const d=12+(L-12)*j/8;dot(Math.cos(a)*d+(R()-.5)*3,Math.sin(a)*d+(R()-.5)*3,Math.max(.6,4.4*(1-j/9)*(.6+R()*.6)),a,1.4+R()*1.6)}}for(let i=0;i<60;i++){const a=R()*6.28,d=16+Math.sqrt(R())*46;dot(Math.cos(a)*d,Math.sin(a)*d,.5+R()*R()*2.6,a,1+R())}}
    else if(k==='bits'){for(let i=0;i<3+seed%3;i++){const px=(R()-.5)*70,py=(R()-.5)*70,n=6,r=5+R()*7,P=Array.from({length:n},(_,j)=>{const a=j/n*6.28,q=r*(.55+R()*.6);return[px+Math.cos(a)*q,py+Math.sin(a)*q*.8]});dot(px+2,py+3,r*1.25,R()*3,1.2);x.fillStyle=['#4a0708','#7a2320','#8d3a33'][i%3];x.beginPath();P.forEach((p,j)=>j?x.lineTo(...p):x.moveTo(...p));x.closePath();x.fill();x.strokeStyle='rgba(255,170,150,.28)';x.lineWidth=1.4;x.stroke()}}
    else{/* pool */blob(46,.15,13);const G=x.createRadialGradient(0,0,4,0,0,56);G.addColorStop(0,'#4c0607');G.addColorStop(.7,'#6d0b0c');G.addColorStop(1,'#8c1313');x.fillStyle=G;x.fill();x.strokeStyle='rgba(255,190,180,.22)';x.lineWidth=3;x.lineCap='round';x.beginPath();x.arc(-4,-3,27,3.5,4.6);x.stroke();for(let i=0;i<7;i++){const a=R()*6.28;dot(Math.cos(a)*(50+R()*10),Math.sin(a)*(50+R()*10),1+R()*3)}}
    return c}
  const get=(k,i)=>(SET[k]=SET[k]||Array.from({length:V},(_,s)=>paint(k,s+1)))[i%V];
  function put(u,k,x,y,s,a){const L=B.blood;if(!L)return null;const e={k,x,y,s,a:a||0,i:Math.floor(Math.random()*99),v:u.side==='p'||u.vis?1:0};L.push(e);if(L.length>MAX){const i=L.findIndex(q=>q.k==='drop'||q.k==='speck');L.splice(Math.max(0,i),1)}return e}
  const J=n=>(Math.random()-.5)*n,cx=u=>u.x+.5,cy=u=>u.y+.5;
  /* a pool under somebody who stays where he is. It grows with every tick he bleeds */
  function pool(u,by){const p=u.pool;if(p&&Math.hypot(p.x-cx(u),p.y-cy(u))<.45){p.s=Math.min(1.9,p.s+by);return}u.pool=put(u,'pool',cx(u)+J(.2),cy(u)+J(.2),Math.min(1.9,.35+by))}
  /* new wounds: one splash per round that got into him, then whatever the injury itself does */
  function hit(t,q,was,from){if(!B.blood)return;const fresh=t.rep.zones.flatMap(z=>z.inj).filter(s=>!was.zones.some(z=>z.inj.includes(s))),dir=from?Math.atan2(cy(t)-(from.y+(from.b?0:.5)),cx(t)-(from.x+(from.b?0:.5))):Math.random()*6.28;let n=0;
    q.out.forEach((o,j)=>{const h=q.hits[j];if(!h||o.k==='stop'||o.armor||o.extra||h.type==='c'&&!q.claw)return;if(h.type==='e'){if(fresh.some(grade))n++;return}t.open=1;n++;if(n>5)return;const big=Math.min(1,o.loss/8);if(h.type==='sh')put(t,'speck',cx(t)+J(.4),cy(t)+J(.4),.9+big*.8,Math.random()*6.28);else{const s=.75+big*.75;put(t,'spat',cx(t)+Math.cos(dir)*.42*s+J(.2),cy(t)+Math.sin(dir)*.42*s+J(.2),s,dir+J(.35))}});
    fresh.forEach(s=>{const g=grade(s);if(!g)return;t.open=1;if(/arterial|sever/i.test(s)){put(t,'spray',cx(t)+Math.cos(dir+1.2)*.6,cy(t)+Math.sin(dir+1.2)*.6,1.5,dir+1.2);pool(t,.35)}else if(g===2)pool(t,.12);else put(t,'drop',cx(t)+J(.4),cy(t)+J(.4),.6)})}
  /* an enemy killed by a blast or a very heavy round. The DM can turn it off */
  const HEAVY=/\.50 ?BMG|12\.7x|14\.5x|\.338|\.408|20x|23x75|25x|30x/i;
  function gore(t,q,from){if(!B.blood||DM.gore==='0'||t.side!=='e')return;const cal=from&&from.g&&from.g.w&&from.g.w.caliber||'',bl=!!(from&&from.b)||q.hits.some(h=>h&&h.type==='e'),hv=!bl&&HEAVY.test(cal);if(!bl&&!hv)return;t.open=1;
    const dir=from?Math.atan2(cy(t)-(from.y+(from.b?0:.5)),cx(t)-(from.x+(from.b?0:.5))):Math.random()*6.28,X=cx(t),Y=cy(t),ok=(x,y)=>B.in(Math.floor(x),Math.floor(y))&&lv(Math.floor(y))===lv(t.y)&&!BOARD.ray(B,X,Y,x,y).some(h=>h.o.tall&&h.o.mat);
    put(t,'burst',X+(hv?Math.cos(dir)*.5:0),Y+(hv?Math.sin(dir)*.5:0),bl?2.9:2.1,Math.random()*6.28);pool(t,.7);if(hv)put(t,'spat',X+Math.cos(dir)*1.1,Y+Math.sin(dir)*1.1,2.2,dir);
    const P=[];for(let i=0,n=bl?13:8;i<n;i++){const a=bl?Math.random()*6.28:dir+J(1.1),d=(bl?.6+Math.random()*2.3:.8+Math.random()*2.6),x=X+Math.cos(a)*d,y=Y+Math.sin(a)*d;if(!ok(x,y))continue;P.push([+(x-X).toFixed(2),+(y-Y).toFixed(2),+(.7+Math.random()*(bl?1.5:.8)).toFixed(2),+(.05+Math.random()*.07).toFixed(3)]);later(()=>{put(t,'bits',x,y,.42+Math.random()*.3,Math.random()*6.28);if(Math.random()<.5)put(t,'drop',x+J(.5),y+J(.5),.5);draw()},420+d*110)}
    if(!calm&&shown(t)){FX.push({k:'gore',t0:now(),du:760,x:X,y:Y,P,r:bl?1.5:1});run()}}
  /* what flies: a red mist that is gone at once, and the pieces on their way to where they end up */
  function fly(f,t){const m=1-t/.38;if(m>0){const p=pr(f.x,f.y,iso()?.45:0),r=cam.z*f.r*(.35+t*2.2),G=g.createRadialGradient(p[0],p[1],1,p[0],p[1],r);G.addColorStop(0,'rgba(140,16,16,'+(.62*m).toFixed(3)+')');G.addColorStop(1,'rgba(110,10,10,0)');g.fillStyle=G;g.beginPath();g.arc(p[0],p[1],r,0,7);g.fill()}
    f.P.forEach(([x,y,h,s],i)=>{const q=Math.min(1,t*(1.05+i%3*.18)),p=pr(f.x+x*q,f.y+y*q,iso()?.35*(1-q)+h*4*q*(1-q):0),z=Math.max(1.5,cam.z*s);if(q>=1)return;g.save();g.translate(p[0],p[1]);g.rotate(i+t*14);g.fillStyle=i%3?'#6d0d0e':'#8d3a33';g.fillRect(-z,-z*.6,z*2,z*1.2);g.restore()})}
  /* every tick he stays put */
  function tick(u){const l=level(u);if(l)pool(u,[0,.05,.16,.34][l])}
  /* one square of movement. Walking drips, being dragged leaves a trail */
  function step(u,a,b,drag){let l=level(u);/* somebody who is pulled along leaves a trail even with a bandage on, or when what brought him down does not bleed much itself */if(drag&&!u.beast&&(u.open||u.hp<=0))l=Math.max(l,u.open?2:1);if(!l||!B.blood)return;const ang=Math.atan2(b[1]-a[1],b[0]-a[0]),mx=(a[0]+b[0])/2+.5,my=(a[1]+b[1])/2+.5,len=Math.hypot(b[0]-a[0],b[1]-a[1]);if(len>1.6)return;
    if(drag){put(u,'smear',mx,my,1.08*len,ang).w=[0,.5,.75,1][l];if(Math.random()<.35)put(u,'drop',mx+J(.6),my+J(.6),.6,Math.random()*6);return}
    if(l===1){if(Math.random()<.6)put(u,'drop',mx+J(.5),my+J(.5),.5)}
    else if(l===2){put(u,'drop',mx+J(.4),my+J(.4),.85,Math.random()*6);if(Math.random()<.3)put(u,'drop',mx+J(.7),my+J(.7),.6,Math.random()*6)}
    else{put(u,'drop',mx+J(.3),my+J(.3),1.15,Math.random()*6);put(u,'smear',mx+J(.1),my+J(.1),.95*len,ang).w=.4;if(Math.random()<.4)put(u,'spray',mx+J(.5),my+J(.5),.9,ang+1.57*(Math.random()<.5?-1:1))}}
  /* players only find blood they have had in view */
  function look(){WX.look();if(S.view!=='player'||!B.blood)return;const P=live('p');let n=0;for(const e of B.blood){if(e.v)continue;if(++n>40)break;const y=Math.floor(e.y);if(P.some(p=>lv(p.y)===lv(y)&&!BOARD.ray(B,p.x+.5,p.y+.5,e.x,e.y).some(h=>h.o.tall&&h.o.mat)))e.v=1}}
  function floor(L){if(!B.blood)return;const W=wrap.clientWidth,H=cv.clientHeight,all=S.view==='dm'||S.watch;for(const e of B.blood){if(!e.v&&!all||lv(e.y)!==L)continue;const p=pr(e.x,e.y),z=cam.z*e.s;if(p[0]<-z||p[1]<-z||p[0]>W+z||p[1]>H+z)continue;const c=Math.cos(e.a),s=Math.sin(e.a),u=pr(e.x+c,e.y+s),w=pr(e.x-s*(e.w||1),e.y+c*(e.w||1)),q=e.s/N;g.save();g.globalAlpha=.92;g.transform((u[0]-p[0])*q,(u[1]-p[1])*q,(w[0]-p[0])*q,(w[1]-p[1])*q,p[0],p[1]);g.drawImage(get(e.k,e.i),-N/2,-N/2);g.restore()}g.globalAlpha=1}
  return{HEAVY,gore,fly,level,grade,hit,tick,step,look,floor,pool}
})();
