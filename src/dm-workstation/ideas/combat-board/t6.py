from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1480,'height':900}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:400]))
g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(500)
g.evaluate("""(()=>{S.lay='offices';S.seed=8;newFight();$('#setup').hidden=true;S.live=true;S.now=S.sel=U[3];DM.down='let';
 /* put the breacher next to a locked or closed door */
 const ks=Object.keys(B.dr).filter(k=>!B.dr[k].open);const k=ks.find(k=>B.dr[k].locked)||ks[0];const m=k.slice(1).split(',').map(Number),V=k[0]==='V';const u=U[3];u.x=m[0]-(V?1:0);u.y=m[1]-(V?0:1);window.K=[k,m[0],m[1]];startTurn(u);cam.z=40;const q=pr(m[0],m[1]);cam.x+=q[0]-740;cam.y+=q[1]-250;ui()})()"""); g.wait_for_timeout(300); g.screenshot(path='d1.png')
print(g.evaluate("[K,B.dr[K[0]],Object.values(B.dr).map(d=>d.open?'open':d.locked?'locked':'shut').join()]"))
g.click('[data-act=chg]'); q=g.evaluate("pr(K[1]+.5,K[2]+.5)"); c=g.locator('#c').bounding_box(); g.mouse.click(c['x']+q[0],c['y']+q[1]); g.wait_for_timeout(200); print('chg',g.evaluate("[U[3].chg,B.chg.length,U[3].act]"))
g.evaluate("(()=>{const u=U[3];const R=BOARD.reach(B,u,8,occ());let b=null;R.forEach((d,k)=>{const x=k%B.w,y=(k-x)/B.w,e=Math.hypot(x-K[1],y-K[2]);if(!b||e>b[0])b=[e,x,y]});u.x=b[1];u.y=b[2];ui()})()"); g.click('[data-act=boom]'); g.wait_for_timeout(600); g.screenshot(path='d2.png'); g.wait_for_timeout(1500)
# chew a wall and cover with an MG and .50, rocket on another
g.evaluate("""(()=>{const e=Object.keys(B.V).filter(k=>{const x=+k.split(',')[0];return x>0&&x<B.w&&B.V[k].mat===1}).slice(0,3);const w={r:3},f={r:4};for(const k of e){const[x,y]=k.split(',').map(Number);for(let i=0;i<4;i++)WRECK.round(B.V[k],'V'+k,x,y+Math.random(),.2+Math.random()*.8,B.V[k]?w:w)}
 const o=B.objs.filter(o=>o.mat===3&&!o.solid)[0];if(o){for(let i=0;i<16;i++)WRECK.round(o,null,o.x+.9,o.y+.15+Math.random()*.7,.15+Math.random(),f);window.OO=[o.name,o.mat,o.worn]}
 const h=B.objs.filter(o=>o.mat===2)[0];WRECK.blast({k:'rocket',breach:3},h.x+1.5,h.y+1.2);WX.blast(h.x,h.y,5);fit();ui()})()"""); g.wait_for_timeout(1500); g.screenshot(path='d3.png'); print(g.evaluate("OO"))
g.click('#flat'); g.wait_for_timeout(300); g.screenshot(path='d4.png'); print(er); b.close()
