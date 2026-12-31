# the player's side of it: down, Constitution roll, brought back with items
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1480,'height':900}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:500]))
g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(700)
print(g.evaluate("""()=>{const o=[];S.lay='store';newFight();const P=U.filter(isPl),a=P[0],m=P[1];
/* critical, treated by somebody with no medic role */
for(let k=0;k<200;k++){const v=JSON.parse(JSON.stringify(P[2].sol));const T=LINK.T;for(let i=0;i<6;i++)T.dmApply(P[2].sol,9,['b','sh','e'][k%3],6,i%2?'6':'5');LINK.show(P[2]);if(P[2].rep.crit){const M=T.medsOf(m.sol),m0=JSON.stringify(M);let n=0,items=[];while(P[2].rep.out&&n<20){const r=LINK.treat(m,P[2]);if(!r)break;items.push(r.item);n++}o.push((P[2].rep.out?'STILL OUT ':'back ')+n);if(k<3)o.push(items.join(' + '))}P[2].sol=v;LINK.show(P[2]);m.sol.meds={tq:3,gauze:5,dress:6,seal:3,splint:2,burn:3,suture:3,npa:3,needle:3,txa:4,blanket:2}}
const c={};o.forEach(x=>c[x]=(c[x]||0)+1);return JSON.stringify(c)}"""))
g.evaluate("""()=>{S.lay='store';S.seed=5;newFight();$('#setup').hidden=true;S.live=true;const a=U.filter(isPl)[0];a.sol.st.limbs[6].cur=0;LINK.show(a);a.stance='prone';S.view='player';S.watch=false;S.order=[a,...U.filter(u=>u!==a)];S.turn=-1;INI.open=false;next()}"""); g.wait_for_timeout(1500)
print('box',g.locator('#downb').is_visible(), g.locator('#downb').inner_text()); g.screenshot(path='down.png')
g.locator('#downb button').click(); g.wait_for_timeout(400); print(g.locator('#downb').inner_text()); g.locator('#downb').screenshot(path='down2.png')
g.locator('#downb button').click(); g.wait_for_timeout(6000); print('next turn', g.evaluate("S.now.name+' '+S.round"), 'box', g.locator('#downb').is_visible())
print(g.evaluate("""()=>{const n=[0,0];const a=U.filter(isPl)[0];for(let i=0;i<4000;i++){a.sol.st.limbs[6].cur=0;a.wake=0;LINK.show(a);conRoll(a)?n[0]++:0;}return 'critical wakes '+(n[0]/40).toFixed(1)+'%'}"""))
print(er[:3]); b.close()
