from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1480,'height':900}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:500]))
g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(700)
g.evaluate("""(()=>{S.lay='office';S.seed=5;S.rank='regular';newFight();$('#setup').hidden=true;S.live=true;S.now=S.sel=U[0];DM.down='let';DM.nade='never';startTurn(U[0]);const E=U.filter(u=>u.side==='e');
 E[0].x=17;E[0].y=6;E[1].x=16;E[1].y=9;U[0].x=9;U[0].y=6;U[1].x=8;U[1].y=7;fit();select(U[0]);cam.z*=1.7;cam.free=true;const q=pr(12,7);cam.x+=q[0]-700;cam.y+=q[1]-450;ui();draw()})()"""); g.wait_for_timeout(300); g.screenshot(path='q0.png')
# every icon
g.evaluate("(()=>{['hit','miss','armor','pierce','crit','incap','heal','revive'].forEach((k,i)=>{const t=Object.assign({},U[0],{x:5+i*2-1,y:8-i*.0});HITFX.pop(t,k,now(),0)});FX.forEach(f=>f.du=4000)})()"); g.wait_for_timeout(1500); g.screenshot(path='q1.png'); g.evaluate("FX=[]")
# wounds: rounds, buckshot, blast on teammates/enemies
print(g.evaluate("""(()=>{const hurt=(t,ty,n,d,f)=>struck(t,LINK.ask(t,Array.from({length:n},()=>({dmg:d,type:ty,ap:9,expo:'open',mat:0}))),f);const E=U.filter(u=>u.side==='e');hurt(U[1],'b',2,5,{x:2,y:7});hurt(E[0],'b',2,4,U[0]);hurt(E[1],'sh',1,5,U[0]);hurt(U[0],'b',1,4,E[0]);ui();return U.map(u=>[u.name,u.hp>0,BLOOD.level(u),ICO.conds(u).join('/'),ICO.cover(u)].join(' ')).slice(0,7).concat(B.blood.map(e=>e.k).join())})()""")); g.wait_for_timeout(1900); g.screenshot(path='q2.png')
# drag a downed bleeding teammate
g.evaluate("""(()=>{const t=U[1];for(let i=0;i<30&&t.hp>0;i++)struck(t,LINK.ask(t,[{dmg:6,type:'b',ap:9,expo:'open',mat:0}]),U[4]);t.open=1;U[0].x=9;U[0].y=7;t.x=8;t.y=7;U[0].sol.st.z1_movePenalty=0;U[0].stance='standing';U[0].mv=12;ui()})()"""); g.wait_for_timeout(200)
c=g.locator('#c').bounding_box(); q=g.evaluate("pr(8.5,7.5)"); g.mouse.click(c['x']+q[0],c['y']+q[1]); g.wait_for_timeout(200); g.screenshot(path='q3.png'); print('mate',g.locator('#mate').is_visible(), g.locator('#mate').inner_text()); g.click('[data-drag]'); g.wait_for_timeout(100)
print('level',g.evaluate("[BLOOD.level(U[1]),RCH.size,U[1].hp,U[1].rep.zones.flatMap(z=>z.inj).join()]"))
to=g.evaluate("(()=>{let b=null;RCH.forEach((d,k)=>{if(!b||d>b[1])b=[k,d]});return[b[0]%B.w,Math.floor(b[0]/B.w),b[1]]})()"); q=g.evaluate(f"pr({to[0]}+.5,{to[1]}+.5)"); mv=g.evaluate("U[0].mv"); g.mouse.click(c['x']+q[0],c['y']+q[1]); g.wait_for_timeout(400); g.wait_for_function("!S.busy"); g.wait_for_timeout(200); print('dragged',to,mv,g.evaluate("[U[0].mv,U[0].x,U[0].y,U[1].x,U[1].y,B.blood.filter(e=>e.k==='smear').length]")); g.screenshot(path='q4.png')
g.click('[data-ptab=vitals]'); g.wait_for_timeout(150); g.evaluate("PL.pat=U[1].id;ui()"); g.screenshot(path='q5.png'); g.click('[data-ptab=combat]')
# unseen shooter + grenade
g.evaluate("""(()=>{U[4].vis=false;U[4].x=20;U[4].y=11;const o=seen;ICO.heard(Object.assign(U[4]));FX.push({k:'arc',t0:now(),du:1200,a:R3(9,7,1),b:R3(14.5,6.5,.1),h:1.5});FX.push({k:'nico',t0:now()+1200,du:900,x:14.5,y:6.5});run()})()"""); g.wait_for_timeout(500); g.screenshot(path='q6.png'); g.wait_for_timeout(1100); g.screenshot(path='q7.png')
g.click('[data-view=dm]'); g.wait_for_timeout(300); g.click('[data-dt=scene]'); g.wait_for_timeout(200); g.screenshot(path='q8.png'); print(er); b.close()
