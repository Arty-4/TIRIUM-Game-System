import sys
from playwright.sync_api import sync_playwright
# sharp.py place dirs throttle dpr mode
k,ds,th,dp,mode=sys.argv[1:6]
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
for d in ds.split(','):
    x=b.new_context(viewport={'width':1400,'height':850},device_scale_factor=float(dp)); g=x.new_page(); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:300])); g.goto(f'file:///home/claude/{d}/index.html'); g.wait_for_timeout(900)
    x.new_cdp_session(g).send('Emulation.setCPUThrottlingRate',{'rate':float(th)})
    print(d,k,'x'+th,'dpr',dp,mode,g.evaluate("""async([k,mode])=>{const W=ms=>new Promise(r=>setTimeout(r,ms));$('#setup').hidden=true;S.lay=k;const P=BOARD.GEN.PLACE[k];if(P){S.site=Object.assign({},P);S.floors=P.fl||1}S.seed=8;S.fac='ru';S.en=0;newFight();fit();GFX.setMode(mode);
let sp=0,sn=0,pp=0,pn=0,dr=0,q=0,low=0,fr=0;const s0=show;show=T=>{const a=performance.now();s0(T);sp+=performance.now()-a;sn++};const p0=paintAll;paintAll=R=>{const a=performance.now();p0(R);if(R){pp+=performance.now()-a;pn++}};
const D=[];let last=0,on=true;const f=t=>{if(last)D.push(t-last);last=t;fr++;if(GFX.dpr()<devicePixelRatio)low++;if(on)requestAnimationFrame(f)};requestAnimationFrame(f);const run=async(n,fn,ms)=>{D.length=0;sp=sn=pp=pn=0;const w0=Object.assign({},GFX.stat);await fn();await W(ms);const s=D.slice().sort((a,b)=>a-b);return n+': '+(1000/(D.reduce((a,b)=>a+b,0)/D.length)).toFixed(0)+' fps, median '+Math.round(s[s.length>>1])+' ms, 5% over '+Math.round(s[Math.floor(s.length*.95)])+' | show '+(sp/sn).toFixed(1)+' ms, part '+(pp/Math.max(1,pn)).toFixed(1)+' ms x'+pn+', whole '+GFX.cost.toFixed(0)+' ms x'+(GFX.stat.full-w0.full)};const o=[];
o.push(await run('  dragging',async()=>{for(let i=0;i<70;i++){cam.whole=0;cam.x+=Math.sin(i/6)*14;cam.y+=Math.cos(i/6)*9;draw();await new Promise(r=>requestAnimationFrame(r))}},0));
o.push(await run('  gunfight',async()=>{watch(true)},14000));on=false;return '\\n'+o.join('\\n')+'\\n  frames below full sharpness '+Math.round(100*low/fr)+'%, canvas '+scene.width+'x'+scene.height}""",[k,mode]),er[:1]); x.close()
b.close()
