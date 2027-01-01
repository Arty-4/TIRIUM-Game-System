# a grenade goes exactly where the mouse is, also when somebody's token stands in front of that square. usage: combat_aim.py <page/dm.html>
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server']); g=b.new_page(viewport={'width':1440,'height':820}); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.route(lambda u:u.startswith('http'),lambda r:r.abort()); g.goto('file://'+sys.argv[1],wait_until='domcontentloaded',timeout=120000); g.wait_for_timeout(2500); g.keyboard.press('x'); g.wait_for_timeout(1500); g.evaluate("WK.open('board')"); g.wait_for_timeout(5000)
    H=[f for f in g.frames if f.url.startswith('blob:')][-1]
    H.evaluate("()=>{S.lay='office';S.seed=7;S.en=4;newFight();$('#play').click()}"); g.wait_for_timeout(5500); H.evaluate("()=>INI.click('go')"); g.wait_for_timeout(1500)
    for rot in(0,1):
        if rot: H.evaluate("()=>turnView(1)"); g.wait_for_timeout(800)
        print('view',rot,H.evaluate("""async()=>{const u=U.find(isPl);S.view='player';S.now=u;S.sel=u;S.busy=false;u.act=2;const it=PL.items(u).find(x=>x.k==='s')||PL.items(u)[0];it.k='s';it.name='M67 Frag Grenade';it.n=9;const k='it:'+it.id,r=cv.getBoundingClientRect(),ev=(t,p)=>cv.dispatchEvent(new PointerEvent(t,{pointerId:1,pointerType:'mouse',clientX:r.left+p[0],clientY:r.top+p[1],button:0,buttons:t==='pointerdown'?1:0,bubbles:true,cancelable:true}));
          const cnt={hover:0,wrong:0,snapBefore:0,thrown:0,wrongSpot:0},bad=[];const l0=lob;let hit=null;lob=async(a,b,h)=>{hit=h};
          /* every square round every person on the screen */
          for(const m of U.filter(m=>m.hp>0&&shown(m)))for(let j=-2;j<=2;j++)for(let i=-2;i<=2;i++){const X=m.x+i,Y=m.y+j;if(!B.in(X,Y)||lv(Y)!==lv(m.y))continue;S.nade=k;S.mode='nade';ASK.off();const q=pr(X+.5,Y+.5,0);if(q[0]<5||q[1]<5||q[0]>r.width-5||q[1]>r.height-5)continue;ev('pointermove',q);cnt.hover++;if(!S.hov||S.hov[0]!==X||S.hov[1]!==Y){cnt.wrong++;bad.push([X,Y,S.hov])}S.nade=null;const c=cellAt(...q);if(c[0]!==X||c[1]!==Y)cnt.snapBefore++;S.nade=k;
            const N=ND(u,k),o=B.at(X,Y);if(cnt.thrown<12&&BOARD.dist(u,{x:X,y:Y})<=N.rng&&!(o&&!o.pass)&&open(u,X,Y)&&(X!==u.x||Y!==u.y)){hit=null;u.act=2;ev('pointerdown',q);ev('pointerup',q);await new Promise(z=>setTimeout(z,60));const y=document.querySelector('[data-ask=y]');if(ASK.on&&y)y.click();await new Promise(z=>setTimeout(z,80));cnt.thrown++;if(!hit||hit[0]!==X||hit[1]!==Y){cnt.wrongSpot++;bad.push(['click',X,Y,hit])}S.busy=false}}
          lob=l0;S.nade=null;return JSON.stringify([cnt,bad.slice(0,6)])}"""))
    print('errors',er)
