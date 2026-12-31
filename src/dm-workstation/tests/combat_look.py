# the board follows the Dashboard's sheet color, pointer size and pointer choice. usage: combat_look.py <build folder>
import os,sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1400,'height':860}); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.route(lambda u:u.startswith('https://'),lambda r:r.abort())
    g.goto('file://'+os.path.abspath(sys.argv[1]+'/page/dm.html')+'',wait_until='domcontentloaded'); g.wait_for_timeout(1500); g.keyboard.press('x'); g.wait_for_timeout(3000); g.evaluate("WK.open('board')"); g.wait_for_timeout(5000)
    f=[x for x in g.frames if x.url.startswith('blob:')][-1]
    C="()=>{const s=getComputedStyle(document.body).cursor.replace(/data:[^)\"]+/g,'PNG');return s.slice(0,110)}"; CB="()=>{const s=getComputedStyle(document.getElementById('c')).cursor.replace(/data:[^)\"]+/g,'PNG');return [s.slice(0,110),P,getComputedStyle(document.body).getPropertyValue('--p')]}"
    for q in ('snd','more'): g.click('[data-w=board] [data-k='+q+']'); g.wait_for_timeout(1500)
    print('sound',g.inner_text('[data-w=board] [data-k=snd]'),'options',g.inner_text('[data-w=board] [data-k=menu]')[:60].replace('\n',' | ')); g.click('[data-w=board] [data-k=more]')
    for st in ('ws','aero','div','crt','modern'):
        g.evaluate("s=>WK.setStyle(s)",st); g.wait_for_timeout(700); print(st,g.evaluate(C),'| board',f.evaluate(CB))
    g.evaluate("WK.setStyle('sheet')")
    for t in ('oberon','onyx','bastion'):
        g.evaluate("t=>WK.setTone(t)",t); g.wait_for_timeout(1200); print(t,g.evaluate(C),'| board',f.evaluate(CB)); g.screenshot(path=f'/tmp/t_{t}.png')
    g.evaluate("WK.openApp('display')"); g.wait_for_timeout(500); g.locator('#wk-cs').scroll_into_view_if_needed(); g.locator('#wk-cs').fill('50'); g.wait_for_timeout(900); print('50%',g.evaluate(C),'| board',f.evaluate(CB)[0]); g.screenshot(path='/tmp/t_set.png')
    g.click('.disp [data-pref=cur][value="0"]'); g.wait_for_timeout(900); print('own',g.evaluate(C),'| board',f.evaluate(CB)[0]); g.click('.disp [data-pref=cur][value="1"]'); g.wait_for_timeout(500)
    g.reload(wait_until='domcontentloaded'); g.wait_for_timeout(4000); print('kept',g.evaluate("[WK.P.cs,WK.P.tone,WK.P.style]"),er[:4]); b.close()
