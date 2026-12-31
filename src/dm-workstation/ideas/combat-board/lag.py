import sys
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
for d in sys.argv[2].split(','):
    g=b.new_page(viewport={'width':1400,'height':850}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:300])); g.goto(f'file:///home/claude/{d}/index.html'); g.wait_for_timeout(900)
    c=g.context.new_cdp_session(g); c.send('Emulation.setCPUThrottlingRate',{'rate':float(sys.argv[3])})
    r=g.evaluate("""async k=>{const W=ms=>new Promise(r=>setTimeout(r,ms));$('#setup').hidden=true;S.lay=k;const P=BOARD.GEN.PLACE[k];if(P){S.site=Object.assign({},P);S.floors=P.fl||1}S.seed=8;S.fac='ru';newFight();fit();const D=[];let last=0,on=true;const f=t=>{if(last)D.push(t-last);last=t;if(on)requestAnimationFrame(f)};requestAnimationFrame(f);const run=async(n,fn,ms)=>{D.length=0;await fn();await W(ms);const s=D.slice().sort((a,b)=>a-b);return n+': '+(1000/(D.reduce((a,b)=>a+b,0)/D.length)).toFixed(0)+' fps, slowest 5% of frames over '+Math.round(s[Math.floor(s.length*.95)])+' ms'};const o=[];
    o.push(await run('dragging the map',async()=>{for(let i=0;i<40;i++){cam.whole=0;cam.x+=Math.sin(i/6)*14;cam.y+=Math.cos(i/6)*9;draw();await new Promise(r=>requestAnimationFrame(r))}},0));
    o.push(await run('watching a gunfight',async()=>{watch(true)},14000));on=false;return o.join(' | ')+(window.GFX?' | quality '+GFX.q()+' '+JSON.stringify(GFX.stat):'')}""",sys.argv[1]); print(d,sys.argv[1],r,er[:1]); g.close()
b.close()
