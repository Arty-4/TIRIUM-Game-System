# a player's grenade may leave the hand up to 2 SP beside them, round door frames and corners. Never through a wall, never for enemies or launchers. usage: combat_throw.py <page/dm.html>
import sys
from playwright.sync_api import sync_playwright
bad=0
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server']); g=b.new_page(viewport={'width':1440,'height':820}); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.route(lambda u:u.startswith('http'),lambda r:r.abort()); g.goto('file://'+sys.argv[1],wait_until='domcontentloaded',timeout=120000); g.wait_for_timeout(2500); g.keyboard.press('x'); g.wait_for_timeout(1500); g.evaluate("WK.open('board')"); g.wait_for_timeout(5000)
    H=[f for f in g.frames if f.url.startswith('blob:')][-1]
    H.evaluate("()=>{S.lay='office';S.seed=7;S.en=4;newFight();$('#play').click()}"); g.wait_for_timeout(5500); H.evaluate("()=>INI.click('go')"); g.wait_for_timeout(1500)
    r=H.evaluate("""()=>{const u=U.find(isPl),e=U.find(x=>x.side==='e'),N={k:'frag',rng:14};S.view='player';S.now=u;S.sel=u;S.busy=false;const o=[u.x,u.y],c={places:0,before:0,after:0,far:0,wall:0,launcher:0,ms:0};let ex=null;
      for(let y=0;y<BH();y+=3)for(let x=0;x<B.w;x+=3){if(B.at(x,y)||isVoid(x,y))continue;u.x=x;u.y=y;c.places++;const t=performance.now();
        for(let Y=0;Y<BH();Y+=2)for(let X=0;X<B.w;X+=2){if(B.at(X,Y)||Math.hypot(X-x,Y-y)>14)continue;const a=open(u,X,Y),h=handAt(u,X,Y,N);if(a)c.before++;if(!h)continue;c.after++;const r=Math.hypot(h[0]-x-.5,h[1]-y-.5);if(r>2.01)c.far++;if(!a){if(BOARD.ray(B,x+.5,y+.5,...h,1).some(q=>q.o.tall))c.wall++;if(BOARD.ray(B,...h,X+.5,Y+.5).some(q=>q.o.tall&&q.o.mat))c.wall++;if(handAt(u,X,Y,{k:'rocket'}))c.launcher++;const q=Math.hypot(X-x,Y-y);if(q>6&&(!ex||r<ex[4]))ex=[x,y,X,Y,r]}}
        c.ms=Math.max(c.ms,performance.now()-t)}
      /* an enemy does not get it */const s=[e.x,e.y];e.x=ex[0];e.y=ex[1];c.enemy=!!handAt(e,ex[2],ex[3],N);e.x=s[0];e.y=s[1];u.x=ex[0];u.y=ex[1];vis();ui();return[c,ex]}""")
    print(r); c,ex=r
    for k,v in(('far',0),('wall',0),('launcher',0),('enemy',False)):
        if c[k]!=v: bad=1; print('WRONG',k)
    if c['after']<=c['before']: bad=1; print('WRONG no gain')
    q=H.evaluate("""([x,y,X,Y])=>{const u=S.sel;u.act=2;const it=PL.items(u).find(x=>x.k==='s')||PL.items(u)[0];it.k='s';it.name='M67 Frag Grenade';it.n=9;PL.close();S.nade='it:'+it.id;S.mode='nade';S.hov=[X,Y];cam.z=34;try{center()}catch(e){}draw();return ND(u,S.nade).rng}""",ex); g.wait_for_timeout(700); g.screenshot(path='/tmp/throw.png')
    f=H.evaluate("""async([x,y,X,Y])=>{const u=S.sel,n=GLASS.shot;let arc=null;GLASS.shot=(q,z,w)=>{if(!arc)arc={a:q};return n(q,z,w)};const k=S.nade;u.act=2;const b0=blow;let at=null;blow=async(N,h)=>{at=h};S.busy=false;await throwAt([X,Y]);blow=b0;return[at,arc&&arc.a.slice(0,2),u.act]}""",ex)
    print('thrown',f); 
    if not f[0] or f[0]!=ex[2:4] or abs(f[1][0]-ex[0]-.5)+abs(f[1][1]-ex[1]-.5)<.5: bad=1; print('WRONG throw')
    print('errors',er); bad=bad or len(er)
sys.exit(1 if bad else 0)
