# the Loot Menu ticks everybody who is online by itself and its list follows who comes and goes, also while the window is open. usage: loot_players.py <page/dm.html>
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server']); g=b.new_page(viewport={'width':1440,'height':820}); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300])); g.route(lambda u:u.startswith('http'),lambda r:r.abort()); g.goto('file://'+sys.argv[1],wait_until='domcontentloaded',timeout=120000); g.wait_for_timeout(2500); g.keyboard.press('x'); g.wait_for_timeout(1500)
    g.evaluate("()=>{window.P=[];window.SENT=[];const s0=mgSendTo;mgSendTo=(c,m)=>{SENT.push(c+':'+m.type);return s0(c,m)};mgGet=async()=>({inboxN:mgS().inboxN,delivN:mgS().delivN,now:1e6,peers:P.map(q=>({cid:q[0],name:q[1],last:q[2]?1e6:0})),pending:{},ips:[],port:47300,deliv:[],inbox:[]});const L=lmS();L.to={old1:1,old2:1};save();WK.open('lm')}"); g.wait_for_timeout(1000)
    st="()=>[...document.querySelectorAll('[data-lmto]')].map(c=>c.parentNode.textContent.trim()+(c.checked?' ON':' off'))"; op="()=>{const b=document.querySelector('[data-act=lmopen]');return b?!b.disabled:'open'}"
    print('nobody yet',g.evaluate(st),'left over',g.evaluate("()=>Object.keys(lmS().to)"))
    g.evaluate("()=>{P=[['c1','Nender',1],['c2','Marrow',1],['c3','Brick',0]];return mgTick()}"); g.wait_for_timeout(600); print('two online, one away',g.evaluate(st),'ticked',g.evaluate("()=>Object.keys(lmS().to)"))
    g.evaluate("()=>{lmS().items.push({id:'i1',f:lmS().fields[0].id,x:0,y:0,w:1,h:1,lbl:'Test',spec:{}});lmDialog()}"); print('can open',g.evaluate(op))
    g.evaluate("()=>document.querySelector('[data-lmto=c2]').click()"); g.wait_for_timeout(300); g.evaluate("()=>{P[2][2]=1;return mgTick()}"); g.wait_for_timeout(600); print('Marrow unticked, Brick comes',g.evaluate(st))
    g.evaluate("()=>{SENT.length=0;ACT.lmopen()}"); g.wait_for_timeout(500); print('opened, sent to',g.evaluate("()=>SENT")); g.evaluate("()=>{SENT.length=0;P.push(['c4','Late',1]);return mgTick()}"); g.wait_for_timeout(600); print('somebody joins late',g.evaluate(st),g.evaluate("()=>SENT"))
    g.evaluate("()=>{ACT.lmclose();ACT.lmclose()}"); g.wait_for_timeout(400); print('closed',g.evaluate(st)); g.screenshot(path='/tmp/loot_players.png')
    g.evaluate("()=>{P=[];return mgTick()}"); g.wait_for_timeout(300); g.evaluate("()=>{WK.open('loot')}"); g.wait_for_timeout(700); gs="()=>{const b=document.querySelector('[data-gtobox]');return b?b.textContent:'no list'}"; print('gifts',g.evaluate(gs)); g.evaluate("()=>{P=[['c1','Nender',1]];return mgTick()}"); g.wait_for_timeout(600); print('   ',g.evaluate(gs)); print('errors',er)
