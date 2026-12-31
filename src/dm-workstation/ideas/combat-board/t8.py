from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1480,'height':900}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:400]))
g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(500)
g.evaluate("""(()=>{S.lay='mall';S.floors=2;S.seed=12;S.wx='rain';newFight();$('#setup').hidden=true;S.live=true;const st=stepY();
 U[0].x=10;U[0].y=5+st;U[1].x=13;U[1].y=5+st;U[2].x=8;U[2].y=12+st;const E=U.filter(u=>u.side==='e');E[0].x=18;E[0].y=7;E[1].x=13;E[1].y=11;E[2].x=20;E[2].y=5;S.sel=S.now=U[0];S.fl=1;U[0].tg=[];startTurn(U[0]);fit();ui()})()"""); g.wait_for_timeout(400); g.screenshot(path='f1.png')
print(g.evaluate("U.filter(u=>u.side==='e').slice(0,3).map(e=>{const L=BOARD.look(B,U[0],e),M=BOARD.look(B,e,U[0]);return [e.name,L.expo,L.mat,L.what&&L.what.name,'back:',M.expo,M.mat,M.what&&M.what.name]})"))
g.evaluate("(()=>{const e=U.filter(u=>u.side==='e');S.mode='fire';U[0].tg=[(e.find(x=>sees(U[0],x))||e[0]).id];ui()})()"); g.wait_for_timeout(100); 
if g.locator('[data-go]:not([disabled])').count(): g.click('[data-go]'); g.wait_for_timeout(330); g.screenshot(path='f2.png'); g.wait_for_timeout(2500)
g.evaluate("(()=>{S.mode='move';S.fl=0;S.busy=false;ui()})()"); g.wait_for_timeout(300); g.screenshot(path='f3.png')
g.evaluate("(()=>{$('#setup').hidden=true;S.lay='offices';S.floors=2;S.seed=8;newFight();$('#setup').hidden=true;S.live=true;S.sel=S.now=U[0];const s=B.stairs[0];U[0].x=s.x;U[0].y=s.y;startTurn(U[0]);S.fl=0;fit();ui()})()"); g.wait_for_timeout(300); g.screenshot(path='f4.png'); print('reach up',g.evaluate("[...RCH.keys()].filter(k=>lv(Math.floor(k/B.w))===1).length"))
g.click('#flo'); g.wait_for_timeout(300); g.screenshot(path='f5.png')
q=g.evaluate("(()=>{const k=[...RCH.keys()].filter(k=>lv(Math.floor(k/B.w))===1).pop();const x=k%B.w,y=(k-x)/B.w,p=pr(x+.5,y+.5);return[p[0],p[1],x,y]})()"); c=g.locator('#c').bounding_box(); g.mouse.click(c['x']+q[0],c['y']+q[1]); g.wait_for_timeout(1800); print('went to',g.evaluate("[S.sel.x,S.sel.y,S.fl]"),q[2:]); g.click('#flat'); g.wait_for_timeout(300); g.screenshot(path='f6.png')
print(er); b.close()
