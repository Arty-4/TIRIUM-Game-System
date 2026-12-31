/* ---- night vision: the sheet's own devices, phosphor colors and tube housings ---- */
const NV_LOOK = {
    nvg_mono: { ph: 'green', mask: 'mono', grain: 1 },
    nvg_pvs18: { ph: 'green', mask: 'mono', grain: 1 },
    nvg_pvs7: { ph: 'green', mask: 'bino', grain: 1 },
    nvg_anvis9: { ph: 'green', mask: 'bino', grain: 1 },
    nvg_wp: { ph: 'white', mask: 'bino', grain: 1 },
    nvg_pvs15: { ph: 'white', mask: 'bino', grain: 1 },
    nvg_pvs31a: { ph: 'white', mask: 'bino', grain: 1 },
    nvg_echo: { ph: 'white', mask: 'bino', grain: .6 },
    nvg_quad: { ph: 'white', mask: 'quad', grain: 1 },
    nvg_ecoti: { ph: 'green', mask: 'fus', grain: .8 },
    nvg_envgb: { ph: 'green', mask: 'bino', grain: .8 },
    thermal_goggles: { ph: 'thermal', mask: 'sq', grain: .4, thermal: true },
    thermal_ptq136: { ph: 'thermal', mask: 'sq', grain: .4, thermal: true }
};
const NV_PH = { // c = colour gain, g = grain tint; slope/icpt = contrast curve, exp = gamma
    green: { c: [.6, 1, .38], g: [170, 255, 90], gain: 1.05, lift: 0, exp: .88, amp: 1.0 },
    white: { c: [.76, 1, .94], g: [170, 245, 225], gain: 1.02, lift: 0, exp: .88, amp: 1.0 },
    thermal: { c: [1, 1, 1], g: [225, 225, 225], gain: 1.1, lift: -.02, exp: 1.05, amp: 1.2 }
};

