/* ===== WEAR, HEAT, FOULING AND JAMS: the character sheet's own rules (handleWeaponFireLogicF, getWeaponFoulingLabel, WEAR), for everybody's gun.
   Every round: one in four is checked for a jam. The chance is the heat in percent plus what the fouling adds, never under 0.5% and never over 95%. Machine guns below 80 heat count at most 1% for heat.
   Rounds add heat (the first three of a burst none, the next three half) and fouling. Barrel and receiver wear a little with every round, and a gun with a part at 0 does not fire.
   In the real build the sheet and the Dashboard keep these numbers. Here they live on the gun: heat, foul, bar, rec, jam ===== */
const GUNW=(function(){
  const BAR=100/7500,REC=.0008,DIRT=.005,R=(a,b)=>a+Math.random()*(b-a);
  const label=f=>f<20?['Clean',-.03]:f<40?['Fouled',0]:f<60?['Dirty',.04]:f<80?['Very dirty',.08]:['Failing',.15];
  /* how well a force looks after its guns, by rank: green, regular, veteran, elite, legendary. [fouling from, to, barrel at least] */
  const CARE={sof:[0,14,85],ghost:[0,14,85],west:[2,26,70],pmc:[2,30,65],police:[0,24,75],east:[6,42,50],guard:[4,40,60],insurgent:[18,72,25],conscript:[18,68,30],zealot:[14,66,30],gang:[12,70,30]},RK5=[1.25,1,.75,.5,.4];
  function init(u){const G=u.guns||[u.g].concat(u.g?[]:[]);G.forEach(g=>{if(!g||g.heat!=null)return;g.heat=0;g.jam=0;if(isPl(u)){g.foul=Math.round(R(4,16));g.bar=g.rec=100;return}const c=CARE[docOf(facU(u))]||CARE.pmc,k=RK5[u.t]||1;g.foul=Math.round(clamp(R(c[0],c[1])*k,0,85));g.bar=Math.round(R(Math.min(98,c[2]/k**.5),100));g.rec=Math.round(R(Math.min(98,c[2]/k**.5),100))})}
  const mg=g=>g.cap===4||g.w&&g.w.cls==='lmg',ready1=g=>{if(g&&g.heat==null){g.heat=0;g.foul=10;g.bar=g.rec=100;g.jam=0}return g},hot=g=>/hot/i.test((TIRIUM.CAT.AMMO_INFO.find(a=>new RegExp('\\b(?:'+a.re+')\\b','i').test(g.w.ammo||''))||{}).hot?'hot':''),broken=g=>!!g&&(g.bar<=0||g.rec<=0),chance=g=>{ready1(g);let h=g.heat/100;if(mg(g)&&g.heat<80)h=Math.min(h,.01);return clamp(h+label(g.foul)[1],.005,.95)};
  /* fire up to n rounds. Gives back how many went off. A jam ends the burst, and the round stays in the chamber */
  function fire(u,n){const g=ready1(u.g);if(!g||g.jam)return 0;let hc=.25+(hot(g)?.25:0)+(g.sup?.25:0);if(mg(g)||/heavy barrel|cool/i.test(g.name))hc/=2;let k=0;const never=u.t1shot;for(let i=0;i<n;i++){if(Math.random()<=.25&&Math.random()<chance(g)&&!SA.keeps(u,g)){g.jam=1;break}k++;if(Math.random()<(i<3?0:i<6?hc*.5:hc))g.heat=Math.min(100,g.heat+1);if(Math.random()<.06+(g.sup?.09:0)+(hot(g)?.04:0)&&!SA.has(u,'Gun Whisperer'))g.foul=Math.min(100,g.foul+1)}g.bar=Math.max(0,g.bar-k*BAR);g.rec=Math.max(0,g.rec-k*(REC+(g.foul>=60?DIRT:0)));if(g.jam)jammed(u);if(broken(g))say(u.name+"'s "+g.name+' is broken. It does not fire any more.',!shown(u));return k}
  function jammed(u){u.jamR=S.round;later(()=>{if(BUF.click)play('click',u.x+.5,u.y+.5,0,.5)},60);if(shown(u))say((isPl(u)?u.name+': the ':u.name+"'s ")+u.g.name+' jams.');voice(u,'jam',.9);if(SA.rxOn(u,'Emergency Clear')&&SA.free(u)){u.rx=1;SA.S1(u,'Emergency Clear','Cleared before anybody noticed.');clear(u,1)}}
  /* one action, or for free with some special actions */
  function clear(u,free){if(!u.g||!u.g.jam)return false;if(!free)u.act--;u.g.jam=0;gear(u,u.g.snd==='sg'?'pump':'rack');if(shown(u))say(u.name+' clears the jam.');ui();return true}
  /* he can not fire: jammed or broken */
  const stuck=u=>!!(u.g&&(u.g.jam||broken(u.g)&&!SA.has(u,'Roll With It'))),dis=u=>u.g&&u.g.foul>=60&&!SA.has(u,'Gun Whisperer')&&!SA.has(u,'Roll With It')?1:0;
  /* the clock runs one minute in ten rounds, and a gun loses 5 heat a minute */
  const round=()=>U.forEach(u=>(u.guns||[u.g]).forEach(g=>{if(g&&g.heat>0)g.heat=Math.max(0,g.heat-.5)}));
  const text=g=>{ready1(g);const o=mg(g)?80:20;return{jam:g.jam,hot:g.heat>=o,warm:g.heat>=o*.5,heat:Math.round(g.heat),foul:Math.round(g.foul),clean:label(g.foul)[0],bar:Math.round(g.bar),rec:Math.round(g.rec),ch:Math.round(chance(g)*25*10)/10,broken:broken(g)}};
  return{init,fire,clear,stuck,dis,round,text,broken,label,chance}
})();
