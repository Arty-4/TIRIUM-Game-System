from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1500,'height':900}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:500])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(800)
g.evaluate("""()=>{const o=document.querySelector('#sL');}"""); g.select_option('#sL','favela'); g.wait_for_timeout(400); print('picked by hand', g.evaluate("[S.lay,S.site.n,S.floors,B.nf]"), g.evaluate("[...document.querySelectorAll('#sL optgroup')].map(o=>o.label+': '+o.children.length).join(' | ')"))
for k,z in(('favela',34),('mideast',34)):
    g.evaluate("""([k,z])=>{S.lay=k;const P=BOARD.GEN.PLACE[k];S.site=Object.assign({},P);S.floors=1;S.seed=8;newFight();$('#setup').hidden=true;S.live=true;S.view='dm';cam.whole=0;cam.z=z;const e=U.find(u=>u.side==='e'),q=pr(e.x,e.y);cam.x+=q[0]-750;cam.y+=q[1]-400;ui();draw()}""",[k,z]); g.wait_for_timeout(400); g.screenshot(path=f'close_{k}.png')
print(er[:2]); b.close()
