from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); er=[]
g=b.new_page(viewport={'width':1480,'height':900}); g.on('pageerror',lambda e:er.append(e.stack[:600])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(500)
g.evaluate("""(()=>{S.lay='houses';S.site=Object.assign({},BOARD.GEN.PLACE.houses);S.floors=1;S.seed=5;newFight();$('#setup').hidden=true;S.live=true;const u=U[0];S.order=INI.sort();S.turn=S.order.indexOf(u);S.now=u;U.forEach(e=>{if(e.side==='e'){e.x=B.w-1;e.y=B.h-1-U.indexOf(e)}});startTurn(u);select(u);ui();fit()})()"""); g.wait_for_timeout(300)
c=g.locator('#c').bounding_box()
def at(h): 
  q=g.evaluate(f"pr({h[0]}+.5,{h[1]}+.5)"); return c['x']+q[0],c['y']+q[1]
u=g.evaluate("[U[0].x,U[0].y]"); fr=g.evaluate("(()=>{const o=[];for(const[a,b]of[[4,-5],[9,-4],[11,2]]){let m=null;RCH.forEach((d,k)=>{const x=k%B.w,y=Math.floor(k/B.w),z=Math.hypot(x-U[0].x-a,y-U[0].y-b);if(d&&(!m||z<m[2]))m=[x,y,z]});o.push(m)}return o})()")
g.keyboard.down('Shift')
for h in fr[:2]: g.mouse.click(*at(h)); g.wait_for_timeout(150); print('way',g.evaluate("S.way&&[S.way.pts.length,S.way.d,RCH.size]"))
g.keyboard.up('Shift'); g.mouse.move(*at(fr[2])); g.wait_for_timeout(200); g.screenshot(path='way.png'); print(g.locator('#tip').inner_text()[:60].replace('\n',' | '),g.evaluate(f"moveKind(U[0],[{fr[2][0]},{fr[2][1]}])"))
g.evaluate("(()=>{window.TRK=[];const w=walk;walk=(u,p)=>{TRK=p.slice();return w(u,p)}})()"); g.mouse.click(*at(fr[2])); g.wait_for_timeout(300); g.wait_for_timeout(4000); print(er, g.evaluate("[S.busy,S.way,$(\"#ask\").hidden,$(\"#ask\").innerText,U[0].x,U[0].y,TRK.length,S.gf]")); g.wait_for_function("!S.busy",timeout=1500); print('went through',g.evaluate(f"[{fr[0][:2]},{fr[1][:2]}].map(q=>TRK.some(p=>p[0]===q[0]&&p[1]===q[1]))"),'at',g.evaluate("[U[0].x,U[0].y,U[0].mv,U[0].act,S.way]"),fr[2][:2])
g.evaluate("startTurn(U[0]);ui()"); h=g.evaluate("(()=>{let r=null;RCH.forEach((d,k)=>{if(d===3)r=[k%B.w,Math.floor(k/B.w)]});return r})()"); g.mouse.click(*at(h),button='right'); g.wait_for_timeout(150); g.click('[data-cm=way]'); print('menu',g.evaluate("S.way.pts.length")); g.keyboard.press('Escape'); print('esc',g.evaluate("S.way")); print(er); b.close()
