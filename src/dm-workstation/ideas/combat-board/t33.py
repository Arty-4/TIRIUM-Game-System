from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required']); er=[]
g=b.new_page(viewport={'width':1480,'height':900}); g.on('pageerror',lambda e:er.append(e.stack[:500])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(500)
g.evaluate("""async()=>{await sndOn(true);S.lay='houses';S.site=Object.assign({},BOARD.GEN.PLACE.houses);S.seed=5;newFight();$('#setup').hidden=true;S.live=true;S.sel=U[0];const i=[];for(let y=0;y<BH();y++)for(let x=0;x<B.w;x++)if(WX.indoor(x,y)&&!B.at(x,y))i.push([x,y]);const c=i[Math.floor(i.length*.8)];U[2].x=c[0];U[2].y=c[1];ui();fit()}"""); g.wait_for_timeout(300)
q="(()=>{const L=listener();return[L.x,L.y,'dist to 1: '+hearFrom(U[0].x+.5,U[0].y+.5).d.toFixed(1),'to 3: '+hearFrom(U[2].x+.5,U[2].y+.5).d.toFixed(1),hp.ins?'inside':'outside']})()"
g.evaluate("select(U[0]);draw()"); g.wait_for_timeout(2500); print('on 1',g.evaluate(q),g.evaluate("[U[0].x,U[0].y]"))
g.evaluate("select(U[2]);draw()"); g.wait_for_timeout(2500); print('on 3',g.evaluate(q),g.evaluate("[U[2].x,U[2].y]"))
g.mouse.move(700,500); g.mouse.down(); g.mouse.move(300,300,steps=5); g.mouse.up(); g.wait_for_timeout(500); print('dragged',g.evaluate(q)); print(er); b.close()
