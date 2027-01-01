/* ===== PERFORMANCE =====
   1. Only what changed is painted again: the squares around whoever moved, the strip that comes into view when the camera moves, the old and the new square under the pointer.
      Everything else stays as it was painted. If anything about the place itself changed (a wall, a door, a floor, the light), all of it is painted again.
   2. While zooming on a big map the last picture is stretched, and painted sharp as soon as you stop.
   3. The frame rate is measured while things move. If it stays low, detail goes first (grass, weather in fewer pictures). The picture stays at full sharpness.
      Only when even that is far too slow the picture gets a little softer, only while things move, and it is painted sharp again the moment nothing does the last step).
      What is off the screen is never painted at all.
   4. THE WHOLE MAP IS PAINTED ONCE when a fight loads, without anybody on it, and kept in pieces. A camera that jumps or moves takes its picture from there and only paints the people on top.
      When something on the map changes (a hole, a door, blood, a wall), only that spot is painted again, on the screen and in the pieces. New zoom levels are filled in while nothing else happens.
   5. Lines of sight are remembered until something on the map changes (board.js, look) ===== */
const GFX=(function(){
  const nat=()=>window.devicePixelRatio||1;let q=(window.devicePixelRatio||1)>1.4?1:0,mode='auto',ema=0,lastT=0,bad=0,good=0,still=true,stT=0,D=[],back=0,cost=0,L=null,ZB=null,zt=0,full0=0,stat={full:0,part:0,skip:0,zoom:0};
  try{mode=localStorage.getItem('cb_gfx')||'auto'}catch(e){}
  const level=()=>mode==='full'?0:mode==='fast'?2:q,/* high-density laptop screens have four times the pixels. Nobody sees all of them while things move, but every picture has to fill them: automatic uses fewer, "Full detail" all */
    dpr=()=>nat()>1.4?mode==='full'?nat():Math.min(nat(),mode==='fast'?1:[1.75,1.5,1.25,1][level()]):nat()*(mode==='fast'?.75:level()>2&&!still?.8:1);
  /* no more pictures a second than the machine keeps up with */
  let shT=0;const pace=()=>{const t=performance.now(),m=level()>1?30:level()?21:0;if(t-shT<m)return true;shT=t;return false};
  const mark=()=>{document.body.dataset.gfx=level();draw();badge()};
  function setQ(v){v=clamp(v,0,3);if(v===q)return;q=v;D=[];bad=good=0;still=true;L=null;mark()}
  function setMode(m){mode=m;try{localStorage.setItem('cb_gfx',m)}catch(e){}q=nat()>1.4?1:0;D=[];bad=good=back=0;still=true;L=null;mark()}
  const badge=()=>{const e=$('#gfx');if(e){e.value=mode;e.title=mode==='auto'?['Full detail','Simpler grass','Least detail, full sharpness','Least detail, softer while things move'][q]+' right now':''}};
  /* called for every frame that is shown. Only frames that follow each other count. The middle one of the last 60 decides, so a single hitch changes nothing, and it has to stay slow for a few seconds */
  function tick(T){const d=T-lastT;lastT=T;if(d>=400||d<2||document.hidden)return;if(level()>2){if(still){still=false;L=null}clearTimeout(stT);stT=setTimeout(()=>{if(level()>2&&!still){still=true;L=null;draw()}},260)}
    if(mode!=='auto')return;D.push(d);if(D.length<40)return;ema=D.sort((a,b)=>a-b)[20];D=[];if(ema>(q>1?46:q?34:28)){good=0;if(q<3&&++bad>=2){if(back)back=2;setQ(q+1)}}else{bad=0;if(ema<(q>1?33:23)&&q&&back<2){if(++good>=6){back=1;setQ(q-1)}}else good=0}}
  /* on slow machines the weather moves in every second picture */
  let hf=0;const half=()=>level()>1&&(hf^=1)===1;
  /* ---- what is on the picture right now ---- */
  /* put together once per picture, it is asked for a lot */
  let HK='',HF=0;const hard=()=>HF?HK:hard0(),keyed=f=>(...a)=>{const o=HF;if(!o){HK=hard0();HF=1}try{return f(...a)}finally{HF=o}};const hard0=()=>[S.run,S.seed,S.lay,B.objs?1:0,S.lens,S.light,S.view,S.look,S.wx,S.sng,S.aband,S.watch,P,rot,S.fl,level(),dpr(),SUN.key(),B.snow?Math.round((B.snow.b||0)*500):0,WX.K().grow?S.round:0,(B.sky||[]).reduce((a,k)=>a+(k.broken?1+(WX.K().r?Math.min(8,S.round-k.r0):0):0),(B.sky||[]).length*100)].join();
  const sig=()=>hard()+'|'+[wrap.clientWidth,cv.clientHeight,!$('#setup').hidden].join();
  /* ---- the things on the map, one by one, and where something changed since when ---- */
  let WS=null,LOG=[],VER=1;const quick=()=>[B.ver||0,B.hn||0,B.snow&&B.snow.vn||0,B.snow&&B.snow.t?B.snow.t.length:0,B.snow&&B.snow.pits?B.snow.pits.length:0,B.objs.length,(B.scars||[]).length,(B.rubble||[]).length,(B.shards||[]).length,(B.fire||[]).length,(B.chg||[]).length,(B.traps||[]).length,(B.radios||[]).length,(B.lamps||[]).reduce((a,l)=>a+(l.ok?1:0),0),(B.blood||[]).reduce((a,e)=>a+(e.v?1001:1000),0)].join();
  const lk=o=>o?[o.mat,o.tall?1:0,o.glass?1:0,o.open?1:0,o.locked?1:0,o.wk?o.wk.toFixed(2):0,o.worn?1:0,o.shape,o.name,o.broken?1:0,o.sill?1:0,o.hp==null?'':Math.round(o.hp)].join():'-';
  function things(){DECOR.sync();const SR=SUN.reach().map(v=>v<0?Math.floor(v):Math.ceil(v)),sh=(x,y,X,Y)=>[x+Math.min(0,SR[0]),y+Math.min(0,SR[1]),X+Math.max(0,SR[0]),Y+Math.max(0,SR[1])];const M=new Map(),put=(k,h,x,y,X,Y)=>M.set(k,[h,x,y,X==null?x:X,Y==null?y:Y]),ed=(T,V)=>{for(const k in T){const[x,y]=kxy(k),q=V+k,H=B.holes&&B.holes[q];put(q,lk(T[k]),...sh(V==='V'?x-1:x,V==='V'?y:y-1,x,y));if(H)put('h'+q,H.length,V==='V'?x-1:x,V==='V'?y:y-1,x,y)}};ed(B.V,'V');ed(B.H,'H');
    if(B.broke)B.broke.forEach((o,k)=>{const[x,y]=kxy(k.slice(1));put('b'+k,o.mat,k[0]==='V'?x-1:x,k[0]==='V'?y:y-1,x,y)});for(const k in B.dr||{}){const[x,y]=kxy(k.slice(1));put('d'+k,lk(B.dr[k]),x-1,y-1,x+1,y+1)}
    B.objs.forEach((o,i)=>{put('o'+(o._k=o._k||'n'+(++ON)),[o.mat,o.shape,o.name].join(),...sh(o.x,o.y,o.x+(o.w||1)-1,o.y+(o.h||1)-1)),put('O'+o._k,lk(o)+(o.holes?o.holes.length:''),o.x,o.y,o.x+(o.w||1)-1,o.y+(o.h||1)-1)});const at=(p,L,f)=>(L||[]).forEach((q,i)=>{const r=f(q);put(p+i,r[0],Math.floor(r[1]-r[3]),Math.floor(r[2]-r[3]),Math.floor(r[1]+r[3]),Math.floor(r[2]+r[3]))});
    at('s',B.scars,q=>[q.r,q.x,q.y,q.r]);at('K',B.crat,q=>[q.r,q.x,q.y,q.r*2+.3]);at('r',B.rubble,q=>[q.m,q.x+q.w/2,q.y+q.h/2,Math.max(q.w,q.h)/2+.6]);at('g',B.shards,q=>[1,q.x,q.y,.9]);at('f',B.fire,q=>[q.k,q.x+.5,q.y+.5,(q.r||1)+.5]);at('c',B.chg,q=>{const m=WRECK.mid(q.k);return[q.k,m[0],m[1],.6]});at('t',B.traps,q=>[q.n+q.x+','+q.y,q.x+.5,q.y+.5,.6]);at('D',B.deco,q=>[q.st+','+(q.a||0).toFixed(2)+(/clock/.test(q.k)?clockNow():''),q.x,q.y,q.n>1?q.n/2+.3:.7]);at('m',B.radios,q=>[(q.on?1:0)+','+(q.dead?1:0),q.x,q.y,.6]);at('l',B.lamps,q=>[q.ok?1:0,q.x+.5,q.y+.5,1.6]);const all=S.view==='dm'||S.watch;at('h',B.blood,q=>[q.v||all?1:0,q.x,q.y,q.s+.3]);
    if(B.snow){at('w',B.snow.t,q=>[(q.v?1:0)+','+q.d,(q.a[0]+q.b[0])/2,(q.a[1]+q.b[1])/2,1]);at('p',B.snow.pits,q=>[1,q.x,q.y,(q.r||1)+.5])}
    return M}
  let ON=0;function scan(){const q=quick()+(S.view==='dm'||S.watch?'a':'');if(WS&&WS.B===B&&WS.run===S.run&&WS.q===q)return;const M=things(),g0=B.gr?B.gr.slice():null;if(!WS||WS.B!==B||WS.run!==S.run){VER++;LOG=[];TL.clear();WS={B,run:S.run,q,M,g:g0};return}
    VER++;let n=0;const add=e=>{n++;LOG.push([VER,e[1],e[2],e[3],e[4]])};M.forEach((e,k)=>{const o=WS.M.get(k);if(!o)add(e);else if(o[0]!==e[0]||o[1]!==e[1]||o[2]!==e[2]){add(o);add(e)}});WS.M.forEach((o,k)=>{if(!M.has(k))add(o)});if(g0&&WS.g)for(let i=0;i<g0.length;i++)if(g0[i]!==WS.g[i])add([0,i%B.w,Math.floor(i/B.w),i%B.w,Math.floor(i/B.w)]);WS={B,run:S.run,q,M,g:g0};
    if(n>400||LOG.length>6000){LOG=[];TL.clear();FL=VER}}
  let FL=0;/* changes up to here are no longer listed: whoever is older has to start over */
  const since=v=>{if(v<FL)return null;const R=[];for(let i=LOG.length-1;i>=0&&LOG[i][0]>v;i--)R.push(LOG[i]);return R};
  const spotBox=e=>box([[e[1],e[2]],[e[3],e[4]],[e[1],e[4]],[e[3],e[2]]],cam.z*2,cam.z*2.9).map((v,i)=>i===3?v+cam.z*.8:v);
  /* ---- the pieces of the whole map ---- */
  const TL=new Map(),CAP=()=>(mode==='fast'||level()>1?24e6:48e6);let area=0,TS=0,bake1=0;const size=()=>{const d=dpr();return Math.round(256*d)/d};
  const pic=(x,y,T)=>[hard(),cam.z,T,x,y].join('|');
  /* paint without anybody: no people, no markers, no cut-away floors */
  function bare(t,rects){const k=[U,RCH,S.hov,S.way,cam.x,cam.y,cam.z,TGT],dk=DECK.bare();U=[];RCH=new Map();S.hov=S.way=null;cam.x=t.x*t.T;cam.y=t.y*t.T;TGT=t.g;try{rects.forEach(r=>paintAll(r))}finally{[U,RCH,S.hov,S.way,cam.x,cam.y,cam.z,TGT]=k;DECK.back(dk)}stat.tile=(stat.tile||0)+rects.length}
  function tile(x,y,T,make){const k=pic(x,y,T);let t=TL.get(k);if(!t){if(!make)return null;const c=document.createElement('canvas');c.width=c.height=Math.round(T*dpr());t={k,x,y,T,c,g:c.getContext('2d',{willReadFrequently:true}),v:VER,z:cam.z,o:LVN,geo:geo()};TL.set(k,t);bare(t,[{x:0,y:0,w:T,h:T}]);if(t.o){inLevel(t);if(t.o===2)t.c.width=t.c.height=0}trim();return t}
    TL.delete(k);TL.set(k,t);if(t.v!==VER){const L=since(t.v);if(t.o===2&&!t.c.width&&(!L||L.length)){const o=[cam.x,cam.y];cam.x=x*T;cam.y=y*T;const hit=!L||L.some(e=>{const r=spotBox(e);return r[2]>0&&r[3]>0&&r[0]<T&&r[1]<T});[cam.x,cam.y]=o;if(hit){TL.delete(k);return tile(x,y,T,1)}t.v=VER;return t}if(!L)bare(t,[{x:0,y:0,w:T,h:T}]);else if(L.length){const o=[cam.x,cam.y],d=dpr();cam.x=x*T;cam.y=y*T;const Q=merge(L.map(spotBox).map(r=>clipR(r,T,T,d)).filter(r=>r[2]>r[0]&&r[3]>r[1]));cam.x=o[0];cam.y=o[1];if(Q.length){bare(t,Q.map(r=>({x:r[0],y:r[1],w:r[2]-r[0],h:r[3]-r[1]})));if(t.o)inLevel(t)}}t.v=VER}return t}
  /* the whole map, small. It is never thrown away before there is a newer one, and it lies under everything while the camera zooms: no black edges */
  /* two copies of the whole map: a small one, and one with all the detail, as big as sixteen million pixels allow. Any zoom level is made from the closest of them at once */
  const OZ=18,geo=()=>[S.run,rot,S.look,S.fl].join();let LVN=0,LS={};
  const zOf=n=>{if(n===1)return OZ;const w=(B.w+BH())*.78,h=(B.w+BH())*.39+4,d=dpr();return Math.max(24,Math.min(44,Math.round(Math.sqrt((GFX.q()>1?8e6:16e6)/(w*h*d*d)))))};
  const atLv=(n,f)=>{const o=[cam.x,cam.y,cam.z],W=wrap.clientWidth/2,H=cv.clientHeight/2,q=inv(W,H);cam.z=zOf(n);cam.x=cam.y=0;const c=pr(...q);cam.x=c[0]-W;cam.y=c[1]-H;LVN=n;try{return f()}finally{LVN=0;[cam.x,cam.y,cam.z]=o}};
  /* a finished piece goes into its copy */
  function inLevel(t){const n=t.o,G=geo();let l=LS[n];if(!l||l.geo!==G||l.z!==t.z||l.T!==t.T){const E=reachT(t.T),c=l?l.c:document.createElement('canvas');c.width=(E[2]-E[0]+1)*t.c.width;c.height=(E[3]-E[1]+1)*t.c.width;l=LS[n]={c,q:c.getContext('2d'),geo:G,z:t.z,T:t.T,E,got:new Set(),n:(E[2]-E[0]+1)*(E[3]-E[1]+1)}}l.q.drawImage(t.c,(t.x-l.E[0])*t.c.width,(t.y-l.E[1])*t.c.width);l.got.add(t.x+','+t.y);l.hk=t.k.split('|')[0]}
  const lvl=n=>{const l=LS[n];return l&&l.geo===geo()&&l.got.size>=l.n?l:null};
  const small=n=>atLv(n||1,()=>todo(1)),smallDo=(q,n)=>atLv(n||1,()=>{const t=tile(...q,1);/* the copy keeps it, the piece itself is only needed to change it */return t});
  function trim(){const G=geo();let a=0;/* old small ones go when the new set is complete */const nw=new Set();TL.forEach(t=>{if(t.o&&t.k.startsWith(hard()+'|'))nw.add(t.x+','+t.y+','+t.T)});TL.forEach((t,k)=>{a+=t.c.width*t.c.height;if(t.o&&(t.geo!==G||!t.k.startsWith(hard()+'|')&&nw.has(t.x+','+t.y+','+t.T))){a-=t.c.width*t.c.height;t.c.width=t.c.height=0;TL.delete(k)}});if(a>CAP())for(const[k,t]of TL){if(a<=CAP())break;if(t.o)continue;a-=t.c.width*t.c.height;t.c.width=t.c.height=0;TL.delete(k)}}
  const clipR=(r,W,H,d)=>[Math.max(0,Math.floor(r[0]*d)/d),Math.max(0,Math.floor(r[1]*d)/d),Math.min(W,Math.ceil(r[2]*d)/d),Math.min(H,Math.ceil(r[3]*d)/d)];
  function merge(Q){for(let i=0;i<Q.length;i++)for(let j=i+1;j<Q.length;j++){const a=Q[i],b=Q[j];if(a[0]<b[2]&&b[0]<a[2]&&a[1]<b[3]&&b[1]<a[3]){const u=[Math.min(a[0],b[0]),Math.min(a[1],b[1]),Math.max(a[2],b[2]),Math.max(a[3],b[3])],ar=r=>(r[2]-r[0])*(r[3]-r[1]);if(ar(u)<=(ar(a)+ar(b))*1.25){Q[i]=u;Q.splice(j,1);i=-1;break}}}return Q}
  /* where the map is, in pieces */
  function reachT(T){const o=[cam.x,cam.y];cam.x=cam.y=0;const up=cam.z*(3+(B.fh?nF()*FZ*.8:0)),b=box([[0,0],[B.w-1,0],[0,BH()-1],[B.w-1,BH()-1]],cam.z*2.5,up);[cam.x,cam.y]=o;return[Math.floor(b[0]/T),Math.floor(b[1]/T),Math.floor(b[2]/T),Math.floor((b[3]+cam.z*2)/T)]}
  const moving=()=>!!(drag&&drag.m)||camOn||PANK.size>0||now()-mvT<140;let mvT=0,RGH=0;
  /* the small map under a part of the screen, for as long as the sharp pieces are not there yet */
  function rough(c,X0,Y0,X1,Y1,d){c.imageSmoothingEnabled=true;c.imageSmoothingQuality='medium';for(const n of[1,2]){const l=lvl(n);if(!l||n===2&&cam.z<=OZ*1.05)continue;const r=cam.z/l.z;/* only the part that is on the screen */let sx=(X0/d+cam.x)/r-l.E[0]*l.T,sy=(Y0/d+cam.y)/r-l.E[1]*l.T,sw=(X1-X0)/d/r,sh=(Y1-Y0)/d/r;const k=l.c.width/((l.E[2]-l.E[0]+1)*l.T),W=l.c.width/k,H=l.c.height/k,ax=Math.max(0,sx),ay=Math.max(0,sy),bx=Math.min(W,sx+sw),by=Math.min(H,sy+sh);if(bx<=ax||by<=ay)continue;if(n===1&&lvl(2)&&cam.z>OZ*1.05)continue;c.drawImage(l.c,ax*k,ay*k,(bx-ax)*k,(by-ay)*k,X0+(ax-sx)*r*d,Y0+(ay-sy)*r*d,(bx-ax)*r*d,(by-ay)*r*d)}}
  const hasO=()=>!!lvl(1);
  const canT=()=>!window.NOCACHE&&!DECK.lit()&&DECK.top()===(S.fl||0)&&cam.z>=3;
  /* put the map under a part of the screen. false: too much of it is not painted yet */
  function under(r){const T=size(),d=dpr(),E=reachT(T),x0=Math.floor((cam.x+r[0])/T),x1=Math.floor((cam.x+r[2]-.01)/T),y0=Math.floor((cam.y+r[1])/T),y1=Math.floor((cam.y+r[3]-.01)/T),L=[],busy=moving();let miss=0;for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){if(x<E[0]||x>E[2]||y<E[1]||y>E[3])continue;const t=TL.get(pic(x,y,T));if(!t)miss++;L.push([x,y,t])}const soft=miss&&hasO();if(miss>2&&!soft)return false;
    const X0=Math.round(r[0]*d),Y0=Math.round(r[1]*d),X1=Math.round(r[2]*d),Y1=Math.round(r[3]*d);sg.setTransform(1,0,0,1,0,0);sg.globalAlpha=1;sg.globalCompositeOperation='source-over';sg.save();sg.beginPath();sg.rect(X0,Y0,X1-X0,Y1-Y0);sg.clip();sg.fillStyle=mix('#101316',EP,.03);sg.fillRect(X0,Y0,X1-X0,Y1-Y0);if(soft){rough(sg,X0,Y0,X1,Y1,d);RGH=1}
    /* a piece that is a little out of date is good enough while he drags. It is put right as soon as he stops */
    for(const q of L){let t=q[2];if(!t){if(soft)continue;t=tile(q[0],q[1],T,1)}else if(t.v!==VER){if(busy)RGH=1;else t=tile(q[0],q[1],T)}else{TL.delete(t.k);TL.set(t.k,t)}if(t&&t.c.width)sg.drawImage(t.c,Math.round((t.x*T-cam.x)*d),Math.round((t.y*T-cam.y)*d))}sg.restore();return true}
  /* the whole map, nearest pieces first, as long as there is time */
  function todo(all){const T=size(),E=reachT(T),W=wrap.clientWidth,H=cv.clientHeight,cx=(cam.x+W/2)/T-.5,cy=(cam.y+H/2)/T-.5,n=CAP()*.9/(T*dpr())**2,L=[];for(let y=E[1];y<=E[3];y++)for(let x=E[0];x<=E[2];x++)L.push([Math.hypot(x-cx,y-cy),x,y]);L.sort((a,b)=>a[0]-b[0]);return(all?L:L.filter(q=>(q[1]+1)*T>cam.x-W*.6&&q[1]*T<cam.x+W*1.6&&(q[2]+1)*T>cam.y-H*.6&&q[2]*T<cam.y+H*1.6)).slice(0,Math.floor(n)).filter(q=>{const t=TL.get(pic(q[1],q[2],T));return!t||t.v!==VER}).map(q=>[q[1],q[2],T])}
  const load=keyed(ms=>{const t=performance.now();let n=0;small(1).forEach(q=>smallDo(q,1));for(const q of small(2)){if(performance.now()-t>ms)return false;smallDo(q,2)}for(const q of todo()){if(performance.now()-t>ms)return false;tile(...q,1);n++}return true});
  let fT=0;const seen0=(q)=>{const T=q[2],W=wrap.clientWidth,H=cv.clientHeight;return(q[0]+1)*T>cam.x&&q[0]*T<cam.x+W&&(q[1]+1)*T>cam.y&&q[1]*T<cam.y+H};
  function fill(){if(fT||window.NOPAINT)return;fT=setTimeout(()=>{fT=0;fill1()},0)}
  const fill1=keyed(()=>{if(!B||window.NOPAINT||!wrap.clientWidth||document.hidden||!L)return;const again=ms=>{if(!fT)fT=setTimeout(()=>{fT=0;fill1()},ms)};if(moving())return again(90);DECK.plan();if(!canT()){if(ZB){whole();show(now())}return}scan();
    const t=performance.now();if(!hasO()){const Q=small(1);if(Q.length){for(const q of Q){smallDo(q,1);if(performance.now()-t>12)break}return again(2)}}const A=todo(),V=A.filter(seen0),wait1=ZB||RGH;/* what he is looking at comes first, then the small map, then the rest */if(V.length){const m=wait1?11:5;for(const q of V){tile(...q,1);if(performance.now()-t>m)break}return again(4)}
    if(wait1){RGH=0;ZB=null;L.z=-1;/* the map is in, but the people did not fit in: paint everything before it is shown, or they would be gone for a moment */if(!part())whole();show(now());return again(20)}
    for(const n of[1,2]){const Q=small(n);if(Q.length){for(const q of Q){smallDo(q,n);if(performance.now()-t>(lvl(2)?4:9))break}return again(lvl(2)?14:6)}}if(A.length){for(const q of A){tile(...q,1);if(performance.now()-t>4)break}again(14)}});
  const ukey=u=>shown(u)?[Math.round(apart(u)/3),px(u),py(u),u.az||0,u.stance,u.hp>0,u.hp>0?Math.round(u.rep.f*30):0,u.quit,u.sup,u.stun,u.burn,u===S.sel,cur()===u,cam.z>=17?ICO.cover(u)+ICO.conds(u).join():''].join():ghostOn(u)?'g'+u.last.x+','+u.last.y:'';
  const ghostOn=u=>S.view==='player'&&u.side==='e'&&u.last&&(u.hp>0||u.gone);
  const upos=u=>shown(u)?[px(u),py(u),u.az||0]:ghostOn(u)?[u.last.x,u.last.y,0]:null;
  const hkey=()=>S.hov&&!S.busy&&(S.view==='player'||BOSS.mine(S.sel))&&S.sel&&S.mode==='move'?S.hov.join():S.hov?S.hov.join():'';
  const hcells=()=>{if(!S.hov||!B.in(...S.hov))return[];const c=[S.hov.slice()];if((S.view==='player'||BOSS.mine(S.sel))&&!S.busy&&S.sel&&S.mode==='move'&&cur()===S.sel&&RCH.has(S.hov[1]*B.w+S.hov[0])){c.push([S.sel.x,S.sel.y]);routeTo(S.hov).forEach(q=>c.push(q))}return c};
  const box=(cells,m,up)=>{let a=1e9,b=1e9,c=-1e9,d=-1e9;cells.forEach(q=>{const p=pr(q[0]+.5,q[1]+.5,q[2]||0);a=Math.min(a,p[0]);c=Math.max(c,p[0]);b=Math.min(b,p[1]);d=Math.max(d,p[1])});return[a-m,b-up,c+m,d+m]};
  /* a person: himself, his icons, and the walls in front of him that turn see-through */
  const person=o=>{const z=cam.z;return z<17?box([o],z*2.7+(z<13?14:62),z*2.9+12):box([o],Math.max(90,z*2.7),Math.max(80,z*2.9))};
  /* squares he can reach, his route, watch sectors: where they are */
  const over=()=>{const O=[];if(RCH.size){let a=1e9,b=1e9,c=0,d=0;RCH.forEach((v,k)=>{if(!v)return;const x=k%B.w,y=(k-x)/B.w;a=Math.min(a,x);b=Math.min(b,y);c=Math.max(c,x);d=Math.max(d,y)});if(c>=a)O.push([RCH,'r'+(S.sel&&S.sel.id),a,b,c,d])}if(S.way&&S.sel&&S.way.id===S.sel.id&&!S.busy&&(S.view==='player'||BOSS.mine(S.sel))){const p=S.way.path.concat(S.way.pts,[[S.sel.x,S.sel.y]]),X=p.map(q=>q[0]),Y=p.map(q=>q[1]);O.push([0,'w'+p.join()+!!S.hov,Math.min(...X),Math.min(...Y),Math.max(...X),Math.max(...Y)])}
    U.forEach(w=>{if(!w.zone||outU(w)||!(w.side==='p'||S.view==='dm'))return;const f=watchField(w);O.push([0,'z'+[w.id,w.x,w.y,w.g&&w.g.n,w.zone.to,w.zone.w,f.sig].join(),...f.box])});return O};
  const ovBox=o=>box([[o[2],o[3]],[o[4],o[3]],[o[2],o[5]],[o[4],o[5]]],cam.z*1.4,cam.z*1.4);
  function remember(){L={geo:geo(),v:VER,ov:over(),s:sig(),x:cam.x,y:cam.y,z:cam.z,u:new Map(U.map(u=>[u,{k:ukey(u),o:upos(u)}])),h:hkey(),hc:hcells(),mk:MKD&&S.hov?MKD:null,cut:DECK.cut(),lit:DECK.lit(),top:DECK.top(),all:S.view==='dm'||S.watch};(B.blood||[]).forEach(e=>e._s=e.v||L.all?1:0)}
  const snap=()=>{const d=dpr();cam.x=Math.round(cam.x*d)/d;cam.y=Math.round(cam.y*d)/d};
  function whole(){const t=performance.now();snap();scan();ZB=null;clearTimeout(zt);paintAll(null);remember();const c=performance.now()-t;cost=cost?cost*.6+c*.4:c;full0=now();stat.full++}
  /* only what changed. false: that is not enough, paint it all */
  const lastL=()=>({v:VER,ov:[],u:new Map(),h:'',hc:[],cut:new Set(),lit:null,top:S.fl||0,bare:1});
  function part(){if(!L)return false;const s0=sig(),ok=L.s===s0;snap();scan();DECK.plan();const d=dpr(),W=wrap.clientWidth,H=cv.clientHeight,sz=scene.width===Math.round(W*d)&&scene.height===Math.round(H*d);let dx=Math.round((cam.x-L.x)*d),dy=Math.round((cam.y-L.y)*d);const near=ok&&L.z===cam.z&&Math.abs(dx)<=W*d*.6&&Math.abs(dy)<=H*d*.6&&DECK.lit()===L.lit&&DECK.top()===L.top;
    if(near&&step(L,dx,dy,W,H,d,.5))return true;
    /* too much is different: the finished map, with everybody on top */
    ZB=null;if(!sz||!canT()||!under([0,0,W,H]))return false;L=Object.assign(lastL(),{geo:geo(),s:s0,x:cam.x,y:cam.y,z:cam.z});stat.jump=(stat.jump||0)+1;return step(L,0,0,W,H,d,.85)}
  function step(L0,dx,dy,W,H,d,lim){const R=[],F=[];const nu=since(L0.v);if(!nu)return false;nu.forEach(e=>R.push(spotBox(e)));
    const C=DECK.cut(),ch=[];if(C!==L0.cut&&(C.size||L0.cut.size)){C.forEach(k=>{if(!L0.cut.has(k))ch.push(k)});L0.cut.forEach(k=>{if(!C.has(k))ch.push(k)})}if(ch.length)R.push(box(ch.map(k=>[k%B.w,Math.floor(k/B.w)]),cam.z*2.4,cam.z*3));
    U.forEach(u=>{const k=ukey(u),p=L0.u.get(u),o=upos(u);if(!p){if(o)R.push(person(o));return}if(p.k!==k){if(p.o)R.push(person(p.o));if(o)R.push(person(o))}else if(o)F.push(person(o))});
    const O=over();O.forEach(o=>{if(!L0.ov.some(q=>q[0]===o[0]&&q[1]===o[1]))R.push(ovBox(o));else F.push(ovBox(o))});L0.ov.forEach(o=>{if(!O.some(q=>q[0]===o[0]&&q[1]===o[1]))R.push(ovBox(o))});
    const mk=MKD&&S.hov?MKD:null;if((mk||'')+''!==(L0.mk||'')+''){if(L0.mk)R.push(person(L0.mk));if(mk)R.push(person(mk))}else if(mk)F.push(person(mk));
    const h=hkey();if(h!==L0.h){if(L0.hc.length)R.push(box(L0.hc,cam.z*1.2,cam.z*1.2));const c=hcells();if(c.length)R.push(box(c,cam.z*1.2,cam.z*1.2))}else if(h){const c=hcells();if(c.length)F.push(box(c,cam.z*1.2,cam.z*1.2))}if(C.size&&!ch.length)F.push(box([...C].map(k=>[k%B.w,Math.floor(k/B.w)]),cam.z*2.4,cam.z*3));
    const SR=[];if(dx>0)SR.push([W-dx/d-1,0,W,H]);if(dx<0)SR.push([0,0,-dx/d+1,H]);if(dy>0)SR.push([0,H-dy/d-1,W,H]);if(dy<0)SR.push([0,0,W,-dy/d+1]);
    /* to whole pixels, inside the screen, and put together where they touch */
    const fit1=r=>clipR(r,W+(d%1?1:0),H+(d%1?1:0),d),yes=r=>r[2]>r[0]&&r[3]>r[1],ar=Q=>Q.reduce((s,r)=>s+(r[2]-r[0])*(r[3]-r[1]),0);let Q=merge(R.map(fit1).filter(yes));if(ar(Q)>W*H*lim)return false;
    if(dx||dy){const S0=SR.map(fit1).filter(yes),map=canT();/* the new strip comes from the finished map too */
      sg.setTransform(1,0,0,1,0,0);sg.globalAlpha=1;sg.globalCompositeOperation='copy';sg.drawImage(scene,-dx,-dy);sg.globalCompositeOperation='source-over';S0.forEach(r=>{if(map&&under(r)){F.concat(R).forEach(f=>{const q=fit1([Math.max(f[0],r[0]),Math.max(f[1],r[1]),Math.min(f[2],r[2]),Math.min(f[3],r[3])]);if(yes(q))Q.push(q)})}else Q.push(r)});Q=merge(Q)}
    if(!Q.length)stat.skip++;else{stat.part++;Q.forEach(r=>paintAll({x:r[0],y:r[1],w:r[2]-r[0],h:r[3]-r[1]}))}ZB=null;remember();return true}
  /* the zoom level most of the map is finished at, and whether that is all of it: it fills the edges while the camera zooms */
  function best(H){const C=new Map();TL.forEach(t=>{if(!t.o&&t.k.startsWith(H)&&t.c.width)C.set(t.z,(C.get(t.z)||0)+1)});let b=null;C.forEach((n,z)=>{if(!b||n>b[2]){const o=[cam.z];cam.z=z;const E=reachT(size());cam.z=o[0];b=[z,n>=(E[2]-E[0]+1)*(E[3]-E[1]+1)*.9,n]}});return b}
  /* the camera is zooming: stretch the last picture, and paint it sharp now and then and at the end */
  let lz=0;function stretch(){if(L&&L.geo!==geo()){ZB=null;return false}const same=lz===cam.z;lz=cam.z;if(!L)ZB=null;if(ZB&&same&&(Math.round(cam.x)!==Math.round(ZB.cx)||Math.round(cam.y)!==Math.round(ZB.cy))){ZB=null;L.z=-1;RGH=1;return false}if(ZB&&same&&ZB.ok&&L.z!==cam.z){return U.some(u=>{const p=L.u.get(u);return!p||p.k!==ukey(u)})?(ZB=null,L.z=-1,RGH=1,false):true}if(L&&L.geo!==geo()){ZB=null;return false}if(!L||L.z===cam.z&&!ZB||L.z<0||!canT()||!hasO())return false;mvT=now();const s=cam.z/L.z,H=hard()+'|',n=best(H);if(L.z===cam.z){ZB=null;return false}ZB={s,h:H,n,cx:cam.x,cy:cam.y,x:L.x*s-cam.x,y:L.y*s-cam.y,ok:L.s.split('|')[0]+'|'===H&&!U.some(u=>{const p=L.u.get(u);return!p||p.k.split(',').slice(0,2).join()!==ukey(u).split(',').slice(0,2).join()})};stat.zoom++;return true}
  const paint=keyed(()=>{if(!wrap.clientWidth||window.NOPAINT)return;ears();if(!stretch()&&!part()){whole();/* a new fight: the whole map now, before anything moves */if(bake1!==S.run&&$('#setup').hidden&&B){bake1=S.run;PUFF.warm();if(canT())load(1200)}}fill()});
  /* the painted picture onto the screen */
  let ZC=null;function put(c,sh){const d=dpr();if(cv.width!==scene.width){cv.width=scene.width;cv.height=scene.height}if(!ZB||!L){c.drawImage(scene,sh[0],sh[1]);return}if(L&&L.z>0&&!window.OLDZ){/* the weather draws pictures of its own in between: always go by where the camera is right now */ZB.s=cam.z/L.z;ZB.x=L.x*ZB.s-cam.x;ZB.y=L.y*ZB.s-cam.y}c.fillStyle=mix('#101316',EP,.03);c.fillRect(0,0,cv.width,cv.height);c.imageSmoothingEnabled=true;if(!ZC)ZC=document.createElement('canvas');const zk=[cam.x,cam.y,cam.z,cv.width,cv.height,L.x,L.y,L.z,ZB.ok].join();if(ZC.k!==zk){ZC.k=zk;if(ZC.width!==cv.width||ZC.height!==cv.height){ZC.width=cv.width;ZC.height=cv.height}const z=ZC.getContext('2d');z.fillStyle=mix('#101316',EP,.03);z.fillRect(0,0,cv.width,cv.height);rough(z,0,0,cv.width,cv.height,d);/* nobody moved: the last picture fits. Otherwise people are put on the map where they are now */if(ZB.ok)z.drawImage(scene,ZB.x*d,ZB.y*d,scene.width*ZB.s,scene.height*ZB.s)}c.drawImage(ZC,sh[0],sh[1]);
    const x0=ZB.x,y0=ZB.y,x1=x0+scene.width/d*ZB.s,y1=y0+scene.height/d*ZB.s;const E=U.filter(u=>{if(!shown(u))return false;const p=pr(px(u)+.5,py(u)+.5);return(!ZB.ok||p[0]<x0||p[1]<y0||p[0]>x1||p[1]>y1)&&p[0]>-40&&p[1]>-40&&p[0]<cv.width/d+40&&p[1]<cv.height/d+40});if(E.length){c.save();c.setTransform(d,0,0,d,sh[0],sh[1]);g=c;E.sort((a,b)=>a.x+a.y-b.x-b.y).forEach(token);c.restore()}}
  return{dpr,q:level,half,pace,tick,paint,whole,put,setMode,badge,redo(all){L=null;if(all){TL.clear();LS={}}},get tiles(){return TL.size},load,get stat(){return stat},get cost(){return cost},get ema(){return ema},get mode(){return mode},_set:setQ}
})();
/* everything, at once */
function paint(){raf=0;ears();GFX.whole()}
