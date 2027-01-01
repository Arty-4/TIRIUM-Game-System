# how many pieces of a grenade hit, and how protection (grace) softens a blast. usage: combat_blast.py <page/dm.html>
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server']); er=[]; g=b.new_page(viewport={'width':1440,'height':820}); g.on('pageerror',lambda e:er.append(str(e)[:200])); g.route(lambda u:u.startswith('http'),lambda r:r.abort()); g.goto('file://'+sys.argv[1],wait_until='domcontentloaded',timeout=120000); g.wait_for_timeout(2500); g.keyboard.press('x'); g.wait_for_timeout(1500); g.evaluate("WK.open('board')"); g.wait_for_timeout(5000)
    H=[f for f in g.frames if f.url.startswith('blob:')][-1]; H.evaluate("()=>{S.lay='office';S.seed=7;S.en=4;newFight();$('#play').click()}"); g.wait_for_timeout(5500); H.evaluate("()=>INI.click('go')"); g.wait_for_timeout(1500)
    for r in H.evaluate("""async()=>{const out=[],e=U.filter(q=>q.side==='e'),pl=U.filter(isPl),foe=e[0];const mk=(k,o)=>Object.assign({k:'frag',def:'frag',name:'M67 Frag Grenade',dice:'2d6',full:3,out:8,type:'sh',ap:null,rng:14},o);
      const old=[now,wait];let asked=0;const ld=LOG=>0;
      const run1=async(L,thrower,cfg,d,n)=>{Object.assign(DM,cfg);const r={down:0,lost:0,parts:{},left:0,none:0};const B0=blow;const A=LINK.ask;let last=null;LINK.ask=(t,h)=>{const q=A(t,h);last=q;return q};
        for(let i=0;i<n;i++){const t=L[i%L.length];t.gr={v:cfg.v0==null?100:cfg.v0,st:0,why:''};const s=JSON.stringify(t.sol.st),h=t.hp;U.forEach(q=>{if(q!==t&&q!==thrower)q.gone0=q.gone,q.gone=true});let c=[t.x,t.y];if(d)for(const[a,b]of[[d,0],[-d,0],[0,d],[0,-d]]){const x=t.x+a,y=t.y+b;if(B.in(x,y)&&!B.at(x,y)&&!isVoid(x,y)&&open(t,x,y)){c=[x,y];break}}
          last=null;const tg=thrower===t?null:thrower;const g0=thrower.gone;if(thrower!==t)thrower.gone=true;await blow(mk(),c,thrower);thrower.gone=g0;const hit=last?last.hits.length:0;r.parts[hit]=(r.parts[hit]||0)+1;if(t.hp<=0)r.down++;r.lost+=Object.values(t.sol.st.limbs).filter(l=>l.cur<=0).length;r.left+=t.gr.v;t.hp=h;t.dead=false;Object.assign(t.sol.st,JSON.parse(s));LINK.show(t);t.stance='standing';U.forEach(q=>{if(q!==t&&q!==thrower)q.gone=q.gone0})}
        LINK.ask=A;return JSON.stringify({down:r.down+'/'+n,lostEach:+(r.lost/n).toFixed(2),protectionAfter:Math.round(r.left/n),pieces:r.parts})};
      const D0=Object.assign({},DM),g={down:'grace',give:'normal',then:'let',last:'',maxd:'0',wait:'1',diff:'hard',full:false};S.contact=true;
      out.push('enemy at the feet   '+await run1(e,pl[0],g,0,80));out.push('enemy 3 SP away     '+await run1(e,pl[0],g,3,60));out.push('enemy 6 SP away     '+await run1(e,pl[0],g,6,60));
      out.push('player, 100% grace  '+await run1(pl,foe,g,0,60));out.push('player, 40% grace   '+await run1(pl,foe,Object.assign({v0:40},g),0,60));out.push('player, grace gone  '+await run1(pl,foe,Object.assign({v0:10},g),0,60));out.push('player, squad mate threw, 100% '+await run1([pl[1]],pl[0],Object.assign({v0:100},g),0,30));
      Object.assign(DM,D0);return out}"""): print(r)
    print('errors',er)
