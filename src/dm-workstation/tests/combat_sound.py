# a player's own sound, with the browser's silence rule left ON like in the real app: button and slider are there, sound runs after a click, and the choice is remembered
#   python3 combat_sound.py <rel>
import sys
src=open('combat_board.py').read().split("    if '--ubgl' in sys.argv:\n        i=0;")[0]
sys.argv=[sys.argv[0],sys.argv[1],'office','0']
src=src.replace("'--autoplay-policy=no-user-gesture-required',","").replace("S.seed=7;S.en=4;","S.seed=7;S.en=4;S.rad=true;")
src+='''
    C="()=>({state:AC&&AC.state,on:SN.on,vol:SN.vol,loud:BUS&&+BUS.o.gain.value.toFixed(2),recordings:Object.keys(BUF).length,beds:LIFE.BD.filter(v=>v.a.gain.value>.001).length,radio:(B.radios||[]).some(r=>r._v),button:!!document.querySelector('#psnd')&&document.querySelector('#psnd').offsetWidth})"
    f=F[0]; g=SH[0]; print('before a click',f.evaluate(C)); f.locator('#c').click(position={'x':300,'y':260}); dm.wait_for_timeout(7000); print('after a click ',f.evaluate(C))
    f.evaluate("()=>{window.__n=0;const o=AC.createBufferSource.bind(AC);AC.createBufferSource=()=>{window.__n++;return o()}}"); H.evaluate("()=>{const e=live('e')[0],a=U.find(isPl);shotSound(e,0);shotSound(a,200)}"); dm.wait_for_timeout(1500); print('the DM side fires, sounds started on the player side',f.evaluate("()=>__n"))
    f.locator('#psnd input').fill('30'); dm.wait_for_timeout(400); print('slider 30',f.evaluate(C)); f.locator('#psnd button').click(); dm.wait_for_timeout(500); print('off',f.evaluate(C)); print('sheet keeps',g.evaluate("localStorage.getItem('tirium_cb_sound')")); f.locator('#psnd button').click(); dm.wait_for_timeout(900); print('on again',f.evaluate(C)); f.evaluate("()=>1")
    H.evaluate("()=>sndOn(true)"); dm.wait_for_timeout(1500); dm.evaluate("()=>{const s=document.querySelector('[data-w=board] [data-v=who]');document.querySelector('[data-w=board] [data-v=pl]').click()}"); dm.wait_for_timeout(5000)
    Y=[q for q in dm.frames if q.url.startswith('blob:') and q!=H]; print('player view boards',len(Y),'silent',[q.evaluate("()=>typeof NET==='undefined'?'other':[NET.on,SN.on,!AC]") for q in Y]); dm.screenshot(path='/tmp/w/spy.png'); dm.evaluate("()=>document.querySelector('[data-w=board] [data-v=dm]').click()"); dm.wait_for_timeout(500)
    H.evaluate("()=>{window.__l=[];const o=BUS.o,d=o.disconnect.bind(o),c=o.connect.bind(o);o.disconnect=()=>{__l.push('cut');d()};o.connect=x=>{__l.push('on');return c(x)}}"); dm.evaluate("WK.close('board')"); dm.wait_for_timeout(900); dm.evaluate("WK.open('board')"); dm.wait_for_timeout(900); print('window closed and opened again',H.evaluate("()=>__l"))
    g.screenshot(path='/tmp/w/psnd.png'); print('errors',er[:5])
finally: hub.kill()
'''
exec(src)
