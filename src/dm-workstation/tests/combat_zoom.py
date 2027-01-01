# zooming while the picture quality changes: the map never shows up in a wrong size. usage: combat_zoom.py <page/dm.html> <output name> [times slower]
import sys,base64,json
from playwright.sync_api import sync_playwright
page=sys.argv[1]; out=sys.argv[2]; thr=float(sys.argv[3]) if len(sys.argv)>3 else 6; eng=sys.argv[4] if len(sys.argv)>4 else 'chrome'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server']) if eng=='chrome' else p.webkit.launch()
    c=b.new_context(viewport={'width':1440,'height':820},device_scale_factor=2); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.route(lambda u:u.startswith('http'),lambda r:r.abort()); g.goto('file://'+page,wait_until='domcontentloaded',timeout=120000); g.wait_for_timeout(2500); g.keyboard.press('x'); g.wait_for_timeout(1500); g.evaluate("WK.open('board')"); g.wait_for_timeout(5000)
    H=[f for f in g.frames if f.url.startswith('blob:')][-1]; H.evaluate("()=>{S.lay='office';S.seed=7;S.en=4;newFight();$('#play').click()}"); g.wait_for_timeout(5500); H.evaluate("()=>INI.click('go')"); g.wait_for_timeout(6000)
    if eng=='chrome': cd=c.new_cdp_session(g); cd.send('Emulation.setCPUThrottlingRate',{'rate':thr})
    R=H.evaluate("""async()=>{window.ZL=[];const P0=GFX.put;const el=cv,r=el.getBoundingClientRect(),fr=[];const T0=performance.now();let run=true;
      const tl=()=>{if(!run)return;const t=document.createElement('canvas');t.width=360;t.height=Math.round(360*cv.height/cv.width);t.getContext('2d').drawImage(cv,0,0,t.width,t.height);const u=S.sel,q=pr(u.x+.5,u.y+.5);fr.push({t:Math.round(performance.now()-T0),z:+cam.z.toFixed(1),ex:ext().map((v,i)=>v/(i%2?cv.clientHeight:cv.clientWidth)),d:GFX.dpr(),q:GFX.q(),cw:cv.width,css:cv.clientWidth,u:[q[0]/cv.clientWidth,q[1]/cv.clientHeight],im:t.toDataURL('image/jpeg',.7)});requestAnimationFrame(tl)};requestAnimationFrame(tl);
      const wh=async(dy,n)=>{for(let i=0;i<n;i++){el.dispatchEvent(new WheelEvent('wheel',{deltaY:dy,clientX:r.left+r.width*.5,clientY:r.top+r.height*.5,bubbles:true,cancelable:true}));await new Promise(k=>setTimeout(k,16))}};
      const nap=ms=>new Promise(k=>setTimeout(k,ms));fit(true);await nap(900);for(const q of[2,3,1,0,2,1]){GFX._set(q);await nap(700);await wh(12,14);await nap(500);await wh(-12,14);await nap(500)}run=false;return fr}""")
    json.dump([{k:v for k,v in f.items() if k!='im'} for f in R],open(out+'.json','w')); print(len(R),'frames',sorted({(f['d'],f['cw'],f['css']) for f in R}),er)
    from PIL import Image; import io,numpy as np
    bad=[]
    for n,f in enumerate(R):
        a=np.asarray(Image.open(io.BytesIO(base64.b64decode(f['im'].split(',')[1]))).convert('RGB')).astype(int); m=(a.max(2)>70); ys,xs=np.where(m); h,w=m.shape
        if not len(xs): bad.append((n,f['t'],'empty')); continue
        f['bb']=[xs.min()/w,ys.min()/h,xs.max()/w,ys.max()/h]; e=f['ex']; f['r']=(f['bb'][2]-f['bb'][0])/(e[2]-e[0]); f['rh']=(f['bb'][3]-f['bb'][1])/(e[3]-e[1])
    md=np.median([f['r'] for f in R if 'r' in f]); mh=np.median([f['rh'] for f in R if 'rh' in f]); print('median',md,mh)
    for n,f in enumerate(R):
        if 'r' in f and (abs(f['r']/md-1)>.08 or abs(f['rh']/mh-1)>.12): bad.append((n,f['t'],f['z'],f['q'],round(f['r']/md,2),round(f['rh']/mh,2)))
    print('wrong size',len(bad),bad[:25])
    sel=([b[0] for b in bad[::max(1,len(bad)//12)]][:12] or [0,10,20]); ims=[Image.open(io.BytesIO(base64.b64decode(R[n]['im'].split(',')[1]))).convert('RGB') for n in sel]; w,h=ims[0].size; sh=Image.new('RGB',(w*4,h*3))
    for n,i in enumerate(ims): sh.paste(i,((n%4)*w,(n//4)*h))
    sh.save(out+'.jpg')
