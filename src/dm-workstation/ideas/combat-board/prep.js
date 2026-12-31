/* ===== PLACING PEOPLE before the fight: drag anybody on the board. Shift+drag moves his whole side. On a phone: tap him, then tap a square.
   Works on the setup screen, and for the DM until the first turn starts. Positions survive changes that leave the map as it is ===== */
const PREP=(function(){
  let D=null,keep=null;const setupOn=()=>!$('#setup').hidden,on=()=>!S.live&&!S.watch&&!S.busy&&(setupOn()||S.view==='dm');
  const key=()=>JSON.stringify([S.lay,S.size,S.cover,S.seed,S.floors,B.site?S.site:0,!!S.aband,S.espn||'auto']),id=u=>{const s=isPl(u)?'P':u.side,L=U.filter(x=>(isPl(x)?'P':x.side)===s);return s+L.indexOf(u)};
  const fits=(x,y,not)=>{const o=B.in(x,y)&&B.at(x,y);return B.in(x,y)&&!isVoid(x,y)&&(!o||o.pass)&&!U.some(q=>!not.includes(q)&&q.hp>0&&!q.gone&&q.x===x&&q.y===y)};
  const mark=L=>{const k=key();if(!keep||keep.k!==k)keep={k,m:{}};L.forEach(u=>keep.m[id(u)]=[u.x,u.y])};
  const settle=L=>{L.forEach(u=>{u.lean=null;u.home=[u.x,u.y];u.last=null;if(u.side==='e')u.vis=false});S.hov=null};
  /* a new fight on the same map: everybody goes back to where the DM put him */
  function apply(){if(!keep)return;if(keep.k!==key()){keep=null;return}U.forEach(u=>{const q=keep.m[id(u)];if(q&&fits(q[0],q[1],[u])){u.x=q[0];u.y=q[1]}})}
  const at=p=>{const h=cellAt(...p);return U.find(u=>u.hp>0&&!u.gone&&u.x===h[0]&&u.y===h[1])};
  function down(p,e){if(!on()||e.button)return false;const u=at(p);if(!u)return false;const all=e.shiftKey?U.filter(q=>q.side===u.side):[u];S.sel=u;D={u,all,o:all.map(q=>[q.x,q.y]),h:[u.x,u.y],moved:false};S.hov=[u.x,u.y];wrap.classList.add('pan');draw();return true}
  function move(p){if(!D)return false;/* the square under the pointer, on the floor he is looking at */const c=cellAt(...p),h=B.in(...c)?c:null;if(!h||h[0]===D.h[0]&&h[1]===D.h[1])return true;D.h=h;const i=D.all.indexOf(D.u),dx=h[0]-D.o[i][0],dy=h[1]-D.o[i][1];
    if(D.all.length===1){if(fits(h[0],h[1],D.all)){D.u.x=h[0];D.u.y=h[1];D.moved=true}}
    else{const T=D.o.map(q=>[q[0]+dx,q[1]+dy]);/* everybody keeps his place in the group; whoever would end up in a wall stays where he was last */D.all.forEach((q,k)=>{if(lv(T[k][1])===lv(h[1])&&fits(T[k][0],T[k][1],D.all)&&!D.all.some((w,n)=>n!==k&&w.x===T[k][0]&&w.y===T[k][1]&&n>k)){q.x=T[k][0];q.y=T[k][1];D.moved=true}});D.all.forEach((q,k)=>{if(D.all.some((w,n)=>n<k&&w.x===q.x&&w.y===q.y)){let b=null;for(let j=-3;j<4;j++)for(let i=-3;i<4;i++)if(fits(q.x+i,q.y+j,[q])&&lv(q.y+j)===lv(q.y)){const d=Math.hypot(i,j);if(!b||d<b[0])b=[d,q.x+i,q.y+j]}if(b){q.x=b[1];q.y=b[2]}}})}
    S.hov=[D.u.x,D.u.y];tell(p,D.u,h);draw();return true}
  function tell(p,u,h){const t=$('#tip'),n=U.filter(e=>e.side!==u.side&&e.hp>0&&BOARD.look(B,e,u).expo!=='unseen').length,bad=h&&!(u.x===h[0]&&u.y===h[1]);t.innerHTML=`<b>${esc(u.name)}</b><div>${bad?'He does not fit there. ':''}${n?(n===1?'One '+(u.side==='p'?'enemy sees':'of them sees'):n+(u.side==='p'?' enemies see':' of them see'))+' him here.':'Nobody on the other side sees him here.'}</div>`;t.hidden=false;t.style.left=clamp(p[0]+18,4,wrap.clientWidth-t.offsetWidth-6)+'px';t.style.top=clamp(p[1]+20,4,cv.clientHeight-t.offsetHeight-6)+'px'}
  function up(){if(!D)return false;const d=D;D=null;wrap.classList.remove('pan');$('#tip').hidden=true;if(d.moved){mark(d.all);settle(d.all)}else S.fl=lv(d.u.y);ui();return true}
  /* a tap on an empty square: whoever is picked goes there */
  function tap(h){if(!on())return false;const u=S.sel;if(u&&u.hp>0&&B.in(...h)&&fits(h[0],h[1],[u])){u.x=h[0];u.y=h[1];mark([u]);settle([u]);ui()}return true}
  function cancel(){if(!D)return;D.all.forEach((q,i)=>{q.x=D.o[i][0];q.y=D.o[i][1]});D=null;wrap.classList.remove('pan');$('#tip').hidden=true;draw()}
  const reset=()=>{keep=null;newFight()},html=()=>`<h3>Positions</h3><p class="doc">Drag anybody on the board to where he should start. Shift+drag moves his whole side. On a phone, tap him, then tap a square.</p><button data-act="prep0" ${keep&&keep.k===key()&&Object.keys(keep.m).length?'':'disabled'}>Put everybody back</button>`;
  return{on,setupOn,down,move,up,tap,cancel,apply,reset,html,get busy(){return!!D}}
})();
