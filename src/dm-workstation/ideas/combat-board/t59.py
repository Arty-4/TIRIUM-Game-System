import sys
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1500,'height':900}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:500])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(800)
L=sys.argv[1].split(',');seed=int(sys.argv[2]) if len(sys.argv)>2 else 3
for k in L:
    r=g.evaluate("""([k,seed])=>{const o=[];const P=BOARD.GEN.PLACE[k];let bad=0,ms=0;for(let s=1;s<=6;s++){S.lay=k;S.site=Object.assign({},P);S.floors=P.fl||1;S.seed=s*13;S.tries=0;const t=performance.now();newFight();ms=Math.max(ms,performance.now()-t);if(S.seed!==s*13)bad++;
/* every room reachable, doors not walled in */
const st=U.find(u=>u.side==='p'),D=BOARD.reach(Object.assign(Object.create(B),{ai:1}),{x:st.x,y:st.y,side:'z'},99999,new Map());let free=0,cut=0;for(let y=0;y<B.h;y++)for(let x=0;x<B.w;x++){const q=B.at(x,y);if(q&&!q.pass||B.fh&&y%stepY()>=BH()||isVoid(x,y))continue;free++;if(!D.has(y*B.w+x))cut++}o.push(Math.round(100*cut/free)+'%')}
S.seed=seed;newFight();return k+': '+B.w+'x'+BH()+' floors '+(B.nf||1)+' reseeded '+bad+' slowest '+Math.round(ms)+' ms, not reachable '+o.join(' ')+' objects '+B.objs.length}""",[k,seed]); print(r)
    g.evaluate("(()=>{S.fl=0;fit(true);draw()})()"); g.wait_for_timeout(350); g.screenshot(path=f'reg_{k}.png',clip={'x':0,'y':180,'width':1120,'height':700})
print(er[:3]); b.close()
