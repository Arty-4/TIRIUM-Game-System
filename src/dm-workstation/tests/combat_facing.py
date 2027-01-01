# the arrow at the base of every player token points where they aim, watch or went. usage: combat_facing.py <page/dm.html>
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server']); g=b.new_page(viewport={'width':1440,'height':820}); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.route(lambda u:u.startswith('http'),lambda r:r.abort()); g.goto('file://'+sys.argv[1],wait_until='domcontentloaded',timeout=120000); g.wait_for_timeout(2500); g.keyboard.press('x'); g.wait_for_timeout(1500); g.evaluate("WK.open('board')"); g.wait_for_timeout(5000)
    H=[f for f in g.frames if f.url.startswith('blob:')][-1]
    H.evaluate("()=>{S.lay='office';S.seed=7;S.en=4;newFight();$('#play').click()}"); g.wait_for_timeout(5500); H.evaluate("()=>INI.click('go')"); g.wait_for_timeout(1500)
    print(H.evaluate("""()=>{const P=U.filter(u=>u.side==='p'),dg=u=>Math.round(FACE.at(u)*180/Math.PI),o={};S.view='dm';S.busy=true;U.forEach(u=>{u.aim=null;u.zone=null;if(u.side==='p')u.laser=''});
      const c=[P[0].x,P[0].y];o.people=P.length;const e=U.find(x=>x.side==='e');P[0].aim=e.id;o.aim=[dg(P[0]),Math.round(Math.atan2(e.y-P[0].y,e.x-P[0].x)*180/Math.PI)];
      if(P[1]){P[1].zone={to:[P[1].x+.5+6,ry(P[1].y)+.5],w:.9};o.watchEast=dg(P[1])}if(P[2]){P[2].zone={to:[P[2].x+.5,ry(P[2].y)+.5+6],w:.9};o.watchSouth=dg(P[2])}
      if(P[3]){dg(P[3]);P[3].x-=1;o.wentWest=dg(P[3]);P[3].x+=1;dg(P[3])}const k0=FACE.key(P[0]);P[0].aim=null;o.keepsIt=FACE.key(P[0])===k0;P[0].aim=e.id;aimed();ui();cam.z=44;const q=P[0];center&&0;if(typeof camTo==='function')camTo(q.x,q.y);return JSON.stringify(o)}"""))
    H.evaluate("()=>{fit(true)}"); g.wait_for_timeout(900)
    for n in(1,2):
        H.evaluate("()=>{const u=U.find(u=>u.side==='p'),r=cv.getBoundingClientRect(),q=pr(u.x+.5,u.y+.5);for(let i=0;i<5;i++){const q=pr(u.x+.5,u.y+.5);cv.dispatchEvent(new WheelEvent('wheel',{deltaY:-120,clientX:r.left+q[0],clientY:r.top+q[1],bubbles:true,cancelable:true}))}ui()}"); g.wait_for_timeout(1500); g.screenshot(path='/tmp/face%d.png'%n)
    H.evaluate("()=>{S.look='plan';fit();ui()}"); g.wait_for_timeout(1500); g.screenshot(path='/tmp/face3.png'); print('errors',er)
