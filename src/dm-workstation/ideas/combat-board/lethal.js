const T=require('./engine.js');console.log('factions',T.allFactions().length);const ids=require('/home/claude/brain/fac.json').map(f=>f.id);console.log('missing',ids.filter(i=>!T.facById(i)));
const N=6000,op=(v,a,h)=>({st:T.newSt(v,a,h)}),d=e=>T.rollDiceExpr(e).total;
function run(mk,hits,rounds=[0,1,3,5,10]){const c=rounds.map(()=>0);let inj=0;for(let i=0;i<N;i++){const s=mk();hits(s);let r=0;rounds.forEach((q,k)=>{while(r<q){T.tickSoldier(s);r++}if(T.isOut(s))c[k]++})}return rounds.map((q,k)=>'r'+q+' '+(100*c[k]/N).toFixed(1)+'%').join('  ')}
const sol=(f,r,k)=>()=>T.genSoldier(T.facById(f),r,k);
const T2={'New operator, vit 11 armor 8 helm 3':()=>op(11,8,3),'Strong operator, vit 18 armor 12 helm 5':()=>op(18,12,5),'Green conscript (kp)':sol('kp','rifleman','green'),'Veteran Russian':sol('ru','rifleman','veteran'),'Elite Russian':sol('ru','rifleman','elite')};
for(const k in T2){console.log('\n'+k);for(const[n,e,t]of[['M67 at feet','2d6','sh'],['F1 at feet','2d8','sh'],['Mk3 at feet','2d6','e'],['M67 half','h','sh']])console.log(' ',n.padEnd(14),run(T2[k],s=>T.dmApply(s,e==='h'?Math.max(1,Math.floor(d('2d6')/2)):d(e),t,null,'random')));
 console.log('  HE rocket    ',run(T2[k],s=>T.dmApply(s,d('4d6'),'e','+','random')));
 console.log('  one 5.56 FMJ ',run(T2[k],s=>T.dmApply(s,d('1d6'),'b',null,'random')));console.log('  three 5.56   ',run(T2[k],s=>{for(let i=0;i<3;i++)T.dmApply(s,d('1d6'),'b',null,'random')}))}
