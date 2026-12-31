import json,re
scr=open('/tmp/scr.js').read()
def patch(s,L):
    for a,b in L:
        assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
    return s
mixp=scr[scr.index("const mix="):scr.index("const say=")]
view=scr[scr.index("/* ---- drawing ---- */"):scr.index("/* ---- tracers, lasers, grenades ---- */")]
i=view.index("function token(u){"); j=view.index("const RCOL=")
view=view[:i]+r'''const PIC=PORTS.map(s=>{const i=new Image();i.src=s;i.onload=()=>B&&draw();return i}),UP={standing:1.05,crouched:.68,prone:.28},px=u=>u.ax==null?u.x:u.ax,py=u=>u.ay==null?u.y:u.ay;
/* players show their portrait, enemies the red marker */
function token(u){const r=Math.max(6,cam.z*(u.side==='p'?.42:.36)),down=u.hp<=0,[x,y0]=pr(px(u)+.5,py(u)+.5),up=iso()&&!down?cam.z*UP[u.stance]:0,y=y0-up,on=S.sel===u&&!S.watch,act=cur()===u&&!S.over,col=u.side==='p'?P:'#ef5a4f';
  if(down){g.save();g.translate(x,y0);if(iso())g.scale(1,.55);g.globalAlpha=.75;g.fillStyle=u.side==='p'?mix(P,'#0f1215',.55):'#5b221d';g.strokeStyle='#0b0e10';g.lineWidth=2;g.beginPath();g.arc(0,0,r*.95,0,7);g.fill();g.stroke();g.strokeStyle='#f2f4f5';g.lineWidth=Math.max(2,r*.2);g.beginPath();g.moveTo(-r*.38,-r*.38);g.lineTo(r*.38,r*.38);g.moveTo(r*.38,-r*.38);g.lineTo(-r*.38,r*.38);g.stroke();g.restore();return}
  g.globalAlpha=u.quit?.55:1;
  if(iso()){g.fillStyle=u.side==='p'?mix(P,'#0f1215',.35):'#8a2b25';g.beginPath();g.ellipse(x,y0,r*.8,r*.4,0,0,7);g.fill();g.beginPath();g.moveTo(x-r*.62,y0);g.quadraticCurveTo(x-r*.12,y0-up*.25,x-r*.14,y);g.lineTo(x+r*.14,y);g.quadraticCurveTo(x+r*.12,y0-up*.25,x+r*.62,y0);g.fill()}
  if(on||act){g.strokeStyle=on?'#fff':col;g.lineWidth=2.5;g.setLineDash(on?[]:[5,4]);g.beginPath();if(iso())g.ellipse(x,y0,r*1.2,r*.6,0,0,7);else g.arc(x,y,r+5,0,7);g.stroke();g.setLineDash([])}
  if(u.side==='p'){const im=PIC[U.indexOf(u)%PIC.length];g.save();g.beginPath();g.arc(x,y,r,0,7);g.fillStyle='#20262b';g.fill();if(im&&im.complete&&im.naturalWidth){g.clip();g.drawImage(im,x-r,y-r,2*r,2*r)}g.restore();g.beginPath();g.arc(x,y,r,0,7);g.strokeStyle=col;g.lineWidth=Math.max(2.5,r*.17);g.stroke()}
  else{const k=r*1.22;g.beginPath();g.moveTo(x,y-k);g.lineTo(x+k,y);g.lineTo(x,y+k);g.lineTo(x-k,y);g.closePath();g.fillStyle=col;g.strokeStyle='#1a0d0c';g.lineWidth=2;g.fill();g.stroke();if(cam.z>13){g.fillStyle='#14171a';g.font='700 '+Math.round(r*.82)+'px "Chakra Petch",Arial';g.textAlign='center';g.textBaseline='middle';g.fillText(u.ini,x,y+1)}}
  if(cam.z>18&&!u.quit){const w=r*1.5,f=u.hp/u.max,by=y-r*(u.side==='e'?1.22:1)-7;if(f<1){g.fillStyle='rgba(8,10,12,.8)';g.fillRect(x-w/2-1,by-1,w+2,5);g.fillStyle=f<.35?'#ff6b60':f<.7?'#f3c25b':'#7fd6a4';g.fillRect(x-w/2,by,w*f,3)}if(u.fresh&&now()-u.fresh<1500){g.fillStyle='#f3c25b';g.font='700 '+Math.round(r*1.3)+'px "Chakra Petch",Arial';g.textAlign='center';g.fillText('!',x,by-r*.7)}}
  g.globalAlpha=1}
'''+view[j:]
view+=r'''/* grass: a few blades at the back of the square, a few in front of whoever stands in it */
const H1=(x,y,i)=>{const s=Math.sin(x*127.1+y*311.7+i*74.7)*43758.5;return s-Math.floor(s)};
function tuft(x,y,t,front){const z=cam.z,h=t===2?.95:.34,n=z<18?2:t===2?5:4;g.strokeStyle=mix(t===2?'#5f7a43':'#4c6740',P,.12);g.globalAlpha=front?.82:.6;g.lineWidth=Math.max(1,z*.045);g.beginPath();for(let i=0;i<n;i++){const a=H1(x,y,i+(front?9:0)),b=H1(y,x,i+3),v=tv(x+.5,y+.5),q=[v[0]-.5+a,v[1]-.5+(front?.55+.45*b:.45*b)],w=ivt(...q),p=pr(...w),k=h*(.7+.5*b)*z*.8,s=(a-.5)*z*.28;g.moveTo(p[0],p[1]);g.quadraticCurveTo(p[0]+s*.2,p[1]-k*.6,p[0]+s,p[1]-k)}g.stroke();g.globalAlpha=1}
function flatGrass(x0,x1,y0,y1){for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){const t=BOARD.ground(B,x,y);if(!t)continue;poly(quad(x,y,1,1),mix(t===2?'#3d5230':'#2a3a28',P,.08));if(cam.z>14){g.strokeStyle=t===2?'#7d9a58':'#526b45';g.lineWidth=1.2;g.beginPath();for(let i=0;i<(t===2?6:3);i++){const p=pr(x+H1(x,y,i)*.8+.1,y+H1(y,x,i)*.6+.35);g.moveTo(...p);g.lineTo(p[0]+(H1(x,y,i+5)-.5)*cam.z*.2,p[1]-cam.z*(t===2?.3:.16))}g.stroke()}}}
'''
pshow=scr[scr.index("let raf=0;const scene="):scr.index("/* ---- panels ---- */")]
pshow=patch(pshow,[
("nv=nvDev(),over=()=>","nv=nvDev(),over2=()=>"),("lasers('ir');over();nvSet();","lasers('ir');over2();nvSet();"),("if(!nv)over()}}","if(!nv)over2()}}"),
("S.cone&&!S.busy)drawCone()","S.cone&&!S.busy)drawCone()"),
("  RCH.forEach(","  if(!iso())flatGrass(x0,x1,y0,y1);\n  RCH.forEach("),
("TV=T.filter(u=>u.hp>0).map(u=>tv(u.x+.5,u.y+.5));const it=[];","TV=T.filter(u=>u.hp>0).map(u=>tv(px(u)+.5,py(u)+.5));const it=[];if(B.gr)for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){const t=B.gr[y*B.w+x];if(!t)continue;const c=tv(x+.5,y+.5),d=c[0]+c[1];if(cam.z>13)it.push([d-.4,()=>tuft(x,y,t)],[d+.35,()=>tuft(x,y,t,1)]);else it.push([d-.5,()=>poly(quad(x,y,1,1),mix(t===2?'#4a6338':'#33472f',P,.1))])}"),
("const c=tv(u.x+.5,u.y+.5);it.push([c[0]+c[1]+.02,()=>token(u)])","const c=tv(px(u)+.5,py(u)+.5);it.push([c[0]+c[1]+(u.hp<=0?-.3:.02),()=>token(u)])"),
("T.filter(u=>u.hp>0&&u===S.sel).forEach(token)}","if(S.sel&&!S.watch&&S.sel.hp>0&&!BOARD.ground(B,S.sel.x,S.sel.y)&&T.includes(S.sel))token(S.sel)}"),
("RCH.has(h[1]*B.w+h[0])))return","RCH.has(h[1]*B.w+h[0])&&S.mode==='move'))return"),
("occ0(h[0],h[1],u)","!free0(h[0],h[1],u)"),
("if(S.busy||S.nade||S.cone||!t","if(S.busy||S.watch||S.nade||S.cone||S.mode!=='move'||!t"),
("if(e.side!==t.side&&e.hp>0&&shown(e))shotLine(e,t,BOARD.look(B,e,t))","if(e.side!==t.side&&e.hp>0&&!e.quit&&e.g&&shown(e))shotLine(e,t,BOARD.look(B,e,t))"),
])
fx=scr[scr.index("/* ---- tracers, lasers, grenades ---- */"):scr.index("/* ---- night vision")]
i=fx.index("async function lob(h){")
fx=fx[:i]+r'''async function lob(u,k,h){const N=NADE[k],rk=k==='rocket';u.nades[k]--;u.act--;u.shot=u.shot||rk;S.contact=true;const d=Math.hypot(h[0]-u.x,h[1]-u.y),du=rk?60+d*14:350+d*32,foe=u.side==='p'?'e':'p';if(S.watch)follow([u,{x:h[0],y:h[1]}]);if(shown(u)||S.view==='dm'){say(u.name+(rk?' fires an HE rocket.':' throws '+(k==='conc'?'a ':'an ')+N.name+'.'))}voice(u,'throw',.95,true);if(!rk&&BUF.pin)play('pin',u.x+.5,u.y+.5,0,.5);if(rk)play('rl_'+(hp&&hp.ins?'in':'out'),u.x+.5,u.y+.5,0,1);await new Promise(r=>setTimeout(r,rk?60:420));
  FX.push({k:'arc',t0:now(),du,a:[u.x+.5,u.y+.5,gunZ(u)],b:[h[0]+.5,h[1]+.5,.1],h:rk?.1:.8+d*.1,rk});run();const w=live(foe).sort((a,b)=>Math.hypot(a.x-h[0],a.y-h[1])-Math.hypot(b.x-h[0],b.y-h[1]))[0];if(w&&!rk)later(()=>voice(w,'react',.95,true),du);await new Promise(r=>setTimeout(r,du));if(!rk&&BUF.plonk)play('plonk',h[0]+.5,h[1]+.5,0,.6);await new Promise(r=>setTimeout(r,rk?0:650));burst(k,h[0]+.5,h[1]+.5);
  for(const t of U.filter(t=>t.hp>0&&!t.gone)){const c=caught(k,h[0],h[1],t);if(!c)continue;let r=0;for(let i=0;i<N.n;i++)r+=1+Math.floor(Math.random()*N.d);let dm=Math.floor(r*c.f);if(u.side==='e'&&t.side==='p'&&dm>=t.hp&&DM.down!=='let'&&!(S.watch&&DM.down==='ask')){dm=Math.max(0,t.hp-1);say('The blast would have put '+t.name+' down. He is left standing.',1)}hurt(t,dm,u);if(shown(t)){txt(t,dm?'-'+dm:'Safe',dm?'#ff8f86':'#7fd6a4');say(c.f?t.name+(t.hp<=0?' goes down.':' is hit by the '+(k==='frag'?'shrapnel.':'blast.')):c.why+' before it reaches '+t.name+'.')}}vis();ui();await wait(rk?1200:900)}
async function throwAt(h){const u=S.sel,k=S.nade,N=NADE[k],o=B.at(...h);if(S.busy||!u||u.act<1||!(u.nades[k]>0))return;if(!B.in(...h)||Math.hypot(h[0]-u.x,h[1]-u.y)>N.rng||o&&!o.pass||!open(u,...h)){hint('That square is out of reach, or something is in the way.');return}S.nade=null;S.mode='move';S.busy=true;S.hov=null;$('#tip').hidden=true;ui();await lob(u,k,h);S.busy=false;over();ui()}
'''
i=fx.index("function aimed(){"); j=fx.index("/* throwing:")
fx=fx[:i]+"function aimed(){U.forEach(u=>{if(!u.laser)return;const foes=U.filter(e=>e.side!==u.side&&e.hp>0&&!e.gone&&!e.quit),a=foes.find(e=>e.id===u.aim);if(a&&BOARD.look(B,u,a).expo!=='unseen')return;const n=foes.sort((a,b)=>BOARD.dist(a,u)-BOARD.dist(b,u)).slice(0,4).find(e=>BOARD.look(B,u,e).expo!=='unseen');u.aim=n?n.id:null})}\n"+fx[j:]
fx=patch(fx,[
("  else if(f.k==='arc')","  else if(f.k==='txt'){const e=1-Math.pow(1-t,3),p=pr(f.x,f.y,iso()?1.5+e*.7+f.o*.45:0);g.globalAlpha=t>.65?(1-t)/.35:1;g.font='700 '+Math.max(14,Math.round(cam.z*.42))+'px \"Chakra Petch\",Arial';g.textAlign='center';g.textBaseline='middle';g.lineWidth=4;g.lineJoin='round';g.strokeStyle='rgba(8,10,12,.9)';const y=p[1]-(iso()?0:cam.z*(.6+e*.4+f.o*.4));g.strokeText(f.s,p[0],y);g.fillStyle=f.c;g.fillText(f.s,p[0],y);g.globalAlpha=1}\n  else if(f.k==='arc')"),
("u.hp<=0||!shown(u)||(u.laser==='ir')","u.hp<=0||u.quit||!u.g||!shown(u)||(u.laser==='ir')"),
("a=[u.x+.5+(L.lean?L.lean[0]:0),u.y+.5+(L.lean?L.lean[1]:0),gunZ(u)];let b=[t.x+.5,t.y+.5,","a=[px(u)+.5+(L.lean?L.lean[0]:0),py(u)+.5+(L.lean?L.lean[1]:0),gunZ(u)];let b=[px(t)+.5,py(t)+.5,"),
("const T=now();show(T);if(FX.length","const T=now();show(T);if(FX.length"),
])
cone=scr[scr.index("function drawCone(){"):scr.index("/* one burst, round by round.")]
cone=patch(cone,[("const u=S.sel;if(!u||S.busy||S.cone||S.nade)return;","const u=S.sel;if(!u||!u.g||S.busy||S.watch||S.cone||S.nade)return;")])
i0=scr.index("/* ---- night vision"); nv=scr[i0:scr.index("/* ---- sound: the board")]
masks=nv[nv.index("const NV_MASKS"):nv.index("const NV_LOOK")]; nv=nv.replace(masks,'')
nv=patch(nv,[("const nvTick=","const nvTherm=u=>!!(u&&u.nvOn&&NV_LOOK[u.nv]&&(NV_LOOK[u.nv].thermal||/ecoti|envgb/.test(u.nv)));\nconst nvTick="),("p=pr(u.x+.5,u.y+.5,iso()?s*.55:0)","p=pr(px(u)+.5,py(u)+.5,iso()?s*.55:0)")])
snd=scr[scr.index("/* ---- sound: the board"):scr.index("/* ---- choosing targets.")]
k=snd.index("const CLIPS="); k2=snd.index("\nconst PRE="); snd=snd[:k]+snd[k2+1:]
snd=snd[:snd.index("const GS={")]
a=snd.index("function play(k,x,y,delay,vol){"); 
snd=snd[:a]+"const play=(k,x,y,d,v)=>playBuf(BUF[k],x,y,d,v);\nfunction playBuf(b,x,y,delay,vol){if(!SN.on||!BUS||!b)return;const h=hearFrom(x,y);const t="+snd[a:].split("if(!b)return;const t=",1+0)[1].rstrip() if False else snd[:a]+snd[a:].replace("function play(k,x,y,delay,vol){if(!SN.on||!BUS)return;const h=hearFrom(x,y),b=BUF[k];if(!b)return;","const play=(k,x,y,d,v)=>playBuf(BUF[k],x,y,d,v);\nfunction playBuf(b,x,y,delay,vol){if(!SN.on||!BUS||!b)return;const h=hearFrom(x,y);").replace("s.start(t)}","s.start(t);return s}")
snd=patch(snd,[("SN={on:false,vol:.6}","SN={on:false,vol:.7}")])
clips=json.load(open('/tmp/clips.json')); R=json.load(open('/tmp/snd.json'))
import zipfile,base64
root='/home/claude/tirium-game-system/'; A=json.load(open(root+'assets.json')); wh={f['p']:p['path'] for p in A['packs'] for f in p['files']}
for n,key in {'pin':'gpin1','plonk':'gplonk','rattle':'mag_rattle_1','pouch':'mag_pouch_1'}.items(): clips[n]=base64.b64encode(zipfile.ZipFile(root+wh[R[key]]).read(R[key])).decode()
fac=json.load(open('/home/claude/brain/fac.json')); fac=[f for f in fac if f['typeset']!='civ' and f['group']!='Civilians']
open('view.js','w').write("/* ===== VIEW: drawing the board ===== */\n"+mixp+view+pshow)
open('fx.js','w').write("/* ===== EFFECTS ===== */\n"+fx+cone)
open('nv.js','w').write(nv); open('snd.js','w').write(snd+open('snd2.js').read())
open('data.js','w').write("/* factions from the squad generator, night vision masks from the sheet, portraits from the operator library, gun sounds from the Dashboard */\nconst PORTS="+open('ports.json').read()+";\n"+masks+"\nconst CLIPS="+json.dumps(clips)+";\nconst FACS="+json.dumps(fac,ensure_ascii=False,separators=(',',':'))+";\n")
print({k:len(open(k).read())//1024 for k in ['view.js','fx.js','nv.js','snd.js','data.js']},len(fac))
