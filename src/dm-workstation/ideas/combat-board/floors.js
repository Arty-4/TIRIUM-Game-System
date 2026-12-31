/* ===== FLOORS: several boards stacked into one. Floor 2 starts two empty rows after floor 1 ends, so every square still has one address ===== */
const FZ=1.95,stepY=()=>B.fh+2,nF=()=>B.fh?B.nf:1,lv=y=>B.fh?Math.max(0,Math.min(B.nf-1,Math.floor(y/stepY()))):0,ry=y=>B.fh?y-lv(y)*stepY():y,BH=()=>B.fh||B.h,R3=(x,y,z)=>[x,ry(y),z+lv(y)*FZ],isVoid=(x,y)=>!!(B.at(x,y)||{}).void;
/* where something dropped at a square ends up */
const land=(x,y)=>{while(isVoid(x,y)&&y>=stepY())y-=stepY();return y},rowsOf=(y,m)=>{const o=lv(y)*(B.fh?stepY():0);return[o-(m||0),o+BH()+(m||0)]};
const FLOORS=(function(){
  const RAIL={name:'the railing',stuff:'Steel and thick glass',mat:1,tall:0,rail:1},VOID={name:'the drop',stuff:'Open to the floor below',mat:0,tall:0,void:1,shape:'void'};
  const can=k=>!LAY[k]&&BOARD.GEN.K[k][2]==='site'?S.site.n>0:LAY[k]?!LAY[k].out:/^(split|hall|open)$/.test(BOARD.GEN.K[k][2])&&k!=='cave'&&k!=='store';
  const bx={crate:{name:'some crates',stuff:'Wood',mat:1,shape:'crate'},cab:{name:'a steel cabinet',stuff:'Steel',mat:2,shape:'cabinet'},bench:{name:'a wooden bench',stuff:'Wood',mat:1,shape:'bench'},sand:{name:'a sandbag wall',stuff:'Packed sand',mat:3,shape:'barrier'}};
  function build(kind,seed,o,n){if(!LAY[kind]&&BOARD.GEN.K[kind][2]==='site')return BOARD.GEN.make(kind,seed,Object.assign({floors:n},o));const one=s=>LAY[kind]?LAY[kind].build(s,64):BOARD.GEN.make(kind,s,o),b=[one(seed)],w=b[0].w,h=b[0].h,open=!LAY[kind]&&BOARD.GEN.K[kind][2]==='open';let hole=null;
    for(let l=1;l<n;l++)b.push(open?gallery(b[0],seed+l*71):one(seed+l*71));
    if(open)hole=[4,4,w-8,h-8];if(kind==='mall')hole=[5,6,21,6];
    const st=h+2,G=BOARD.base(w,st*n-2,seed*31+7);G.fh=h;G.nf=n;G.high=b[0].high;G.roof=()=>true;G.doors=new Set();G.link=new Map();G.stairs=[];
    if(hole)for(let l=1;l<n;l++){const q=b[l],[x,y,a,d]=hole;q.objs=q.objs.filter(k=>k.x+k.w<=x||k.x>=x+a||k.y+k.h<=y||k.y>=y+d);for(let j=y;j<y+d;j++)for(let i=x;i<x+a;i++){delete q.V[i+','+j];delete q.H[i+','+j]}}
    b.forEach((q,l)=>{const off=l*st;q.objs.forEach(k=>{const c=Object.assign({},k);['x','y','w','h'].forEach(n=>delete c[n]);G.obj(k.x,k.y+off,k.w,k.h,c)});for(const k in q.V){const[x,y]=k.split(',').map(Number);G.V[x+','+(y+off)]=q.V[k]}for(const k in q.H){const[x,y]=k.split(',').map(Number);G.H[x+','+(y+off)]=q.H[k]}q.opens.forEach(k=>{const[x,y]=k.slice(1).split(',').map(Number);G.opens.push(k[0]+x+','+(y+off))})
      if(l&&hole){const[x,y,a,d]=hole;for(let j=y;j<y+d;j++)for(let i=x;i<x+a;i++)G.cell[(j+off)*w+i]=VOID;for(let i=x;i<x+a;i++){G.H[i+','+(y+off)]=RAIL;G.H[i+','+(y+d+off)]=RAIL}for(let j=y;j<y+d;j++){G.V[x+','+(j+off)]=RAIL;G.V[(x+a)+','+(j+off)]=RAIL}}
      if(l)for(let j=off-2;j<off;j++)for(let i=0;i<w;i++)G.cell[j*w+i]=VOID});
    const id=(x,y)=>y*w+x,join=(a,c,k)=>{[[a,c],[c,a]].forEach(([p,q])=>{if(!G.link.has(p))G.link.set(p,[]);G.link.get(p).push([q,k])})};
    /* the mall's escalator comes up through the opening */
    if(kind==='mall')for(let l=1;l<n;l++)for(const y of[8,9]){delete G.V['26,'+(y+l*st)];if(l===1)join(id(20,y),id(26,y+st),4);for(const c of[[19,y],[20,y]]){const k=G.at(c[0],c[1]+(l-1)*st);if(k&&!k.void)gone(G,k)}const k=G.at(26,y+l*st);if(k)gone(G,k)}
    /* stairs: the same square on every floor */
    const big=[];for(let l=0;l<n;l++){let m=null;for(let y=0;y<h;y+=2)for(let x=0;x<w;x+=2){const o=G.at(x,y+l*st);if(o)continue;if(m&&m.has(id(x,y+l*st)))continue;G.ai=true;const D=BOARD.reach(G,{x,y:y+l*st,side:'z'},999,new Map());G.ai=false;if(!m||D.size>m.size)m=D}big.push(m)}
    const R=BOARD.rng(seed*7+3),C=[];for(let y=1;y<h-1;y++)for(let x=1;x<w-1;x++)if(big.every((m,l)=>m&&m.has(id(x,y+l*st)))&&!Object.values(G.opens).some(k=>{const q=k.slice(1).split(',').map(Number);return Math.abs(q[0]-x)<=1&&Math.abs(q[1]%st-y)<=1})){let e=0;for(let l=0;l<n;l++)e+=[G.V[x+','+(y+l*st)],G.V[(x+1)+','+(y+l*st)],G.H[x+','+(y+l*st)],G.H[x+','+(y+1+l*st)]].filter(Boolean).length;C.push([x,y,e*.5+R()])}
    const want=w>22?2:1;for(let k=0;k<want&&C.length;k++){const c=C.map(c=>[c,c[2]+(G.stairs.length?Math.min(14,Math.hypot(c[0]-G.stairs[0].x,c[1]-G.stairs[0].y))*.5:Math.abs(c[0]-w*.35)*-.12)]).sort((a,b)=>b[1]-a[1])[0][0];G.stairs.push({x:c[0],y:c[1]});for(let l=1;l<n;l++)join(id(c[0],c[1]+(l-1)*st),id(c[0],c[1]+l*st),3)}
    return G}
  function gone(G,k){const i=G.objs.indexOf(k);if(i>=0)G.objs.splice(i,1);for(let a=0;a<k.w;a++)for(let c=0;c<k.h;c++)if(G.at(k.x+a,k.y+c)===k)G.cell[(k.y+c)*G.w+k.x+a]=null}
  /* a gallery around an open hall */
  function gallery(g0,s){const q=BOARD.base(g0.w,g0.h,s),R=q.R;for(const k in g0.V){const x=+k.split(',')[0];if(x===0||x===g0.w)q.V[k]=g0.V[k]}for(const k in g0.H){const y=+k.split(',')[1];if(y===0||y===g0.h)q.H[k]=g0.H[k]}for(let i=0;i<Math.round((g0.w+g0.h)/5);i++){const t=q.pick(Object.keys(bx)),hz=R()<g0.w/(g0.w+g0.h),x=hz?1+Math.floor(R()*(g0.w-3)):R()<.5?1:g0.w-3,y=hz?(R()<.5?1:g0.h-3):1+Math.floor(R()*(g0.h-3)),w=hz&&t!=='cab'?2:1,h=!hz&&t!=='cab'?2:1;if(q.free(x,y,w,h))q.obj(x,y,w,h,bx[t])}return q}
  /* stairs and the escalator's top, drawn on the floor */
  function draw(L){(B.stairs||[]).forEach(s=>{const y=s.y+L*stepY();poly(quad(s.x+.05,y+.05,.9,.9),mix('#2b3238',EP,.12),'#cfd6dc',1.4);if(cam.z<10)return;g.strokeStyle='#cfd6dc';g.lineWidth=Math.max(1,cam.z*.05);g.beginPath();for(let i=1;i<5;i++){g.moveTo(...pr(s.x+.15,y+i*.2));g.lineTo(...pr(s.x+.85,y+i*.2))}g.stroke();if(iso()&&L<nF()-1){g.globalAlpha=.4;g.setLineDash([3,4]);g.beginPath();g.moveTo(...pr(s.x+.5,y+.5));g.lineTo(...pr(s.x+.5,y+.5,FZ));g.stroke();g.setLineDash([]);g.globalAlpha=1}})}
  const name=L=>nF()===1?'':L===0?'Ground floor':L===1?'Second floor':'Third floor';
  return{can,build,draw,name,RAIL}
})();
