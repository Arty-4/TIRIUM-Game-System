# pictures of weather, snow tracks and smoke: python3 sw.py lay:seed:zoom:wx[:view[:smoke seconds[:light]]] ...
import sys
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1400,'height':860}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:500])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(900)
for n,a in enumerate(sys.argv[1:]):
    lay,seed,z,wx,*r=a.split(':');view=r[0] if r else 'dm';sec=float(r[1]) if len(r)>1 else 0;light=r[2] if len(r)>2 else 'day'
    print(a,g.evaluate("""([l,s,z,wx,v,sec,light])=>{S.lay=l;S.aband=false;S.seed=+s;S.light=light;S.wx=wx;S.sng='auto';S.site=BOARD.GEN.PLACE[l]?Object.assign({},BOARD.GEN.PLACE[l]):null;newFight();$('#setup').hidden=true;S.live=true;document.body.classList.toggle("dm",v==="dm");S.look="raised";S.view=v==='dm'?'dm':'player';S.sel=U[0];ui();cam.whole=0;cam.z=+z;const c=U[0],p=pr(c.x+.5,c.y+.5);cam.x+=p[0]-wrap.clientWidth/2;cam.y+=p[1]-cv.clientHeight/2;
if(WX.base()>0){for(const u of U.slice(0,4)){let x=u.x,y=u.y;for(let i=0;i<14;i++){const nx=x+(i%7<4?1:0)*(u.op%2?-1:1),ny=y+(i%5<3?1:-1)*(i%2);if(!B.in(nx,ny)||B.at(nx,ny))break;WX.step(u,[x,y],[nx,ny]);x=nx;y=ny}}WX.crater(c.x+3.5,c.y-2,1.2)}
if(sec){(B.smoke=B.smoke||[]).push({x:c.x+3,y:c.y+1,r:3.2,until:9,s:4});}GFX.redo();const t=performance.now();paint();const a=performance.now()-t;let T=performance.now();const t1=performance.now();let k=0;for(let i=0;i<sec*40;i++){T+=25;show(T);k++}const b=performance.now()-t1;for(let i=0;i<3;i++){T+=25;show(T)}return 'paint '+Math.round(a)+' ms'+(k?', a frame with smoke '+(b/k).toFixed(1)+' ms, '+PUFF.n+' puffs':'')}""",[lay,seed,z,wx,view,sec,light])); g.screenshot(path='/tmp/w%d.png'%n)
print(er[:4]); b.close()
