from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); er=[]
g=b.new_page(viewport={'width':1480,'height':900}); g.on('pageerror',lambda e:er.append(e.stack[:600])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(500)
g.evaluate("""(()=>{S.lay='houses';S.site=Object.assign({},BOARD.GEN.PLACE.houses);S.floors=1;S.seed=5;newFight();$('#setup').hidden=true;S.live=true;const u=U[0];S.order=INI.sort();S.turn=S.order.indexOf(u);S.now=u;U.forEach(e=>{if(e.side==='e'){e.x=B.w-1;e.y=B.h-1-U.indexOf(e)}});startTurn(u);select(u);ui();fit();
window.far=k=>{let r=null;RCH.forEach((d,c)=>{const h=[c%B.w,Math.floor(c/B.w)],m=d&&moveKind(U[0],h);if(m&&m.k===k&&(!r||m.d>r[2]&&(k!=='sprint'||m.d<20)))r=[...h,m.d,m.c]});return r}})()""")
g.wait_for_timeout(300); c=g.locator('#c').bounding_box(); reset="(()=>{const u=U[0];u.stance='crouched';u.dash=0;startTurn(u);ui()})()"
for k in ('move','dash','sprint','careful'):
  g.evaluate(reset); h=g.evaluate(f"far('{k}')")
  if k=='careful' and not h:
    # put him inside next to a doorway
    h=g.evaluate("(()=>{for(let y=1;y<BH();y++)for(let x=1;x<B.w;x++)if(WX.indoor(x,y)&&!B.at(x,y)&&free0(x,y)){U[0].x=x;U[0].y=y;ui();const r=far('careful');if(r)return r}return null})()"); g.evaluate("fit()"); g.wait_for_timeout(100)
  if not h: print(k,'none'); continue
  q=g.evaluate(f"pr({h[0]}+.5,{h[1]}+.5)"); g.mouse.move(c['x']+q[0],c['y']+q[1]); g.wait_for_timeout(200); t=g.locator('#tip').inner_text().replace('\n',' | ')[:150]; g.screenshot(path=f'm_{k}.png'); a=g.evaluate("[U[0].mv,U[0].act]"); g.mouse.click(c['x']+q[0],c['y']+q[1]); g.wait_for_timeout(300); g.wait_for_function("!S.busy"); print(k,h,'tip:',t,'before',a,'after',g.evaluate("[U[0].mv,U[0].act,U[0].x,U[0].y,U[0].care,U[0].stance,RCH.size]"))
print(er); b.close()
