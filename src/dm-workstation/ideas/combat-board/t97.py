# the backpack opens from its own button, and what is in it can be used
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); er=[]
for w,h,n in((1350,900,'d'),(420,900,'m')):
    g=b.new_page(viewport={'width':w,'height':h}); g.on('pageerror',lambda e:er.append(e.stack[:400])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(700)
    g.evaluate("""()=>{window.sndOn=async()=>{};S.lay='house';S.site=null;S.seed=4;S.squad=[1,0,2,3];newFight();$('#setup').hidden=true;INI.open=false;S.live=true;S.view='player';document.querySelectorAll('#ini').forEach(e=>e.hidden=true);const u=U.find(x=>x.name==='Blackfox 2');S.sel=S.now=u;u.act=2;const L=u.sol.st.limbs;L[10].inj='Arterial Spray';L[10].cur=30;LINK.show(u);ui()}"""); g.wait_for_timeout(500)
    print(n,'closed: grizzlies showing',g.locator('#rig [title^=Grizzly]').count()); g.locator('[data-inv="1"]').click(); print('open:',g.locator('#rig .inv [title^=Grizzly]').count()); g.wait_for_timeout(200)
    g.locator('.inv [title^=Grizzly]').first.click(); g.wait_for_timeout(300); g.screenshot(path=f'/tmp/inv_{n}.png',full_page=n=='m'); g.locator('[data-kopen]').click(); g.wait_for_timeout(300); print('tab',g.evaluate("document.body.dataset.tab"),'wounds',g.locator('.wd').count())
    g.locator('[data-ptab=combat]').first.click(); g.wait_for_timeout(200); g.locator('[data-inv="0"]').click(); print('closed again',g.locator('.inv').count())
    g.evaluate("()=>{const u=U.find(x=>x.name==='Blackfox 1');S.sel=S.now=u;ui()}"); print('without a backpack, buttons:',g.locator('[data-inv]').count())
print(er[:3]); b.close()
