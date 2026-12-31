from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); er=[]
for vp in ({'width':1480,'height':900},{'width':390,'height':800}):
  g=b.new_page(viewport=vp); g.on('pageerror',lambda e:er.append(e.stack[:600])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(500)
  g.evaluate("(()=>{S.lay='houses';S.site=Object.assign({},BOARD.GEN.PLACE.houses);S.floors=2;S.seed=5;S.ally.n=4;newFight();$('#setup').hidden=true;S.live=true;const u=U[0];S.order=INI.sort();S.turn=S.order.indexOf(u);S.now=u;startTurn(u);select(u);ui();fit()})()"); g.wait_for_timeout(400)
  c=g.locator('#c').bounding_box(); q=g.evaluate("(()=>{const u=U[0],p=pr(u.x+.5,u.y+.5);return[p[0],p[1]-cam.z*UP[u.stance]]})()"); g.mouse.click(c['x']+q[0],c['y']+q[1]); g.wait_for_timeout(200)
  g.evaluate("document.querySelector('#ring [data-rs=mv]').dispatchEvent(new MouseEvent('click',{bubbles:true}))"); g.wait_for_timeout(250); g.screenshot(path=f"r{vp['width']}.png")
  a=g.evaluate("[U[0].mv,RCH.size]"); g.evaluate("document.querySelector('#ring [data-act=sprint]').dispatchEvent(new MouseEvent('click',{bubbles:true}))"); g.wait_for_timeout(300); print(vp['width'],a,'sprint',g.evaluate("[U[0].mv,RCH.size,U[0].act,U[0].stance,canSprint(U[0])]"),'wide',g.evaluate("document.documentElement.scrollWidth"))
  g.evaluate("(()=>{const u=U[0];startTurn(u);dash(u);const a=u.mv;dash(u);window.DD=[a,u.mv,u.act,canSprint(u)]})()"); print('dash twice',g.evaluate("DD"))
print(er); b.close()
