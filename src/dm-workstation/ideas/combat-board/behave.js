/* ===== BEHAVIOR: the faction's way of fighting is the starting point, the DM can bend it. Kept per faction ===== */
const BHV=(function(){
  let mem={};try{mem=JSON.parse(localStorage.getItem('cb_behave')||'{}')}catch(e){}
  const keep=()=>{try{localStorage.setItem('cb_behave',JSON.stringify(mem))}catch(e){}};
  /* name, low end, high end, what it changes in the doctrine row, range */
  const DIAL=[['aggr','Aggression','Sits tight','Rushes in',4,.05,1.15],['caut','Care for cover','Reckless','Never exposed',null,.35,1.75],['nerve','Nerve','Breaks early','Fights to the end',2,-.3,.55],['team','Teamwork','Everyone alone','Stays together',3,-.2,.3],['aid','Looks after wounded','Leaves them','Always goes back',5,0,1],['spray','Fire','Single aimed shots','Empties magazines',7,0,.9],['nade','Grenades','Hardly ever','At every chance',null,0,2.4]];
  const PICK=[['alert','When it starts, they',[['no','Suspect nothing'],['guard','Are on guard'],['known','Know the players are coming']]],['nv','Night vision',[['','By faction and rank'],['all','All of them'],['none','None of them']]],['obj','Squad orders',[['hunt','Hunt the players'],['hold','Hold the area'],['defend','Stay put'],['back','Fall back']]],['focus','Who they shoot at',[['best','Easiest shot'],['near','Closest first'],['weak','Wounded first'],['threat','Gunner and medic'],['spread','Everybody evenly']]],['open','When they open fire',[['sight','On sight'],['close','Ambush, up close'],['fired','When shot at']]],['brk','When they break',[['withdraw','Pull back'],['scatter','Run'],['surrender','Give up'],['laststand','Last stand']]],['brain','How clever',[['','As their rank'],['0','Clueless'],['1','Basic'],['2','Solid'],['3','Sharp'],['4','Ruthless']]]];
  const base=()=>DOC[docOf(facOf(S.fac))],mine=()=>mem[S.fac]||{};
  const def=k=>{const b=base(),h=b===DOC.guard||b===DOC.police;return k==='alert'?'no':k==='nv'?'':k==='caut'||k==='nade'?1:k==='obj'?h?'hold':'hunt':k==='focus'?'best':k==='open'?'sight':k==='brk'?b[6]:k==='brain'?'':b[DIAL.find(d=>d[0]===k)[4]]},val=k=>{const m=mine();return m[k]===undefined?def(k):m[k]};
  let cache=null,ck='';
  /* the row the AI reads */
  function row(){const key=S.fac+JSON.stringify(mine());if(key===ck)return cache;ck=key;const r=base().slice();DIAL.forEach(d=>{if(d[4]!=null)r[d[4]]=val(d[0])});r[6]=val('brk');Object.assign(r,{caut:val('caut'),nade:val('nade'),obj:val('obj'),focus:val('focus'),open:val('open'),brain:val('brain')===''?null:+val('brain')});return cache=r}
  function set(k,v){const m=mem[S.fac]=Object.assign({},mine());if(String(v)===String(def(k)))delete m[k];else m[k]=v;if(!Object.keys(m).length)delete mem[S.fac];keep()}
  const reset=()=>{delete mem[S.fac];keep()},changed=()=>Object.keys(mine()).length;
  /* orders for one man: they beat everything above until taken back */
  const ORD=[['','His own judgment'],['push','Push forward'],['hold','Hold here'],['back','Fall back'],['goto','Go to a square'],['cease','Hold his fire'],['quit','Give up now']];
  const brainOf=u=>{const b=u.side==='e'&&doc().brain!=null?doc().brain:u.t==null?2:u.t;return u.side==='e'?Math.min(4,b+DIFF.wits()):b};
  /* how much he wants to shoot this one */
  function want(u,p){if(p.ef&&p.ef.length&&EF.has(p,'taunt'))return 8;if(u.prio===p.id)return 60;if(u.side!=='e')return 1;const f=doc().focus,d=BOARD.dist(u,p);return f==='near'?3/(1+d*.25):f==='weak'?1+2.5*(1-p.rep.f)+(p.rep.sys.length?1:0):f==='threat'?isMG(p.g)?3:/medic/i.test(p.role)?2.4:1:f==='spread'?U.some(o=>o!==u&&o.side==='e'&&!outU(o)&&o.aim===p.id)?.25:1:1}
  function mayFire(u,p){if(u.side!=='e')return true;if(u.ord==='cease')return false;if(S.contact)return true;const o=doc().open;return o==='sight'||o==='close'&&BOARD.dist(u,p)<=10}
  return{DIAL,PICK,ORD,row,val,def,set,reset,changed,brainOf,want,mayFire}
})();
/* ===== HIT EFFECTS: one icon per round at the moment it lands, and one when somebody falls, is treated or comes round ===== */
const HITFX=(function(){
  const BIG={sup:.95,blind:1.05,burn:1.05,crit:1.35,incap:1.25,heal:1.05,revive:1.25,armor:.85,pierce:.95,hit:.72,miss:.5},DU={sup:1100,blind:1500,burn:1500,crit:1250,incap:1700,heal:1400,revive:1900,armor:850,pierce:950,hit:800,miss:700};let wait0=[];
  const away=()=>S.view==='player'&&!S.watch&&PL.tab!=='combat';
  function pop(t,k,at,i){if(away()){wait0.push([t,k]);return}FX.push({k:'ico',t0:at,du:DU[k]/Math.min(1,rate()),x:px(t)+.5,y:py(t)+.5,w:k,i:i||0,sd:Math.random(),h:t.hp<=0?.45:({standing:1.3,crouched:.95,prone:.5})[t.stance]||.9});run();if(k==='crit')later(()=>{if(!calm)shake=Math.max(shake,5);run()},Math.max(0,at-now()))}
  /* somebody treated from the Vitals tab: his icon plays when you come back to the board */
  function flush(){wait0.splice(0).forEach(([t,k],i)=>pop(t,k,now()+200+i*300))}
  function draw(f,t){const k=f.w,slow=/incap|heal|revive|sup|blind|burn/.test(k),p=pr(f.x,f.y,iso()?f.h:0),e=Math.min(1,t/.16),o=1-Math.pow(1-e,3),sc=k==='crit'?2.3-1.3*o:.35+.65*o+(e<1?.18*Math.sin(e*3.14):0),z=cam.z,sz=Math.max(BIG[k]*30,z*BIG[k])*sc,fan=[0,-1,1,-2,2,-3][f.i%6],mi=k==='miss',a=mi?(f.sd<.5?Math.PI:0)+(f.sd*2%1-.5)*1.9:0;
    const x=p[0]+(mi?Math.cos(a)*z*(.75+.35*f.sd):slow||k==='crit'?0:fan*z*.42)+(k==='armor'&&!calm?Math.sin(t*60)*4*Math.max(0,1-t*4):0),y=p[1]-z*.35+(mi?Math.sin(a)*z*.6+z*.35:-t*z*(slow?.6:.35))-(k==='crit'?z*.35:0);
    g.globalAlpha=t>.7?(1-t)/.3:Math.min(1,t*12);if(/crit|armor|pierce|revive|heal|sup|blind|burn/.test(k)&&t<.45){const q=t/.45;g.strokeStyle=ICO.COL[k];g.lineWidth=(k==='crit'?4:2.5)*(1-q);g.beginPath();g.arc(p[0],p[1],z*(k==='crit'?.3+q*1.3:.25+q*.6),0,7);g.stroke()}
    ICO.at(k,x,y,sz);g.globalAlpha=1}
  return{pop,draw,flush}
})();
