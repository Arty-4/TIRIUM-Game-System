import sys
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1300,'height':820}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:400])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(900)
for a in sys.argv[1:]:
    lay,seed,z,*r=a.split(':');view=r[0] if r else 'dm'
    print(a,g.evaluate("""([l,s,z,v])=>{S.lay=l;S.aband=v==="a";S.seed=+s;S.light=v==='n'?'night':'day';S.site=BOARD.GEN.PLACE[l]?Object.assign({},BOARD.GEN.PLACE[l]):null;newFight();$('#setup').hidden=true;S.live=true;document.body.classList.toggle("dm",v==="dm");S.look=v==="u"?"plan":"raised";S.view=v==='dm'?'dm':'player';ui();if(+z){cam.whole=0;S.sel=S.sel||U[0];cam.z=+z;const p=pr(S.sel.x+.5,S.sel.y+.5);cam.x+=p[0]-wrap.clientWidth/2;cam.y+=p[1]-cv.clientHeight/2}else fit(true);GFX.redo();const t=performance.now();paint();return Math.round(performance.now()-t)}""",[lay,seed,z,view])); g.wait_for_timeout(500); g.screenshot(path='/tmp/s_%s_%s.png'%(lay,z))
print(er[:4]); b.close()
