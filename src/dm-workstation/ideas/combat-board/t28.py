from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1480,'height':900}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:600]))
g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(500)
def rc(x,y):
  c=g.locator('#c').bounding_box(); q=g.evaluate(f"pr({x}+.5,{y}+.5)"); g.mouse.click(c['x']+q[0],c['y']+q[1],button='right'); g.wait_for_timeout(200)
g.evaluate("""(()=>{S.lay='house';S.seed=4;S.floors=1;newFight();$('#setup').hidden=true;S.live=true;const u=U[3];S.order=INI.sort();S.turn=S.order.indexOf(u);S.now=u;
let w=null;for(const k in B.V){const[x,y]=k.split(',').map(Number),o=B.V[k];if(x<3||x>B.w-3||!o.tall||o.glass||o.door||B.at(x-1,y)||B.at(x,y)||[...U].some(q=>Math.hypot(q.x-x,q.y-y)<3))continue;w=[x,y];break}window.WL=w;U.forEach(q=>{if(q.side==='e'){q.x=B.w-1;q.y=B.h-1-U.indexOf(q)}});u.x=w[0]-1;u.y=w[1];startTurn(u);select(u);ui();fit();center()})()"""); g.wait_for_timeout(500)
w=g.evaluate("WL"); print('charges',g.evaluate("U[3].chg")); rc(w[0],w[1]); print(g.locator('#cmenu').inner_text().replace('\n',' | ')); g.screenshot(path='w0.png'); g.click('[data-cm=charge]'); g.wait_for_timeout(200)
print('left',g.evaluate("[U[3].chg,WRECK.mine(U[3]).length,U[3].act]"))
g.evaluate("(()=>{const u=U[3];const R=BOARD.reach(B,u,8,occ());const k=[...R.keys()].sort((a,b)=>Math.hypot(b%B.w-WL[0],Math.floor(b/B.w)-WL[1])-Math.hypot(a%B.w-WL[0],Math.floor(a/B.w)-WL[1]))[0];u.x=k%B.w;u.y=Math.floor(k/B.w);ui()})()"); print('boom button',g.locator('#boom').is_visible()); g.click('#boom'); g.wait_for_timeout(2500); print('wall gone',g.evaluate("[!B.V[WL.join()],S.busy,U[3].hp>0]"))
# a locked door
print(g.evaluate("(()=>{const k=Object.keys(B.dr).find(k=>k[0]==='V'&&!B.at(...k.slice(1).split(',').map(Number))&&!B.at(k.slice(1).split(',')[0]-1,+k.split(',')[1]));if(!k)return'no door';const[x,y]=k.slice(1).split(',').map(Number),u=U[3];B.dr[k].open=false;B.dr[k].locked=true;B.V[x+','+y]=B.dr[k];u.x=x-1;u.y=y;u.act=2;S.turn=S.order.indexOf(u);window.DR=[x,y,k];select(u);center();return k})()")); g.wait_for_timeout(500)
d=g.evaluate("window.DR")
if d:
  for i in range(8):
    g.evaluate("U[3].act=2;ui()"); rc(d[0],d[1]); 
    if i==0: print(g.locator('#cmenu').inner_text().replace('\n',' | '))
    if g.locator('[data-cm=kick]').count(): g.click('[data-cm=kick]')
    else: break
  print('door',g.evaluate("B.dr[DR[2]].locked"), g.evaluate("$('#log').innerText.split('\\n').filter(x=>/door/.test(x)).slice(0,2).join(' / ')"))
# friends and a big enemy squad, through the form
g.evaluate("openSetup()"); g.wait_for_timeout(300); g.select_option('#sL','town'); g.evaluate("(()=>{const e=$('#sQ');e.value=24;e.onchange()})()"); g.evaluate("(()=>{const e=$('#aN');e.value=8;e.onchange()})()"); g.wait_for_timeout(300); g.select_option('#aF','punished_wolves'); g.wait_for_timeout(300); print(g.evaluate("[U.length,U.filter(u=>u.npc).length,U.filter(u=>u.side==='e').length,[...new Set(U.map(u=>u.y*B.w+u.x))].length]")); g.screenshot(path='w1.png')
g.evaluate("(()=>{$('#setup').hidden=true;S.live=true;INI.auto();S.turn=-1;next()})()"); g.wait_for_timeout(6000); print('whose', g.evaluate("[S.sel.name,S.sel.npc,S.busy]")); g.evaluate("fit()"); g.wait_for_timeout(200); g.screenshot(path='w2.png'); print(er[:4]); b.close()
