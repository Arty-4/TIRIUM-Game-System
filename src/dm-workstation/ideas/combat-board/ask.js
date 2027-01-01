/* ===== ASK FIRST: a click on the board only picks the spot. A small button over it does it, so a drag that turns into a click (trackpads!) never moves, throws, fires or ends a turn by accident ===== */
const ASK=(function(){
  let A=null,el=null,raf=0;const cap1=s=>esc(s);
  function off(){if(!A)return;A=null;if(el)el.hidden=true;cancelAnimationFrame(raf)}
  /* the number of rounds is picked in the same little box. Burst fire counts bursts */
  const AT=(u,own)=>{const n=AREA.n(u);return'FIRE HERE, '+n+(n>1?' ROUNDS':' ROUND')+(own?', 1 ACTION':'')},SL=(u,m)=>{const b=B3(u.g),k=b?3:1;return`<label class="arn">${b?'BURSTS':'ROUNDS'}<input type="range" id="askn" min="1" max="${Math.ceil(m/k)}" value="${Math.ceil(AREA.n(u)/k)}" aria-label="${b?'Bursts':'Rounds'} to fire"></label>`};
  const same=()=>A&&S.sel===A.u&&!S.busy&&S.live&&!S.over&&S.run===A.run&&cur()===A.c&&S.round===A.r&&S.mode===A.mode&&S.nade===A.nade&&S.view===A.view&&(A.kind!=='zone'||S.zoning)&&A.u.x===A.x&&A.u.y===A.y&&A.u.hp>0;
  function place(){if(!A)return;if(!same()){off();S.hov=null;draw();return}const p=A.kind==='cone'?A.p:pr(A.h[0]+.5,A.h[1]+.5,0),W=wrap.clientWidth,H=cv.clientHeight,w=el.offsetWidth,h=el.offsetHeight,z=cam.z*(iso()?.45:.6);let y=p[1]-h-z-6;if(y<4)y=p[1]+z+6;el.style.left=clamp(p[0]-w/2,4,Math.max(4,W-w-4))+'px';el.style.top=clamp(y,4,Math.max(4,H-h-4))+'px';raf=requestAnimationFrame(place)}
  /* what this click would do. Nothing to confirm: null */
  function what(h,p,ev){const u=S.sel;if(PREP.on()||!u||S.watch||!S.live||S.busy||S.over||!B.in(...h))return null;const pl=S.view==='player',own=pl?isPl(u)&&cur()===u&&u.hp>0:BOSS.mine(u);if(NET.cl&&!pl)return null;
    if(NET.cl&&NET.rp||SA.pend)return own||!pl?{k:'sa',t:'USE IT HERE'}:null;
    const o=U.find(x=>x.hp>0&&!x.gone&&x.x===h[0]&&x.y===h[1]&&shown(x));
    if(S.cone)return{k:'cone',t:'FIRE',c:1};
    if(S.nade){const N=ND(u,S.nade),q=B.at(...h);if(!N||BOARD.dist(u,{x:h[0],y:h[1]})>N.rng||q&&!q.pass||!canThrow(u,...h,N))return null;return{k:'nade',t:N.k==='rocket'?'FIRE HERE':'THROW HERE',c:1}}
    if(S.zoning==='fire'){if(lv(h[1])!==lv(u.y)||h[0]===u.x&&h[1]===u.y||AREA.no(u))return null;const F=AREA.friends(u,h);return{k:'zone',t:AT(u,own),c:1,n:AREA.max(u),warn:F.length?esc(F.map(f=>f.name).join(' and '))+(F.length>1?' are':' is')+' in the cone':''}}
    if(S.zoning)return lv(h[1])!==lv(u.y)||h[0]===u.x&&h[1]===u.y?null:{k:'zone',t:'WATCH HERE'+(own?', 1 ACTION':'')};
    if(S.chg)return{k:'chg',t:'PLACE CHARGE HERE'};
    if(ev&&ev.shiftKey||o||S.goto)return null;
    if(own&&pl){const k=PL.doorAt(u,p);if(k){const d=B.dr[k];return d.locked||u.act<1?null:{k:'door',t:(d.open?'CLOSE':'OPEN')+' THE DOOR, 1 ACTION'}}if(U.some(x=>x.side==='p'&&x!==u&&x.hp<=0&&!x.gone&&x.x===h[0]&&x.y===h[1]))return null}
    if(!own)return pl||block(h,u)?null:{k:'put',t:'PUT '+u.name.toUpperCase()+' HERE'};
    if(S.mode!=='move')return null;const K=moveKind(u,h);if(!K)return null;const hot=B.fire&&B.fire.length?FXT.hot():null,burn=hot&&routeTo(h).some(q=>hot.has(q[1]*B.w+q[0])),gls=glassOn(u,routeTo(h));
    return{k:'move',t:({careful:'MOVE CAREFULLY, '+K.c+' SP',dash:'DASH HERE, 1 ACTION',sprint:'SPRINT HERE, WHOLE TURN'})[K.k]||(K.up?'STAND UP AND MOVE HERE, ':'MOVE HERE, ')+K.c+' SP',warn:[burn?'The way leads through fire':'',gls?'You break '+(gls>1?gls+' windows':'a window')+' on the way':''].filter(Boolean).join('. '),info:coverTxt(h)}}
  function want(h,p,ev){if(A&&A.go)return false;off();if(PL.open()){/* clicking yourself again closes the wheel */const r=PL.ring&&S.sel&&h[0]===S.sel.x&&h[1]===S.sel.y;PL.close();ui();if(r)return true}const q=what(h,p,ev);if(!q)return false;const u=S.sel;
    if(!el){el=document.createElement('div');el.id='askq';wrap.appendChild(el);el.addEventListener('pointerdown',e=>e.stopPropagation());el.onclick=e=>{const b=e.target.closest('[data-ask]');if(!b)return;e.stopPropagation();b.dataset.ask==='y'?yes():no()}}
    A={h:h.slice(),p,ev,u,kind:q.k,run:S.run,c:cur(),r:S.round,mode:S.mode,nade:S.nade,view:S.view,x:u.x,y:u.y,to:S.cone&&S.cone.to&&S.cone.to.slice()};if(q.k!=='cone')S.hov=h.slice();
    el.innerHTML=`<button class="tb ${q.c?'am':'th'}" data-ask="y">${cap1(q.t)}</button><button class="tb" data-ask="n" aria-label="Cancel">✕</button>${q.n>1&&!(B3(u.g)&&q.n<4)?SL(u,q.n):''}${q.warn?`<small>${q.warn}</small>`:''}${q.info?`<small class="cvr">${q.info}</small>`:''}`;el.hidden=false;const sl=el.querySelector('#askn');if(sl){sl.oninput=()=>{u.n=+sl.value*(B3(u.g)?3:1);el.querySelector('[data-ask=y]').textContent=AT(u,cur()===u)};sl.onchange=()=>sl.blur()}cancelAnimationFrame(raf);place();draw();return true}
  function yes(){if(!A)return;const a=A;if(!same()){off();return}off();if(a.to&&S.cone)S.cone.to=a.to;A={go:1};try{go(a.h,a.p,a.ev)}finally{A=null}}
  function no(){off();S.hov=null;$('#tip').hidden=true;draw()}
  /* Enter presses the button he would press next: the question over the board, a shot he was asked about, his roll, the open item. Holding the key down does not press twice */
  document.addEventListener('click',e=>{const b=e.detail&&e.target.closest&&e.target.closest('button');if(b)b.blur()});/* a button clicked with the mouse does not keep Enter for itself: END TURN would go off */
  const nextB=()=>{const ok=s=>[...document.querySelectorAll(s)].find(b=>!b.disabled&&b.offsetWidth);return ok('#ask [data-r=y]')||ok('#fc [data-go]')||ok('#ini [data-ini=mine]')||ok('#rig .prm .wb button:not([data-popx])')};
  document.addEventListener('keydown',e=>{if(e.key!=='Enter'||A&&!e.repeat||/SELECT|TEXTAREA/.test(e.target.tagName)||e.target.tagName==='INPUT'&&e.target.id!=='fcn'||e.target.tagName==='BUTTON'||!$('#setup').hidden)return;const b=!e.repeat&&nextB();e.preventDefault();e.stopImmediatePropagation();if(b){b.click();return}if(!e.repeat&&S.hov&&e.target.id==='c')go(S.hov,pr(S.hov[0]+.5,S.hov[1]+.5),e)},true);
  document.addEventListener('keydown',e=>{if(!A||/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;if(e.key==='Enter'){e.preventDefault();e.stopImmediatePropagation();yes()}else if(e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();no()}},true);
  return{want,off,yes,no,get on(){return!!A},get kind(){return A&&A.kind}}
})();
