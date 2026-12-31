# the DM over the AI: take control in the middle of a turn, hand back, ask first, never; no bar while watching; map pieces stay right during a fight
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1300,'height':820}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:600])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(700)
g.evaluate("""()=>{window.sndOn=async()=>{};DM.down=DM.then='let';S.lay='rusvil';S.site=Object.assign({},BOARD.GEN.PLACE.rusvil);S.seed=5;newFight();begin(true)}"""); g.wait_for_timeout(3500)
print('watching: bar hidden',g.evaluate("$('#bar').hidden||$('#bar').offsetHeight===0"),'| strip:',g.inner_text('#endw')); g.screenshot(path='/tmp/w0.png')
g.click('#view-d'); ok=0
for i in range(60):
    g.wait_for_timeout(150)
    if g.locator('[data-boss=take]').count():
        try: g.click('[data-boss=take]',timeout=400)
        except Exception: continue
        ok=1;break
g.wait_for_timeout(2500); st="(()=>{const u=cur();return JSON.stringify({hand:S.hand===u.id,busy:S.busy,watch:S.watch,view:S.view,who:u.name,act:u.act,mv:u.mv,reach:RCH.size,x:u.x,y:u.y,bar:!$('#bar').hidden})})()"
print('took',ok,g.evaluate(st),'| strip:',g.inner_text('#endw')); g.screenshot(path='/tmp/w1.png')
m=g.evaluate("""async()=>{const u=cur();if(RCH.size<2)return 'no move left';const k=[...RCH].filter(e=>e[1]>1&&e[1]<=u.mv)[0];if(!k)return 'none';const h=[k[0]%B.w,Math.floor(k[0]/B.w)];const m0=u.mv;go(h,[0,0],{});await new Promise(r=>setTimeout(r,2500));return 'walked '+(u.x===h[0]&&u.y===h[1])+', movement '+m0+' to '+u.mv}"""); print(m)
g.evaluate("BOSS.back()"); g.wait_for_timeout(1500); print('handed back:',g.evaluate("JSON.stringify({hand:S.hand,watch:S.watch,busy:S.busy})"))
# ask before everything
g.evaluate("(dmTab='behave',ui())"); g.wait_for_timeout(200); g.click('[data-askall=ask]'); seen={}
for i in range(200):
    g.wait_for_timeout(120)
    if g.evaluate("!$('#ask').hidden"):
        t=g.inner_text('#ask p'); k=' '.join(t.split(' wants to ')[-1].split()[:2]); seen[k]=seen.get(k,0)+1
        if len(seen)==1 and sum(seen.values())==1: g.screenshot(path='/tmp/w2.png')
        g.evaluate("(n=>$('#ask [data-r='+n+']').click())(%s)"%("'n'" if i%3==0 else "'y'"))
print('asked:',seen)
r=g.evaluate("""async()=>{DM.ask={};BOSS.K.forEach(k=>DM.ask[k[0]]=k[0]==='shoot'?'never':'do');const a=U.map(u=>u.ammo);let v=0;const f=volley;const n0=S.round;const t=Date.now();const h=S.hns;let sh=U.map(u=>u.shotR);await new Promise(r=>setTimeout(r,9000));return 'never shoots: '+U.filter((u,i)=>u.npc!==false&&!isPl(u)&&u.shotR>n0+1).length+' shot afterwards, round '+n0+' to '+S.round}"""); print(r)
g.evaluate("(DM.ask={},DM.askOwn=0,GUARD.keep(),S.watch=true,document.body.classList.add('watching'),ui())")
# the pieces of the map against a full painting, while the fight goes on
print(g.evaluate("""async()=>{let bad=0,worst=0,n=0;const px=()=>sg.getImageData(0,0,scene.width,scene.height).data;for(let i=0;i<14;i++){await new Promise(r=>setTimeout(r,700));await new Promise(r=>{const f=()=>camOn&&f.n++<60?setTimeout(f,60):r();f.n=0;f()});const s0=GFX.stat.jump||0;cam.x+=900*(i%2?1:-1);GFX.paint();const A=px().slice();const j=(GFX.stat.jump||0)-s0;GFX.whole();const C=px();let d=0;for(let k=0;k<A.length;k+=4)if(Math.abs(A[k]-C[k])+Math.abs(A[k+1]-C[k+1])+Math.abs(A[k+2]-C[k+2])>40)d++;if(j){n++;if(d>300)bad++;worst=Math.max(worst,d)}}return 'jumps from the finished map '+n+', wrong '+bad+', worst '+worst+' pixels, holes '+B.hn+', scars '+B.scars.length+', pieces '+GFX.tiles}"""))
print(er[:4]); b.close()
