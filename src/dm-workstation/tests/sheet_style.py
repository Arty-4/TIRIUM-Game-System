# The Character Sheet style: every desktop app in it, its seven colors, its pointers, and that they survive a restart
from playwright.sync_api import sync_playwright
import subprocess,time,os
os.environ['TIRIUM_HOME']='/tmp/tirhome'; subprocess.run('rm -rf /tmp/tirhome/dm-hardcopy',shell=True)
hub=subprocess.Popen(['hubtest/hub','dm.html','ws/import.html'],stdout=subprocess.DEVNULL); time.sleep(1.2)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1500,'height':880}); er=[]; g.set_default_timeout(8000)
    g.on('pageerror',lambda e:er.append(str(e)[:300])); E=g.evaluate; W=g.wait_for_timeout; g.route(lambda u:u.startswith('https://'),lambda r:r.abort())
    g.goto('http://127.0.0.1:47312/',wait_until='domcontentloaded'); W(1200); g.keyboard.press('x'); W(4000)
    E("for(let i=0;i<2;i++){WK.open('gen');ACT.dogen({dataset:{}})}"); W(400); E("Object.keys(WK.W).forEach(WK.close)")
    E("WK.openApp('display')"); W(200); g.click('[data-style=sheet]'); W(700); g.screenshot(path='z_set.png')
    ptr=lambda q,f='document':E(f"(()=>{{const e=({f}).querySelector('{q}');return e?getComputedStyle(e).cursor.replace(/data:[^)\"]+/g,'PNG').slice(0,70):'none'}})()")
    print('pointers',ptr('body'),'|',ptr('.wt'),'|',ptr('.ico'),'|',ptr('.disp button'),'|',ptr('.r-se'))
    g.click('[data-tone=onyx]'); W(300); print('red',E("getComputedStyle(document.documentElement).getPropertyValue('--sp')+' '+getComputedStyle(document.querySelector('.wk.front')).borderTopColor")); g.screenshot(path='z_red.png'); g.click('[data-tone=chimera]'); W(300)
    g.click('.disp [data-pref=cur][value="0"]'); W(150); print('own pointer',ptr('body')); g.click('.disp [data-pref=cur][value="1"]'); W(150); print('back',ptr('body')[:20]); E("WK.close('disp')")
    E("ACT.open({dataset:{id:S.squads[0].id}})"); W(300); E("WK.openApp('combat')"); W(1700); g.screenshot(path='z_win.png'); E("Object.keys(WK.W).forEach(WK.close)")
    for k in ['combat','trade']: E(f"WK.setup('{k}')"); W(1500); g.screenshot(path=f'z_{k}.png')
    E("Object.keys(WK.W).forEach(WK.close)")
    for k in E("WK.GRP.map(x=>x[0])"):
        E(f"WK.openApp('{k}')"); W(700); E("(()=>{const w=document.querySelector('.wk.front');if(w)w.style.cssText+=';left:40px;top:20px;width:1380px;height:770px'})()"); W(400); g.screenshot(path=f'z_app_{k}.png'); E("Object.keys(WK.W).forEach(WK.close)")
    g.keyboard.press('Control+k'); W(200); g.screenshot(path='z_start.png'); g.keyboard.press('Escape')
    E("WK.boot(true)"); W(900); g.screenshot(path='z_boot.png'); g.keyboard.press('x'); W(700)
    E("WK.setTone('bastion')"); W(600); g.reload(wait_until='domcontentloaded'); W(3500); print('settings stick',E("""(()=>{WK.openApp('display');const L=document.querySelectorAll('[data-pref=click]');L[1].click();return WK.P.click+' '+(document.querySelectorAll('[data-pref=click]')[1].checked)})()""")); print('after restart',E("[document.documentElement.dataset.wk,dmtCur(),getComputedStyle(document.documentElement).getPropertyValue('--sp')]"))
    print(er); b.close()
finally: hub.kill()
