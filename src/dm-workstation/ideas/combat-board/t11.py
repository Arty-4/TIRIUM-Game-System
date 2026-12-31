from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1480,'height':900}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:500]))
g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(700); g.screenshot(path='p0.png')
g.evaluate("""(()=>{S.lay='office';S.seed=5;S.rank='regular';newFight();$('#setup').hidden=true;S.live=true;S.now=S.sel=U[0];DM.down='let';DM.nade='never';startTurn(U[0]);const E=U.filter(u=>u.side==='e');
 E[0].x=17;E[0].y=6;E[1].x=16;E[1].y=9;U[0].x=9;U[0].y=6;U[1].x=8;U[1].y=7;fit();select(U[0])})()"""); g.wait_for_timeout(300); g.screenshot(path='p1.png')
c=lambda: g.locator('#c').bounding_box()
def pt(js): q=g.evaluate(js); k=c(); return k['x']+q[0],k['y']+q[1]
UN="(i=>{const u=U[i];const p=pr(u.x+.5,u.y+.5);return[p[0],p[1]-cam.z*UP[u.stance]]})"
g.mouse.click(*pt(UN+"(0)")); g.wait_for_timeout(250); g.screenshot(path='p2.png'); g.click('#ring [data-st=prone]'); g.wait_for_timeout(100); print('stance',g.evaluate("U[0].stance"),'ring gone',g.locator('#ring').is_hidden())
g.evaluate("U[0].stance='crouched';ui()")
vis=g.evaluate("U.map((u,i)=>[i,u]).filter(q=>q[1].side==='e'&&shown(q[1])&&sees(U[0],q[1])).map(q=>q[0])"); print('visible',vis)
g.mouse.click(*pt(UN+f"({vis[0]})")); g.wait_for_timeout(250); g.evaluate("(()=>{const r=$('#fcn');r.value=6;r.oninput()})()"); g.wait_for_timeout(100); g.screenshot(path='p3.png')
if len(vis)>1: g.keyboard.down('Shift'); g.mouse.click(*pt(UN+f"({vis[1]})")); g.keyboard.up('Shift'); g.wait_for_timeout(200); g.screenshot(path='p4.png'); print('targets',g.evaluate("tgs(U[0]).length"))
g.click('#fc [data-go]'); g.wait_for_timeout(500); g.screenshot(path='p5.png'); g.wait_for_function("!S.busy"); print('mag',g.evaluate("[U[0].ammo,U[0].act,U[0].mags]"))
g.keyboard.press('Escape'); g.click('[data-gun="1"]'); g.wait_for_timeout(100); print('gun',g.evaluate("U[0].g.name")); g.click('[data-gun="0"]')
g.evaluate("U[0].act=2;ui()"); g.click('[data-rl="0"]'); g.wait_for_function("!S.busy"); g.wait_for_timeout(100); print('reload',g.evaluate("[U[0].ammo,U[0].act,PL.items(U[0]).filter(x=>x.k==='m').map(x=>x.cur).join()]"))
g.locator('#rig .gt',has=g.locator('xpath=self::*[contains(@title,"M67")]')).first.click(); g.wait_for_timeout(200); g.screenshot(path='p6.png'); g.click('[data-throw]'); q=pt("(()=>{const p=pr(14.5,6.5);return p})()"); g.mouse.move(*q); g.wait_for_timeout(200); g.screenshot(path='p7.png'); g.mouse.click(*q); g.wait_for_timeout(400); g.wait_for_function("!S.busy",timeout=15000); print('frags',g.evaluate("[U[0].nades.frag,U[0].act,B.scars.length]")); g.screenshot(path='p8.png')
g.click('[data-ptab=vitals]'); g.wait_for_timeout(150); g.screenshot(path='p9.png'); g.click('[data-ptab=home]'); g.wait_for_timeout(150); g.screenshot(path='p10.png'); g.click('[data-ptab=combat]'); g.wait_for_timeout(200)
# breacher: smoke, flash
g.evaluate("(()=>{S.now=U[3];startTurn(U[3]);select(U[3]);U[3].x=12;U[3].y=7})()"); g.wait_for_timeout(150); g.locator('#rig .gt[title="M18 Smoke Grenade"]').click(); g.click('[data-throw]'); q=pt("(()=>{const u=U[3];let b=null;for(let y=0;y<B.h;y++)for(let x=0;x<B.w;x++){const o=B.at(x,y),d=Math.hypot(x-u.x,y-u.y);if((!o||o.pass)&&d<9&&d>4&&open(u,x,y)&&(!b||x>b[0]))b=[x,y]}return pr(b[0]+.5,b[1]+.5)})()"); g.mouse.click(*q); g.wait_for_timeout(2500); g.wait_for_function("!S.busy"); g.wait_for_timeout(200); print('smoke',g.evaluate("(B.smoke||[]).length")); g.screenshot(path='p11.png')
g.click('#end'); g.wait_for_timeout(1500); print('after end',g.evaluate("[S.round,S.now&&S.now.name,S.busy]"))
g.set_viewport_size({'width':390,'height':844}); g.wait_for_timeout(400); print('phone',g.evaluate("document.documentElement.scrollWidth")); g.screenshot(path='p12.png',full_page=True); print(er); b.close()
