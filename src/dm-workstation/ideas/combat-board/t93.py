# grass setting works, how many curves the graphics card has to draw while zooming, and a look at it
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1300,'height':820}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:400])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(700)
g.evaluate("()=>{S.lay='wild';S.site=Object.assign({},BOARD.GEN.PLACE.wild);S.seed=5;newFight();fit();ui()}")
for v in ['0','.5','1','2.2']:
    g.select_option('#sG',v); g.wait_for_timeout(150); print('grass',v,g.evaluate("[S.grass,[...(B.gr||[])].filter(x=>x).length,S.sng]"),end=' | ')
g.select_option('#sSn','2'); g.wait_for_timeout(100); print('\nsnow',g.evaluate("[S.grass,S.sng]")); g.select_option('#sSn','auto'); g.select_option('#sG','1')
ids=g.evaluate("(()=>{const c={};document.querySelectorAll('[id]').forEach(e=>c[e.id]=(c[e.id]||0)+1);return Object.keys(c).filter(k=>c[k]>1)})()"); print('double names',ids)
g.evaluate("()=>{$('#setup').hidden=true;S.live=true;INI.open=false;S.view='player';S.watch=true;ui();cam.whole=0;cam.z=34;const c=pr(U[0].x+6,U[0].y);cam.x+=c[0]-650;cam.y+=c[1]-330;GFX.redo(1);draw()}"); g.wait_for_timeout(1500); g.screenshot(path='/tmp/gr.png')
print(g.evaluate("""()=>{let n=0;for(const k of['stroke','fill']){const f=sg[k];sg[k]=function(...a){n++;return f.apply(this,a)}}GFX.whole();return 'shapes for one full picture: '+n}""")); print(er[:3]); b.close()
