from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required']); g=b.new_page(viewport={'width':1480,'height':900}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:500]))
g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(600)
def idle(): g.wait_for_function("!S.busy&&(S.over||(cur()&&cur().side==='p'))",timeout=60000)
def dlg():
    for _ in range(200):
        if g.locator('#ask').is_visible(): return True
        if g.evaluate("!S.busy&&(S.over||(cur()&&cur().side==='p'))"): return False
        g.wait_for_timeout(80)
g.select_option('#sR','regular'); g.click('#play')
while dlg(): g.screenshot(path='b0.png'); g.click('#ask button')
c=g.locator('#c').bounding_box()
def pt(x,y): q=g.evaluate(f"pr({x}+.5,{y}+.5)"); return c['x']+q[0],c['y']+q[1]
print('turn of',g.evaluate("cur().name"),g.evaluate("S.sel.name"))
k=g.evaluate("(()=>{let b=null;RCH.forEach((d,k)=>{const x=k%B.w,y=(k-x)/B.w;const n=U.filter(e=>e.side==='e'&&e.vis&&BOARD.look(B,e,{...S.sel,x,y,lean:null}).expo!=='unseen').length;if(d&&(!b||n>b[0]))b=[n,x,y]});return b})()"); g.mouse.move(*pt(k[1],k[2])); g.wait_for_timeout(200); g.screenshot(path='b1.png')
a=g.evaluate("[S.sel.x,S.sel.y]"); g.mouse.click(*pt(k[1],k[2])); g.wait_for_timeout(200); idle(); print('moved',a,g.evaluate("[S.sel.x,S.sel.y]"),k[1:],'left',g.evaluate("S.sel.mv"))
g.keyboard.press('2'); g.wait_for_timeout(150); g.screenshot(path='b2.png'); 
if g.locator('[data-go]:not([disabled])').count(): g.click('[data-go]'); g.wait_for_timeout(150); idle(); print('fired, actions',g.evaluate("S.sel.act"),'ammo',g.evaluate("S.sel.ammo"))
g.keyboard.press('3'); g.wait_for_timeout(150); g.screenshot(path='b3.png'); g.keyboard.press('Escape'); g.keyboard.press('4'); g.wait_for_timeout(80); g.click('[data-st=prone]'); g.keyboard.press('5'); g.wait_for_timeout(120); g.screenshot(path='b4.png'); g.keyboard.press('6'); g.wait_for_timeout(120); g.screenshot(path='b4g.png')
n=0
while n<8 and not g.evaluate("S.over"):
    g.click('#end'); n+=1
    while dlg(): g.click('#ask button')
print('turns ok, round',g.evaluate("S.round"),g.evaluate("S.over"))
g.click('#guide'); g.wait_for_timeout(80); g.select_option('#lens','2'); g.wait_for_timeout(100); g.screenshot(path='b5.png'); g.select_option('#lens','-1'); g.click('#guide')
# grass at night, in the DM's window and through the quads
g.click('#setupb2'); g.select_option('#sL','field'); g.select_option('#sS','s'); g.select_option('#sG','2.2'); g.wait_for_timeout(200); g.screenshot(path='b6.png'); g.select_option('#sF','cartel'); g.select_option('#sN','night'); g.click('[data-act=reroll]'); g.click('#play')
while dlg(): g.click('#ask button')
g.click('[data-view=dm]'); g.wait_for_timeout(300); g.screenshot(path='b7.png'); g.click('[data-view=player]'); g.evaluate("(()=>{S.sel=U[0];S.sel.nvOn=true;center();ui()})()"); g.wait_for_timeout(300); g.screenshot(path='b8.png')
print('hidden test',g.evaluate("(()=>{let t=null;for(let y=0;y<B.h;y++)for(let x=8;x<B.w;x++)if(B.gr[y*B.w+x]===2)t=[x,y];return t&&['standing','crouched','prone'].map(s=>{S.therm=false;return BOARD.look(B,{x:1,y:t[1],stance:'standing'},{x:t[0],y:t[1],stance:s}).expo})})()"))
g.set_viewport_size({'width':390,'height':800}); g.wait_for_timeout(300); print('phone',g.evaluate("document.documentElement.scrollWidth")); g.screenshot(path='b9.png'); print(er); b.close()
