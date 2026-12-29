/* Boris's entrances and exits. Every transition is one function of u (0 = not here, 1 = standing in the lounge); leaving plays it backwards, out the other side. */
const TX=(function(){
 const cl=(v,a=0,b=1)=>v<a?a:v>b?b:v,seg=(u,a,b)=>cl((u-a)/(b-a)),ease=t=>t*t*(3-2*t),outB=t=>{const c=1.70158;return 1+(c+1)*(t-1)**3+c*(t-1)**2},outC=t=>1-(1-t)**3,inC=t=>t**3,lerp=(a,b,t)=>a+(b-a)*t,PI=Math.PI;
 const bounce=t=>{const n=7.5625,d=2.75;return t<1/d?n*t*t:t<2/d?n*(t-=1.5/d)*t+.75:t<2.5/d?n*(t-=2.25/d)*t+.9375:n*(t-=2.625/d)*t+.984375};
 const rng=s=>()=>((s=s*16807%2147483647)-1)/2147483646;
 const mk=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c};
 let W,H,A,AD,P,PB,NEWS,G=1500; /* W,H: his size on screen. Textures are TW x TH. */
 const TW=600,TH=824;
 function paper(c,w,h){c.fillStyle='#f6f1e2';c.fillRect(0,0,w,h);const r=rng(9);c.globalAlpha=.05;for(let i=0;i<900;i++){c.fillStyle=r()>.5?'#000':'#a97';c.fillRect(r()*w,r()*h,2,2)}c.globalAlpha=1}
 function init(img){
  A=mk(TW,TH,(c,w,h)=>c.drawImage(img,0,0,w,h));
  AD=mk(TW,TH,(c,w,h)=>{c.drawImage(img,0,0,w,h);c.globalCompositeOperation='source-in';c.fillStyle='#05070f';c.fillRect(0,0,w,h)});
  P=mk(TW,TH,(c,w,h)=>{paper(c,w,h);c.drawImage(A,0,0)});
  PB=mk(TW,TH,(c,w,h)=>{paper(c,w,h);c.strokeStyle='rgba(70,120,190,.35)';c.lineWidth=2;for(let y=60;y<h;y+=34){c.beginPath();c.moveTo(0,y);c.lineTo(w,y);c.stroke()}c.strokeStyle='rgba(210,70,70,.45)';c.beginPath();c.moveTo(70,0);c.lineTo(70,h);c.stroke()});
  NEWS=mk(TW,TH,(c,w,h)=>{paper(c,w,h);c.fillStyle='#e7dfca';c.globalAlpha=.6;c.fillRect(0,0,w,h);c.globalAlpha=1;c.fillStyle='#15130f';c.textAlign='center';c.font='700 60px Georgia,serif';c.fillText('The Daily Boris',w/2,66);c.fillRect(24,82,w-48,3);c.font='15px Georgia,serif';c.fillText('Belgrade     Late edition     Price: ask Boris',w/2,104);c.fillRect(24,114,w-48,2);c.font='900 76px Georgia,serif';c.fillText('BORIS ONLINE',w/2,190,w-50);c.save();c.beginPath();c.rect(130,212,340,430);c.clip();c.fillStyle='#cfc8b4';c.fillRect(130,212,340,430);c.drawImage(A,130,205,340,467);c.restore();c.strokeStyle='#15130f';c.lineWidth=2;c.strokeRect(130,212,340,430);c.fillStyle='rgba(20,18,14,.55)';const r=rng(4);for(let y=226;y<640;y+=13){c.fillRect(26,y,70+r()*24,5);c.fillRect(w-120,y,70+r()*24,5)}for(let y=660;y<806;y+=13)for(let k=0;k<4;k++)c.fillRect(26+k*140,y,100+r()*26,5)});
 }
 const setSize=(w,h)=>{W=w;H=h};
 /* ---- small 3D painter ---- */
 const L=[.32,-.5,.8],nrm=v=>{const l=Math.hypot(...v)||1;return v.map(x=>x/l)};
 const rx=(p,a)=>{const s=Math.sin(a),c=Math.cos(a);return[p[0],p[1]*c-p[2]*s,p[1]*s+p[2]*c]},ry=(p,a)=>{const s=Math.sin(a),c=Math.cos(a);return[p[0]*c+p[2]*s,p[1],-p[0]*s+p[2]*c]},rz=(p,a)=>{const s=Math.sin(a),c=Math.cos(a);return[p[0]*c-p[1]*s,p[0]*s+p[1]*c,p[2]]};
 const pj=p=>{const s=G/Math.max(80,G-p[2]);return[p[0]*s,p[1]*s]};
 function tri(c,tex,p,u,al,sh){
  const[x0,y0]=p[0],[x1,y1]=p[1],[x2,y2]=p[2],[a0,b0]=u[0],[a1,b1]=u[1],[a2,b2]=u[2],d=(a1-a0)*(b2-b0)-(a2-a0)*(b1-b0);if(Math.abs(d)<.01)return;
  const mx=(x0+x1+x2)/3,my=(y0+y1+y2)/3,g=.7,o=q=>{const dx=q[0]-mx,dy=q[1]-my,l=Math.hypot(dx,dy)||1;return[q[0]+dx/l*g,q[1]+dy/l*g]};
  const A1=((x1-x0)*(b2-b0)-(x2-x0)*(b1-b0))/d,B1=((y1-y0)*(b2-b0)-(y2-y0)*(b1-b0))/d,C1=((x2-x0)*(a1-a0)-(x1-x0)*(a2-a0))/d,D1=((y2-y0)*(a1-a0)-(y1-y0)*(a2-a0))/d;
  c.save();c.beginPath();c.moveTo(...o(p[0]));c.lineTo(...o(p[1]));c.lineTo(...o(p[2]));c.closePath();c.clip();c.transform(A1,B1,C1,D1,x0-A1*a0-C1*b0,y0-B1*a0-D1*b0);
  for(const[t,k]of tex)if(k>.004){c.globalAlpha=al*k;c.drawImage(t,0,0)}if(sh){c.globalAlpha=al*sh;c.fillStyle='#1a1830';c.fillRect(-20,-20,TW+40,TH+40)}c.restore()}
 /* faces: {p:[3D points], u:[texture points], t:front, b:back, s:shading strength} */
 function paint(c,F,al=1){
  F.forEach(f=>{f.q=f.p.map(pj);f.z=f.p.reduce((a,p)=>a+p[2],0)/f.p.length+(f.o||0)});F.sort((a,b)=>a.z-b.z);
  for(const f of F){let ar=0,au=0;const n=f.q.length;for(let i=0;i<n;i++){const j=(i+1)%n;ar+=f.q[i][0]*f.q[j][1]-f.q[j][0]*f.q[i][1];au+=f.u[i][0]*f.u[j][1]-f.u[j][0]*f.u[i][1]}
   if(Math.abs(ar)<.4)continue;const back=ar*au<0,a=f.p[0],b=f.p[1],e=f.p[2],N=nrm([(b[1]-a[1])*(e[2]-a[2])-(b[2]-a[2])*(e[1]-a[1]),(b[2]-a[2])*(e[0]-a[0])-(b[0]-a[0])*(e[2]-a[2]),(b[0]-a[0])*(e[1]-a[1])-(b[1]-a[1])*(e[0]-a[0])]);
   if(f.N)for(let i=0;i<3;i++)N[i]=f.N[i];const li=Math.abs(N[0]*L[0]+N[1]*L[1]+N[2]*L[2]),sh=cl((.8-li)*1.05)*(f.s==null?.8:f.s),tx=back?(f.b||f.t):f.t,fa=al*(f.a==null?1:f.a);
   const T=[[tx,1]];if(tx===A)T.push([AD,sh]);
   for(let i=1;i<n-1;i++)tri(c,T,[f.q[0],f.q[i],f.q[i+1]],[f.u[0],f.u[i],f.u[i+1]],fa,tx!==A&&sh>.01?sh:0)}}
 const uv=(x,y)=>[(x/W+.5)*TW,(y/H+.5)*TH];
 function grid(nx,ny,f,o={}){const F=[],V=[];for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){const x=(i/nx-.5)*W,y=(j/ny-.5)*H;V.push([f(x,y,i,j),uv(x,y)])}
  for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const a=V[j*(nx+1)+i],b=V[j*(nx+1)+i+1],d=V[(j+1)*(nx+1)+i],e=V[(j+1)*(nx+1)+i+1];const q=o.sm?(()=>{const p=[0,1,2].map(k=>e[0][k]-a[0][k]),r=[0,1,2].map(k=>d[0][k]-b[0][k]);return nrm([p[1]*r[2]-p[2]*r[1],p[2]*r[0]-p[0]*r[2],p[0]*r[1]-p[1]*r[0]])})():null;F.push({p:[a[0],b[0],e[0]],u:[a[1],b[1],e[1]],N:q,...o},{p:[a[0],e[0],d[0]],u:[a[1],e[1],d[1]],N:q,...o})}return F}
 function flat(c,al=1){c.globalAlpha=al;c.drawImage(A,-W/2,-H/2,W,H);c.globalAlpha=1}
 function sheet(c,al){if(al<=0)return;c.globalAlpha=al;c.drawImage(P,-W/2,-H/2,W,H);c.globalAlpha=1}
 /* the paper he is drawn on lets go of him */
 const cutout=(c,t)=>{flat(c);sheet(c,1-ease(t))};
 /* ---- real paper folding: each fold splits the sheet along a crease and turns one side over ---- */
 function split(P0,a,d){const out=[[],[]],n=[-d[1],d[0]],s=P0.p.map(p=>(p[0]-a[0])*n[0]+(p[1]-a[1])*n[1]);const k=P0.p.length;for(let i=0;i<k;i++){const j=(i+1)%k,A0=[P0.p[i],P0.u[i]],B0=[P0.p[j],P0.u[j]];if(s[i]>=-1e-6)out[1].push(A0);if(s[i]<=1e-6)out[0].push(A0);if((s[i]>1e-6&&s[j]<-1e-6)||(s[i]<-1e-6&&s[j]>1e-6)){const t=s[i]/(s[i]-s[j]),m=[[lerp(A0[0][0],B0[0][0],t),lerp(A0[0][1],B0[0][1],t)],[lerp(A0[1][0],B0[1][0],t),lerp(A0[1][1],B0[1][1],t)]];out[0].push(m);out[1].push(m)}}
  const mkp=(l)=>{if(l.length<3)return null;let ar=0;l.forEach((q,i)=>{const r=l[(i+1)%l.length];ar+=q[0][0]*r[0][1]-r[0][0]*q[0][1]});return Math.abs(ar)<.5?null:{p:l.map(q=>q[0]),u:l.map(q=>q[1]),L:P0.L}};return[mkp(out[0]),mkp(out[1])]}
 function folds(groups){let S=[{p:[[-W/2,-H/2],[W/2,-H/2],[W/2,H/2],[-W/2,H/2]],u:[[0,0],[TW,0],[TW,TH],[0,TH]],L:0}];const st=[];
  for(const g of groups){let R=S.map(x=>({...x,m:-1}));g.forEach((c,ci)=>{const d=nrm(c.d),N=[];R.forEach(x=>{if(x.m>=0){N.push(x);return}const[lo,hi]=split(x,c.a,d);if(lo)N.push({...lo,m:-1});if(hi)N.push({...hi,m:ci})});R=N});
   const mx=Math.max(...R.map(x=>x.L));R.forEach(x=>x.L2=x.m<0?x.L:2*mx+1-x.L);st.push({R,g});
   S=R.map(x=>{if(x.m<0)return{p:x.p,u:x.u,L:x.L2};const c=g[x.m],d=nrm(c.d),n=[-d[1],d[0]];return{p:x.p.map(p=>{const k=(p[0]-c.a[0])*n[0]+(p[1]-c.a[1])*n[1];return[p[0]-2*k*n[0],p[1]-2*k*n[1]]}),u:x.u,L:x.L2}})}
  return{st,end:S}}
 function pose(FD,k,t,f=p=>p){const s=FD.st[k],th=PI*t;return s.R.map(x=>{const lz=lerp(x.L,x.L2,t)*1.2;let p;if(x.m<0)p=x.p.map(q=>[q[0],q[1],lz]);else{const c=s.g[x.m],d=nrm(c.d),n=[-d[1],d[0]];p=x.p.map(q=>{const h=(q[0]-c.a[0])*n[0]+(q[1]-c.a[1])*n[1],w=h*(Math.cos(th)-1);return[q[0]+n[0]*w,q[1]+n[1]*w,h*Math.sin(th)+lz]})}return{p:p.map(f),u:x.u,t:P,b:PB,o:lz*.01}})}
 const cen=E=>{let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;E.forEach(q=>q.p.forEach(p=>{x0=Math.min(x0,p[0]);x1=Math.max(x1,p[0]);y0=Math.min(y0,p[1]);y1=Math.max(y1,p[1])}));return[(x0+x1)/2,(y0+y1)/2]};
 /* ---- the bird ---- */
 function bird(op,fl,M){const F=[],B=(p,u,o)=>F.push({p:p.map(M),u:u.map(([a,b])=>[a*TW,b*TH]),t:P,b:PB,...o}),w=9*op;
  const N=[44,-4,0],T=[-46,-4,0],K=[0,34,0];
  for(const s of[-1,1]){const R=[0,-10,w*s];B([N,R,K],[[.1,.75],[.4,.6],[.35,.95]]);B([T,R,K],[[.75,.75],[.5,.6],[.5,.95]]);
   const na=lerp(-1.9,0,op),hd=rz([48,-66,0],na),bk=rz([72,-50,0],na);B([[24,2,5*s],[42,-2,0],[42+hd[0],-4+hd[1],0]],[[.2,.8],[.3,.8],[.4,.5]]);B([[42+hd[0],-4+hd[1],0],[42+bk[0],-4+bk[1],0],[42+hd[0]*.86,-4+hd[1]*.84,3*s]],[[.55,.1],[.7,.15],[.55,.2]]);
   const ta=lerp(1.9,0,op),tl=rz([-58,-52,0],ta);B([[-24,2,5*s],[-42,-2,0],[-42+tl[0],-4+tl[1],0]],[[.7,.8],[.8,.8],[.9,.55]]);
   const ph=lerp(1.45,fl,op),p2=ph+lerp(0,fl*.5-.15,op),wl=lerp(58,72,op),t1=y=>[y,-9-Math.sin(ph)*wl,s*(w+Math.cos(ph)*wl)],m1=t1(26),m2=t1(-30),tp=[-10,m1[1]-Math.sin(p2)*66,m1[2]+s*Math.cos(p2)*66];
   const U=s>0?[[.22,.22],[.78,.22],[.78,.42],[.22,.42],[.5,.6]]:[[.78,.22],[.22,.22],[.22,.42],[.78,.42],[.5,.6]];B([[30,-8,w*s],[-34,-8,w*s],m2,m1],[U[0],U[1],U[2],U[3]]);B([m1,m2,tp],[U[3],U[2],U[4]])}return F}
 const FD={};const need=()=>{const k=W+'x'+H;if(FD.k===k)return;FD.k=k;FD.b=folds([[{a:[0,0],d:[W,H]}],[{a:[0,0],d:[-H,W]}],[{a:[-W*.18,H*.1],d:[-.4,1]}]]);
  const top=[0,-H/2],r=(a,s)=>({a:top,d:s>0?[-Math.sin(a),-Math.cos(a)]:[-Math.sin(a),Math.cos(a)]});FD.p=folds([[r(PI/4,1),r(PI/4,-1)],[r(PI/8,1),r(PI/8,-1)]]);
  let E=FD.p.end;for(const x of[0,-W*.09,W*.09]){const N=[];E.forEach(q=>split(q,[x,0],[0,1]).forEach(z=>z&&N.push(z)));E=N}FD.pe=E};
 const X={};
 X.origami={n:'Origami bird',d:4.6,f(c,u,o){need();const m=o.m,C=cen(FD.b.end),big=W/200;
  if(u<.44){const t=u/.44,q=1-ease(t),a=q*5.2,x=m*(-q*o.vw*.62-Math.sin(a)*W*.9*q),y=-Math.sin(a*1.05)*H*.5*q-H*.12*q-H*.1*Math.sin(t*PI)+C[1]*(1-q),s=big*lerp(1.12,1.9,q*q),fl=.25+Math.sin(u*78)*.75;o.front(q>.08);
   const yaw=(m>0?0:PI)+Math.cos(a)*.5*m,M=p=>{p=rx(p,.42);p=ry(p,yaw);p=rz(p,-.22*Math.cos(a)*m);return[p[0]*s+x+C[0]*(1-q),p[1]*s+y,p[2]*s]};paint(o.c(),bird(1,fl,M));return}
  if(u<.52){const t=ease(seg(u,.44,.52)),s=big*lerp(1.12,1.3,t);const M=p=>{p=rx(p,.42*(1-t));p=ry(p,(m>0?0:PI)*(1-t));return[p[0]*s+C[0],p[1]*s+C[1],p[2]*s]};if(t<.75)paint(c,bird(1-t,.25*(1-t)+1.2*t,M),1-seg(t,.55,.75));if(t>.35){const k=lerp(.62,1,seg(t,.35,1)),z=(1-t)*2.2;c.save();c.globalAlpha=1;paint(c,pose(FD.b,2,1,p=>{const q=rz([(p[0]-C[0])*k,(p[1]-C[1])*k,p[2]],z*m);return[q[0]+C[0],q[1]+C[1],q[2]]}),seg(t,.35,.55));c.restore()}return}
  if(u<.88){const t=seg(u,.52,.88)*3,k=2-Math.min(2,Math.floor(t)),f=1-ease(cl((t-(2-k))*1.12)),tl=.22*Math.sin(seg(u,.52,.88)*PI);paint(c,pose(FD.b,k,f,p=>rx(ry(p,tl*m),-tl*.6)));return}
  cutout(c,seg(u,.9,1))}};
 X.plane={n:'Paper airplane',d:4.4,f(c,u,o){need();const m=o.m,b=W*.09;
  const body=q=>FD.pe.map(x=>({p:x.p.map(p=>{const s=Math.sign(p[0])||1,a=Math.abs(p[0]),al=q*1.48;return a<=b+.01?[s*a*Math.cos(al),p[1],-(b-a)*Math.sin(al)+x.L*.8]:[s*(b*Math.cos(al)+(a-b)*Math.cos(.16*q)),p[1],(a-b)*Math.sin(.16*q)+x.L*.8]}),u:x.u,t:P,b:PB}));
  if(u<.46){const t=u/.46,pt=t=>{const q=1-t,a=q*q*7.2;return[m*(-(q**1.5)*o.vw*.8+Math.sin(a)*W*.75*q),(-.5+.5*Math.cos(a))*H*.75*(q>.05?1:q*20)*Math.min(1,q*3)-q*q*H*.35]},e=ease(t)*.35+t*.65,p0=pt(e),p1=pt(Math.min(1,e+.012)),q=1-e,s=lerp(.62,2,q*q),up=seg(t,.86,1),hd=Math.atan2(p1[1]-p0[1],p1[0]-p0[0])+PI/2;
   const h=lerp(hd,m*.0,ease(up)),rl=(1-up)*(.75*m+Math.sin(q*9)*.35);o.front(s>.95);const M=p=>{p=[p[0]*s,p[1]*s,p[2]*s];p=ry(p,rl);p=rx(p,-.5*(1-up));p=rz(p,h);return[p[0]+p0[0],p[1]+p0[1],p[2]]};paint(o.c(),body(1).map(f=>({...f,p:f.p.map(M)})));return}
  if(u<.56){const t=ease(seg(u,.46,.56)),s=lerp(.62,1,t);paint(c,body(1-t).map(f=>({...f,p:f.p.map(p=>[p[0]*s,p[1]*s,p[2]*s])})));return}
  if(u<.88){const t=seg(u,.56,.88)*2,k=t<1?1:0,f=1-ease(cl((t-(1-k))*1.1)),tl=.2*Math.sin(seg(u,.56,.88)*PI);paint(c,pose(FD.p,k,f,p=>rx(p,tl)));return}
  cutout(c,seg(u,.9,1))}};
 X.ball={n:'Crumpled paper ball',d:4,f(c,u,o){const m=o.m,nx=9,ny=12,r=rng(77),R=W*.21,V=[];for(let i=0;i<(nx+1)*(ny+1);i++){const a=r()*PI*2,z=r()*2-1,k=Math.sqrt(1-z*z)*(.78+r()*.3);V.push([R*k*Math.cos(a),R*k*Math.sin(a),R*z*(.8+r()*.3),(r()-.5)*W*.16])}
  if(u<.42){const t=u/.42,q=1-t,x=-m*q*o.vw*.75,hop=t<.5?1-(t/.5)**2:t<.8?.42*(1-((t-.65)/.15)**2):.14*(1-((t-.9)/.1)**2),y=H*.1-hop*H*.75,sp=-q*13*m,sq=Math.max(0,1-Math.abs(t-.5)/.035)*.3+Math.max(0,1-Math.abs(t-.8)/.03)*.18;o.front(t<.35);const s=lerp(1,1.9,Math.max(0,q-.55)*2);
   paint(o.c(),grid(nx,ny,(X0,Y0,i,j)=>{const v=V[j*(nx+1)+i],p=ry(rz(v,sp),sp*.6);return[p[0]*s*(1+sq)+x,p[1]*s*(1-sq)+y+sq*R,p[2]*s]},{t:P,b:PB,s:1}));return}
  if(u<.86){const t=seg(u,.42,.86),wob=Math.sin(t*26)*(1-t)*.05,e=cl(outC(seg(t,.08,1))+wob);paint(c,grid(nx,ny,(x,y,i,j)=>{const v=V[j*(nx+1)+i],k=e;return[lerp(v[0],x,k),lerp(v[1]+H*.1*(1-k),y,k),lerp(v[2],0,k)+v[3]*(1-k)*k*4*.9+v[3]*.35*(1-t)]},{t:P,b:PB,s:lerp(1,.5,t)}));return}
  cutout(c,seg(u,.88,1))}};
 X.news={n:'Spinning newspaper',d:3.8,f(c,u,o){if(u<.72){const t=seg(u,0,.4),e=outC(t),s=lerp(.02,1.12,e)-(t>=1?.12*ease(seg(u,.4,.46)):0),a=(1-e)*PI*9*o.m;o.front(true);const g=o.c();g.save();g.rotate(a-.06*o.m*seg(u,.3,.4));g.scale(s,s);g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=40;g.drawImage(NEWS,-W/2,-H/2,W,H);g.shadowBlur=0;g.restore();return}
  const t=seg(u,.72,1);flat(c,ease(seg(t,0,.35)));o.front(true);const g=o.c(),k=inC(t);g.save();g.translate(o.m*k*W*.5,k*o.vh*1.1);g.rotate((-.06+k*1.1)*o.m);g.drawImage(NEWS,-W/2,-H/2,W,H);g.restore()}};
 X.peel={n:'Page curl',d:3,f(c,u,o){const t=ease(seg(u,0,.82)),d=nrm([o.m,.55]),mx=(W*Math.abs(d[0])+H*Math.abs(d[1]))/2,R=W*.13,cx=lerp(-mx-R*4,mx+R*.4,t);if(u>=.82)return cutout(c,seg(u,.84,1));
  paint(c,grid(22,30,(x,y)=>{const s=x*d[0]+y*d[1];if(s<=cx)return[x,y,0];const a=(s-cx)/R;let s2,z;if(a<PI){s2=cx+R*Math.sin(a);z=R*(1-Math.cos(a))}else{s2=cx-(s-cx-PI*R);z=2*R+(a-PI)*.4}const k=s2-s;return[x+d[0]*k,y+d[1]*k,z]},{t:P,b:PB,s:.9,sm:1}),seg(u,0,.06))}};
 X.shatter={n:'Broken glass',d:2.8,f(c,u,o){const nx=7,ny=9,r=rng(31),V=[];for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++)V.push([((i+(i&&i<nx?(r()-.5)*.8:0))/nx-.5)*W,((j+(j&&j<ny?(r()-.5)*.8:0))/ny-.5)*H]);const F=[],t=1-seg(u,0,.86);if(t<=0){flat(c);const g=1-seg(u,.86,1);c.globalAlpha=g*.5;c.globalCompositeOperation='source-atop';c.fillStyle='#fff';c.fillRect(-W/2,-H/2,W,H);c.globalCompositeOperation='source-over';c.globalAlpha=1;return}
  o.front(t>.3);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const a=V[j*(nx+1)+i],b=V[j*(nx+1)+i+1],d=V[(j+1)*(nx+1)+i],e=V[(j+1)*(nx+1)+i+1];for(const T of[[a,b,e],[a,e,d]]){const cx=(T[0][0]+T[1][0]+T[2][0])/3,cy=(T[0][1]+T[1][1]+T[2][1])/3,dl=Math.hypot(cx,cy)/H*.3,q=cl((t-.02-dl*.2)/.85),k=q*q,vx=cx*2.2+(r()-.5)*W*2+o.m*W*.6,vy=cy*1.4+(r()-.7)*H*1.4,vz=300+r()*1000,ax=(r()-.5)*14,ay=(r()-.5)*14;
    F.push({p:T.map(p=>{let w=[p[0]-cx,p[1]-cy,0];w=ry(rx(w,ax*q),ay*q);return[w[0]+cx+vx*q,w[1]+cy+vy*q+k*H*1.2,w[2]+vz*q]}),u:T.map(p=>uv(...p)),t:A,b:A,s:.7,a:1-seg(q,.82,1)})}}
  const g=o.c();paint(g,F);if(t<.12){g.strokeStyle='rgba(255,255,255,'+(.75*(1-t/.12))+')';g.lineWidth=1.3;F.forEach(f=>{g.beginPath();f.q.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.closePath();g.stroke()})}}};
 X.vortex={n:'Vortex',d:3.2,f(c,u,o){const nx=15,ny=20,F=[],t=1-u;if(u>.985)return flat(c);o.front(u<.45);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const x=(i+.5)/nx*W-W/2,y=(j+.5)/ny*H-H/2,ds=Math.hypot(x,y)/(H*.62),q=cl(t*1.75-(1-ds)*.72),e=q*q*(3-2*q),an=Math.atan2(y,x)+e*7.5*o.m,rad=Math.hypot(x,y)*(1-e)+e*(H*.75+ds*H*.5)*Math.sin(Math.min(1,q)*PI*.72+.12*q),s=1-e*.55,hx=W/nx/2*s*1.02,hy=H/ny/2*s*1.02,z=e*620*Math.sin(q*PI*.9),k=e*9;
   F.push({p:[[-hx,-hy],[hx,-hy],[hx,hy],[-hx,hy]].map(p=>{const w=ry(rz([p[0],p[1],0],k*o.m),k*.7);return[lerp(x,Math.cos(an)*rad,Math.min(1,e*3)),lerp(y,Math.sin(an)*rad,Math.min(1,e*3)),0].map((v,n)=>v+w[n]+(n===2?z:0))}),u:[uv(x-W/nx/2,y-H/ny/2),uv(x+W/nx/2,y-H/ny/2),uv(x+W/nx/2,y+H/ny/2),uv(x-W/nx/2,y+H/ny/2)],t:A,b:A,s:.6*e,a:1-seg(q,.86,1)})}paint(o.c(),F)}};
 const FACE={};function deco(k){if(FACE[k])return FACE[k];return FACE[k]=mk(TW,TH,(c,w,h)=>{if(k===0){const g=c.createLinearGradient(0,0,w,h);['#ff2a6d','#ffb300','#fff23a','#2ee66b','#19b5fe','#8a3ffc'].forEach((x,i)=>g.addColorStop(i/5,x));c.fillStyle=g;c.fillRect(0,0,w,h)}else if(k===1){for(let y=0;y<h;y+=75)for(let x=0;x<w;x+=75){c.fillStyle=((x+y)/75)%2?'#111':'#19e0d0';c.fillRect(x,y,75,75)}}else{c.fillStyle='#2a1a78';c.fillRect(0,0,w,h);const r=rng(5);for(let i=0;i<46;i++){c.strokeStyle=['#ff4fa3','#ffe14d','#4dffe1'][i%3];c.lineWidth=9;const x=r()*w,y=r()*h,a=r()*6;c.beginPath();if(i%2){c.arc(x,y,20,0,PI*2)}else{c.moveTo(x,y);c.lineTo(x+40*Math.cos(a),y+40*Math.sin(a));c.lineTo(x+40*Math.cos(a)+40*Math.cos(a+1.6),y+40*Math.sin(a)+40*Math.sin(a+1.6))}c.stroke()}}})}
 X.cube={n:'Spinning cube',d:3.4,f(c,u,o){if(u>=.86)return cutout(c,seg(u,.86,1));const t=seg(u,0,.86),e=outC(t),a=(1-e)*PI*4.5*o.m,b=Math.sin((1-e)*PI)*.42,s=lerp(.05,1,e),hw=W/2,x=-o.m*((1-e)**2)*o.vw*.5,y=-Math.sin(t*PI)*H*.25,F=[];o.front(t<.6);
  [[P,0],[deco(0),PI/2],[deco(1),PI],[deco(2),-PI/2]].forEach(([tx,r])=>{for(let j=0;j<5;j++)for(let i=0;i<4;i++){const q=[[i,j],[i+1,j],[i+1,j+1],[i,j+1]].map(([k,l])=>[(k/4-.5)*W,(l/5-.5)*H]);F.push({p:q.map(p=>{let w=ry([p[0],p[1],hw],r+a);w=rx(w,b);return[w[0]*s+x,w[1]*s+y,(w[2]-hw)*s]}),u:q.map(p=>uv(...p)),t:tx,b:tx,s:.6})}});
  const g=o.c();F.forEach(f=>{const q=f.p.map(pj);let ar=0;q.forEach((p,i)=>{const r=q[(i+1)%4];ar+=p[0]*r[1]-r[0]*p[1]});f.v=ar});paint(g,F.filter(f=>f.v>0))}};
 const star=(c,r,a,k=.42)=>{c.beginPath();for(let i=0;i<10;i++){const q=i%2?r*k:r,b=a+i*PI/5-PI/2;c.lineTo(Math.cos(b)*q,Math.sin(b)*q)}c.closePath()};
 X.star={n:'Star wipe',d:2.8,f(c,u,o){const t=ease(seg(u,.05,.8)),R=H*1.75*t,a=(1-t)*4*o.m;c.save();star(c,R,a);c.clip();flat(c);c.restore();if(t<1){const h=['#ff2a6d','#ffb300','#fff23a','#2ee66b','#19b5fe','#b06bff'];h.forEach((x,i)=>{c.strokeStyle=x;c.globalAlpha=.95*(1-seg(t,.7,1));c.lineWidth=W*.018;star(c,R+i*W*.02,a);c.stroke()})}c.globalAlpha=1;
  const r=rng(12);for(let i=0;i<34;i++){const an=r()*PI*2,d0=.3+r()*.8,q=cl(u*1.5-r()*.45),x=Math.cos(an)*d0*H*.75*outC(q),y=Math.sin(an)*d0*H*.6*outC(q)+q*q*H*.15;if(q>0&&q<1){c.save();c.translate(x,y);c.globalAlpha=Math.sin(q*PI);c.fillStyle=['#fff6a8','#ffffff','#ffd23a'][i%3];star(c,W*(.02+r()*.035),q*8,.38);c.fill();c.restore()}else r()}c.globalAlpha=1}};
 X.curtain={n:'Theater curtains',d:4,f(c,u,o){const w=W*.92,h=H*1.16,dr=outC(seg(u,0,.24)),op=ease(seg(u,.34,.72)),up=inC(seg(u,.82,1)),y0=-h*.56-(1-dr)*o.vh-up*o.vh;if(u>.3)flat(c);if(u>.3&&up<1){const g=c.createRadialGradient(0,-H*.2,W*.1,0,-H*.1,W*.8);g.addColorStop(0,'rgba(255,246,200,'+.3*op*(1-up)+')');g.addColorStop(1,'rgba(255,246,200,0)');c.fillStyle=g;c.fillRect(-W,-H*.7,W*2,H*1.3)}
  if(up>=1)return;for(const s of[-1,1]){const ww=w*lerp(1,.24,op),n=9;for(let i=0;i<n;i++){const x0=s*(w-ww*i/n),x1=s*(w-ww*(i+1)/n),wv=Math.sin(u*22+i)*h*.006,g=c.createLinearGradient(x0,0,x1,0);g.addColorStop(0,'#5d0614');g.addColorStop(.45,'#d3223c');g.addColorStop(.7,'#a8142b');g.addColorStop(1,'#4a0410');c.fillStyle=g;c.beginPath();c.moveTo(x0,y0);c.lineTo(x1+s*-.6,y0);c.lineTo(x1+s*-.6,y0+h+wv);c.quadraticCurveTo((x0+x1)/2,y0+h+wv+h*.03,x0,y0+h+wv);c.closePath();c.fill()}c.fillStyle='#f0c149';c.fillRect(Math.min(s*w,s*(w-ww)),y0+h*.965,ww,h*.018)}
  const n=9;for(let i=0;i<n;i++){const x=-w*1.04+i*w*2.08/n,d=w*2.08/n,g=c.createLinearGradient(0,y0-h*.05,0,y0+h*.13);g.addColorStop(0,'#7a0a1c');g.addColorStop(.6,'#c81e38');g.addColorStop(1,'#6b0817');c.fillStyle=g;c.beginPath();c.moveTo(x,y0-h*.05);c.lineTo(x+d,y0-h*.05);c.lineTo(x+d,y0+h*.05);c.quadraticCurveTo(x+d/2,y0+h*.18,x,y0+h*.05);c.closePath();c.fill();c.strokeStyle='#f0c149';c.lineWidth=h*.009;c.beginPath();c.moveTo(x+d,y0+h*.05);c.quadraticCurveTo(x+d/2,y0+h*.18,x,y0+h*.05);c.stroke()}}};
 X.blinds={n:'Flipping blinds',d:2.8,f(c,u,o){const n=13,F=[];if(u>.985)return flat(c);const R=deco(0);for(let i=0;i<n;i++){const k=o.m>0?i:n-1-i,q=ease(cl(u*1.9-k/n*.9)),a=(1-q)*PI,x0=(i/n-.5)*W,x1=((i+1)/n-.5)*W,cx=(x0+x1)/2,ap=seg(u,0,.12);for(let j=0;j<1;j++){const y0=-H/2,y1=H/2,f=(x,y)=>{const w=ry([x-cx,y,0],a);return[w[0]+cx,w[1],w[2]]};F.push({p:[f(x0,y0),f(x1,y0),f(x1,y1),f(x0,y1)],u:[uv(x0,y0),uv(x1,y0),uv(x1,y1),uv(x0,y1)],t:A,b:R,s:.8,a:ap*(q<.5?1:1)})}}paint(c,F)}};
 X.boing={n:'Drop and boing',d:2.6,f(c,u,o){const y=t=>-(1-bounce(cl(t/.72)))*(o.vh*.5+H*.9),sq=t=>{let s=0;for(const[a,k]of[[.262,.42],[.524,.2],[.654,.09]]){const d=(t-a)/.045;s+=k*Math.exp(-d*d)}return s+(t>.7?Math.sin((t-.7)*70)*.06*Math.exp(-(t-.7)*16):0)};o.front(u<.24);const g=o.c();for(let i=6;i>=0;i--){const t=u-i*.016;if(t<=0)continue;const s=sq(t),v=Math.abs(y(t)-y(t-.012));if(i&&v<H*.02)continue;g.save();g.translate(0,y(t)+H/2);g.scale(1+s*.7,1-s);g.globalAlpha=i?.13:1;g.drawImage(A,-W/2,-H,W,H);g.restore()}g.globalAlpha=1;
  const p=seg(u,.18,.36);if(p>0&&p<1){c.save();c.translate(0,-H*.05);c.strokeStyle='#fff36b';c.lineWidth=W*.02*(1-p);c.lineCap='round';for(let i=0;i<14;i++){const a=PI+i/13*PI,r=W*(.62+p*.35);c.beginPath();c.moveTo(Math.cos(a)*r,Math.sin(a)*r*.9);c.lineTo(Math.cos(a)*(r+W*.16),Math.sin(a)*(r+W*.16)*.9);c.stroke()}c.restore()}}};
 const keys=Object.keys(X);let bag=[];const pick=()=>{if(!bag.length){bag=keys.slice();for(let i=bag.length-1;i;i--){const j=Math.floor(Math.random()*(i+1));[bag[i],bag[j]]=[bag[j],bag[i]]}}return bag.pop()};
 /* back: canvas behind the couch, front: canvas over everything. cx,cy: middle of his place on screen */
 function draw(k,u,m,back,front,cx,cy,vw,vh,dpr){const B=back.getContext('2d'),R=front.getContext('2d');for(const g of[B,R]){g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.clearRect(0,0,g.canvas.width,g.canvas.height);g.setTransform(dpr,0,0,dpr,cx*dpr,cy*dpr);g.imageSmoothingQuality='high'}if(u<=0)return;if(u>=1||!X[k])return flat(B);let fr=false;X[k].f(B,u,{m,vw,vh,front:v=>{fr=v},c:()=>fr?R:B})}
 return{init,setSize,draw,pick,X,keys}})();