const NVN={'':'No night vision',nvg_mono:'AN/PVS-14 (one tube, green)',nvg_pvs7:'AN/PVS-7D (goggles, green)',nvg_wp:'PVS-31 class (two tubes, white)',nvg_quad:'GPNVG-18 (four tubes, white)',nvg_ecoti:'NVG + ECOTI (thermal fusion)',nvg_envgb:'ENVG-B (fusion)',thermal_goggles:'T-7 thermal goggles'};
const nvc=$('#nvc'),nx=nvc.getContext('2d');let nvKey='',nvFr=null,nvI=0;
const nvDev=()=>S.view==='player'&&$('#setup').hidden&&S.sel&&S.sel.side==='p'&&S.sel.nvOn&&NV_LOOK[S.sel.nv]?S.sel.nv:null;
{const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('width','0');svg.setAttribute('height','0');svg.style.position='absolute';svg.innerHTML=Object.keys(NV_PH).map(k=>{const p=NV_PH[k],L=[.3,.59,.11],row=c=>L.map(l=>(l*p.gain*c).toFixed(3)).join(' ')+' 0 '+(p.lift*c).toFixed(3);return`<filter id="nvf-${k}" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="${row(p.c[0])} ${row(p.c[1])} ${row(p.c[2])} 0 0 0 1 0"/><feComponentTransfer>${['R','G','B'].map(c=>`<feFunc${c} type="gamma" amplitude="${p.amp}" exponent="${p.exp}" offset="0"/>`).join('')}</feComponentTransfer></filter>`}).join('');document.body.append(svg)}
function nvFrames(rgb,amt){return Array.from({length:4},()=>{const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d'),im=x.createImageData(256,256),d=im.data;for(let i=0;i<d.length;i+=4){d[i]=rgb[0];d[i+1]=rgb[1];d[i+2]=rgb[2];d[i+3]=Math.pow(Math.random(),1.6)*255*amt}x.putImageData(im,0,0);return'url('+c.toDataURL()+')'})}
/* the tubes always fit the board, so all four of the quads show */
function nvBox(){const m=NV_MASKS[NV_LOOK[nvDev()].mask],W=wrap.clientWidth,H=cv.clientHeight,ar=m[1]/m[2],h=Math.min(H,W/ar)*1.02;return[(W-h*ar)/2,(H-h)/2,h*ar,h]}
function nvSet(){const id=nvDev(),R=$('#nv');wrap.classList.toggle('nv',!!id);if(!id){nvKey='';return}const lk=NV_LOOK[id],b=nvBox();Object.assign(R.style,{left:b[0]+'px',top:b[1]+'px',width:b[2]+'px',height:b[3]+'px'});$('#nvbloom').style.opacity=S.light==='day'&&!lk.thermal?1:0;$('#nvbloom').style.background=`radial-gradient(ellipse at center,rgba(${lk.ph==='green'?'200,255,140':'200,255,240'},.34) 0%,rgba(${lk.ph==='green'?'200,255,140':'200,255,240'},.2) 100%)`;$('#nvgrain').style.opacity=S.light==='day'?.08:.1+.1*lk.grain;if(nvKey===id)return;nvKey=id;const m=NV_MASKS[lk.mask];document.querySelectorAll('#nv .lens').forEach(e=>{e.style.webkitMaskImage=e.style.maskImage=`url("${m[3]}")`});$('#nvhouse').style.backgroundImage=`url("${m[0]}")`;nvc.style.filter=`url(#nvf-${lk.ph})`;nvFr=nvFrames(NV_PH[lk.ph].g,lk.grain);nvTick()}
const nvTherm=u=>!!(u&&u.nvOn&&NV_LOOK[u.nv]&&(NV_LOOK[u.nv].thermal||/ecoti|envgb/.test(u.nv)));
const nvTick=()=>{if(!nvKey||NET.hid)return;nvI=(nvI+1)%4;const e=$('#nvgrain');e.style.backgroundImage=nvFr[nvI];e.style.backgroundPosition=(Math.random()*256|0)+'px '+(Math.random()*256|0)+'px'};if(!calm)setInterval(nvTick,80);
/* what the tubes see: the board amplified, IR beams, and heat for thermals */
function nvPaint(){const id=nvDev();if(!id)return;const lk=NV_LOOK[id],b=nvBox(),dpr=GFX.dpr();const w=Math.round(b[2]*dpr),h=Math.round(b[3]*dpr);if(nvc.width!==w||nvc.height!==h){nvc.width=w;nvc.height=h}nx.setTransform(1,0,0,1,0,0);nx.fillStyle='#000';nx.fillRect(0,0,w,h);nx.drawImage(cv,-b[0]*dpr,-b[1]*dpr);if(!lk.thermal){nx.globalCompositeOperation='lighter';nx.globalAlpha=.42;nx.drawImage(cv,-b[0]*dpr,-b[1]*dpr);nx.globalAlpha=1;nx.globalCompositeOperation='source-over'}else{nx.fillStyle='rgba(0,0,0,.35)';nx.fillRect(0,0,w,h)}
  const g0=g;g=nx;nx.setTransform(dpr,0,0,dpr,-b[0]*dpr,-b[1]*dpr);if(!lk.thermal)lasers('ir');if(lk.thermal||lk.mask==='fus'||id==='nvg_envgb')U.filter(shown).forEach(u=>{const s=u.hp<=0?0:({standing:1.05,crouched:.68,prone:.28})[u.stance],p=pr(px(u)+.5,py(u)+.5,iso()?s*.55:0),r=cam.z*.62,G=nx.createRadialGradient(...p,0,...p,r);const a=u.hp<=0?.45:lk.thermal?1:.6;G.addColorStop(0,`rgba(255,255,255,${a})`);G.addColorStop(.6,`rgba(255,255,255,${a*.75})`);G.addColorStop(1,'rgba(255,255,255,0)');nx.fillStyle=G;nx.fillRect(p[0]-r,p[1]-r*1.3,2*r,2.6*r)});g=g0}

