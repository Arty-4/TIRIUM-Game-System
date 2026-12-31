import sys
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1480,'height':900}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:300]))
g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(700)
for i,(l,n) in enumerate([('night','nvg_quad'),('night','nvg_pvs7'),('day','nvg_quad'),('night','thermal_goggles')]):
    g.evaluate("""([l,n])=>{S.light=l;S.lay='offices';S.seed=7;S.view='player';newFight();$('#setup').hidden=true;S.live=true;const u=U.find(isPl);S.now=u;u.act=2;select(u);u.nv=n;u.nvOn=true;center();vis();ui()}""",[l,n]); g.wait_for_timeout(900)
    g.screenshot(path=f'nv_{sys.argv[1]}{i}.png')
print(er[:2]);b.close()
