/* ===== HOW MANY ROUNDS somebody fires in one action when he decides for himself: enemies, friendly soldiers, and the players while you watch.
   The limits come from distance, training and weapon. Inside them he takes the number that does the most for the ammunition it costs, by the real odds with recoil.
   Close quarters: everybody lets go. Further out: trained riflemen switch to semi, green ones keep hosing, machine guns fire controlled bursts ===== */
const BURST=(function(){
  const INF={},full=g=>Math.max(1,g.rofA||g.rof||1),R=(a,b)=>a+Math.random()*(b-a);
  function limits(u,d){const g=u.g,F=full(g),t=u.t==null?2:u.t,mg=g.cap===4,auto=g.cap>=3,bd=BOARD.bandOf(d);if(F<=1)return[1,1,0];/* burst fire: one to three pulls */if(B3(g))return d<=9?[t<1?6:3,F,0]:[3,bd<2||t<1?6:3,0];if(!auto)return[d<=8||t<2?F:Math.min(2,F),F,1];const cqb=d<=9||d<=14&&WX.indoor(u.x,u.y);
    if(cqb)return mg?[Math.min(F,12),F,0]:t<1?[Math.round(F*.8),F,0]:t<3?[Math.round(F*.5),F,0]:[Math.round(F*.4),Math.round(F*.85),0];
    if(mg)return t<1?[Math.round(F*.6),F,0]:bd<2?[8,Math.min(F,14),0]:bd===2?[6,10,0]:[4,8,0];
    if(bd<2)return t<1?[Math.round(F*.45),Math.round(F*.8),0]:t<2?[4,10,0]:[3,7,0];
    /* far: trained men aim. Submachine guns have nothing to gain from it */
    return t<1?[5,10,0]:t<2?[3,5,0]:[2,3,1]}
  /* difficulty changes how freely the enemy spends rounds, never how well he aims */
  const vol=u=>u.side!=='e'?1:DIFF.vol();
  function pick(u,t,L){const g=u.g,F=full(g),d=L?L.d:BOARD.dist(u,t);let[a,b,semi]=limits(u,d);const v=vol(u);b=Math.max(1,Math.round(b*Math.min(1.15,v)));a=Math.min(b,Math.max(1,Math.round(a*Math.min(1,v))));
    /* running low: nobody empties his last magazine for nothing */
    const left=u.ammo+(u.mags||0)*g.mag;if(left<g.mag*1.2&&g.cap>=3&&d>5){b=Math.max(1,Math.ceil(b*.55));a=Math.min(a,b)}b=Math.min(b,F,Math.max(1,u.ammo));a=Math.min(a,b);
    /* a few rounds left in the magazine: use them up rather than leave one or two */
    let best=null;const need=Math.max(1,t.hp||8)*1.6,cost=(d<=9?.012:.05)*(1+(u.t||0)*.25)*(left<g.mag*2?1.6:1);if(L&&b>a){const st=Math.max(1,Math.round((b-a)/5));for(let n=a;n<=b;n+=st){const o=BOARD.odds(u,t,L,{n}),s=Math.min(o.dmg,need)-cost*n+Math.random()*.25;if(!best||s>best[0])best=[s,n]}}let n=best?best[1]:Math.round(R(a,b));if(u.ammo-n>0&&u.ammo-n<3&&d<=9)n=Math.min(F,u.ammo);g.sm=semi&&g.cap>=3&&n<=3?1:0;return brst(g,n,u.ammo)}
  /* a shot in between, off his own turn: short, but not shy when it is close */
  const quick=(u,t)=>{const d=BOARD.dist(u,t),F=full(u.g);u.g.sm=0;return Math.min(F,Math.max(1,u.ammo),u.g.cap<3?Math.min(3,F):d<=9?Math.round(R(5,9)*Math.min(1,vol(u)+.2)):u.g.cap===4?6:3)};
  return{pick,quick,limits,full}
})();
