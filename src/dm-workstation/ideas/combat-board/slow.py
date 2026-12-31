import sys
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); x=b.new_context(viewport={'width':1400,'height':850}); g=x.new_page(); src=open('/home/claude/cb/gfx.js').read()
src=src.replace("function whole(){","function whole(){(window.WH=window.WH||[]).push([!L?'none':L.z!==cam.z?'zoom':L.s!==sig()?'sig '+L.s.split(',').map((v,i)=>v===sig().split(',')[i]?'':i).filter(String).join('/'):'move',new Error().stack.split('\\n').slice(2,5).map(s=>(s.match(/at (\\S+)/)||[])[1]).join('<')].join(' '));")
g.route('**/gfx.js',lambda r:r.fulfill(body=src,content_type='text/javascript'))
g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(900); x.new_cdp_session(g).send('Emulation.setCPUThrottlingRate',{'rate':4})
print(g.evaluate("""async k=>{const W=ms=>new Promise(r=>setTimeout(r,ms));$('#setup').hidden=true;S.lay=k;const P=BOARD.GEN.PLACE[k];if(P){S.site=Object.assign({},P);S.floors=P.fl||1}S.seed=8;S.fac='ru';S.en=0;newFight();fit();const LT=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>LT.push(Math.round(e.duration)))).observe({entryTypes:['longtask']});window.WH=[];watch(true);await W(14000);const C={};WH.forEach(q=>C[q]=(C[q]||0)+1);return JSON.stringify(C)+'\\nlong tasks '+LT.length+': '+LT.sort((a,b)=>b-a).slice(0,25)+' q'+GFX.q()}""",sys.argv[1])); b.close()
