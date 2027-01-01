# drywall never stops a shotgun, one wall or two; a brick wall still does; other guns roll as before. usage: combat_drywall.py <page/dm.html>
import sys
from playwright.sync_api import sync_playwright
bad=0
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server']); g=b.new_page(viewport={'width':1440,'height':820}); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.route(lambda u:u.startswith('http'),lambda r:r.abort()); g.goto('file://'+sys.argv[1],wait_until='domcontentloaded',timeout=120000); g.wait_for_timeout(2500); g.keyboard.press('x'); g.wait_for_timeout(1500); g.evaluate("WK.open('board')"); g.wait_for_timeout(5000)
    H=[f for f in g.frames if f.url.startswith('blob:')][-1]
    H.evaluate("()=>{S.lay='office';S.seed=7;S.en=4;newFight();$('#play').click()}"); g.wait_for_timeout(5500); H.evaluate("()=>INI.click('go')"); g.wait_for_timeout(1000)
    r=H.evaluate("""()=>{const a=U.find(isPl),e=U.find(x=>x.side==='e'),out={},G=LINK.T.mkGun,sg={snd:'sg',w:Object.assign(G('m870'),{ammo:'Buckshot'}),band:[0,1]},rf={snd:'ar',w:G('hk416'),band:[1,3]};
      const dry={name:'an inside wall',stuff:'Drywall',mat:1,tall:1},brick={name:'a brick wall',stuff:'Brick',mat:3,tall:1},desk={name:'a desk',stuff:'Wood',mat:1};
      const sp=[4,4];for(let j=-2;j<3;j++)for(let i=-2;i<8;i++){const X=4+i,Y=4+j;B.cell[Y*B.w+X]=null;delete B.V[X+','+Y];delete B.H[X+','+Y]}
      const[x,y]=sp;a.x=x;a.y=y;e.x=x+4;e.y=y;U.forEach(q=>{if(q!==a&&q!==e)q.gone=true});
      const test=(wl,gun)=>{wl.forEach((w,i)=>{for(let j=-1;j<2;j++)B.V[(x+1+i*2)+','+(y+j)]=Object.assign({},w)});B.ver=(B.ver||0)+1;a.stance=a.stance==='standing'?'crouched':'standing';B.lk=B.lkv=null;const L=BOARD.look(B,a,e),n={hit:0,slow:0,stop:0},d=LINK.dry(gun,true)&&L.dry;for(let i=0;i<300;i++){const h=LINK.dmgOf(gun,0);const q=LINK.ask(e,[{dmg:h.dmg,type:'b',ap:h.ap,noap:h.noap,d:10,expo:'full',mat:L.mat,solid:!!L.solid,dry:!!d}]);n[q.out[0].k]++}
        const th=BOARD.odds(Object.assign({},a,{g:Object.assign({},a.g,gun)}),e,L,{n:1}).th,pc=wl.reduce((s,w)=>s*pierce1(gun,0,w),1);wl.forEach((w,i)=>{for(let j=-1;j<2;j++)delete B.V[(x+1+i*2)+','+(y+j)]});return[L.expo,!!L.dry,n,+th.toFixed(2),+pc.toFixed(2)]};
      out.sgDry=test([dry],sg);out.sgDry2=test([dry,dry],sg);out.sgBrick=test([brick],sg);out.sgBoth=test([dry,brick],sg);out.sgDesk=+pierce1(sg,0,desk).toFixed(2);out.rifleDry=test([dry],rf);
      e.sol.player=1;out.playerDry=test([dry],sg);delete e.sol.player;return out}""")
    for k,v in r.items(): print(k,v)
    def must(n,ok):
        global bad
        if not ok: bad=1; print('WRONG',n)
    for k in('sgDry','sgDry2','playerDry'): must(k,r[k][1] and r[k][2]['stop']==0 and r[k][3]==1 and r[k][4]==1)
    for k in('sgBrick','sgBoth'): must(k,r[k][2]['stop']==300 and r[k][3]==0 and r[k][4]==0)
    must('desk',r['sgDesk']==0); print('errors',er); bad=bad or len(er)
sys.exit(1 if bad else 0)
