from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required']); g=b.new_page(viewport={'width':1480,'height':760}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:500]))
g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(500)
g.evaluate("window.VC={};const v0=playBuf;playBuf=function(b,x,y,d,v){const k=Object.keys(BUF).find(k=>BUF[k]===b)||'voice';VC[k]=(VC[k]||0)+1;return v0(b,x,y,d,v)};0")
for fac,rank,lay in [('ussof','elite','house'),('is','regular','compound'),('infected',None,'hospital')]:
    if not g.locator('#setup').is_visible(): g.click('#setupb2')
    g.select_option('#sF',fac); g.select_option('#sL',lay)
    if rank: g.select_option('#sR',rank)
    g.evaluate("VC={};0") if False else g.evaluate("for(const k in VC)delete VC[k];0"); g.click('#watch2'); g.click('[data-spd="4"]'); g.wait_for_timeout(9000); g.screenshot(path=f'w_{fac}.png'); print(fac,g.evaluate("[S.round,S.over,vSet,JSON.stringify(VC)]"))
g.click('[data-w=pause]'); g.wait_for_timeout(1500); t=g.evaluate("S.turn"); g.wait_for_timeout(1200); print('paused',t==g.evaluate("S.turn")); g.click('[data-w=pause]'); 
g.click('[data-w=take]') if g.locator('[data-w=take]').count() else 0; g.wait_for_timeout(200); print('control',g.evaluate("S.watch")); g.click('#setupb2'); g.wait_for_timeout(200); g.screenshot(path='w_setup.png'); print(er); b.close()
