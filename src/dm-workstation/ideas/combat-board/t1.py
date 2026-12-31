from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required']); g=b.new_page(viewport={'width':1480,'height':900}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:500])); g.on('console',lambda m:er.append(m.text[:200]) if m.type=='error' else 0)
g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(700); g.screenshot(path='a1.png'); print(er)
g.click('#watch2'); g.wait_for_timeout(3500); g.screenshot(path='a2.png'); g.click('[data-spd="4"]'); 
for i in range(3): g.wait_for_timeout(2500); g.screenshot(path=f'a{3+i}.png')
print(g.evaluate("[S.round,S.turn,S.over,S.busy,Object.keys(BUF).length,vSet,Object.keys(VOICE)]"),g.locator('#log div').evaluate_all('e=>e.slice(0,14).map(x=>x.textContent)')); print(er); b.close()
