from playwright.sync_api import sync_playwright
import subprocess,time,os
from PIL import Image
os.environ['TIRIUM_HOME']='/tmp/tirhome'; subprocess.run('rm -rf /tmp/tirhome/dm-hardcopy',shell=True)
Image.new('RGB',(2400,1350),(40,90,120)).save('/tmp/mybg.png')
hub=subprocess.Popen(['hubtest/hub','dm.html','ws/import.html'],stdout=subprocess.DEVNULL); time.sleep(1.2)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1500,'height':880}); er=[]; g.set_default_timeout(8000)
    g.on('pageerror',lambda e:er.append(str(e)[:300])); E=g.evaluate; W=g.wait_for_timeout; g.route(lambda u:u.startswith('https://'),lambda r:r.abort())
    g.goto('http://127.0.0.1:47312/',wait_until='domcontentloaded'); W(1200); g.keyboard.press('x'); W(4500)
    g.dblclick('.ico[data-app=combat]'); W(300); g.screenshot(path='y_empty.png'); g.click('.wk.front [data-tab=menu]'); W(300); g.screenshot(path='y_sq.png')
    for a,i in (('gen','gen'),('solodlg','solo'),('unitdlg','unit'),('facdlg','fac')):
        g.click(f'[data-w=menu] [data-act={a}]'); W(300); print(a,'opens',E(f"WK.vis('{i}')")); E(f"WK.close('{i}')")
    g.click('[data-w=menu] [data-act=gen]'); W(200); g.click('#modal [data-act=dogen]'); W(400); print('made',E("S.squads.length+' '+WK.vis('squad')")); E("Object.keys(WK.W).forEach(WK.close)")
    E("for(let i=0;i<2;i++){WK.open('gen');ACT.dogen({dataset:{}})}"); W(400); E("Object.keys(WK.W).forEach(WK.close)")
    for s in ['ws','aero','modern','div','crt']:
        E("WK.openApp('display')"); W(200); g.click(f'[data-style={s}]'); W(500); g.screenshot(path=f'y_{s}_set.png'); E("WK.close('disp')")
        E("ACT.open({dataset:{id:S.squads[0].id}})"); W(300); E("WK.openApp('combat')"); W(1700); g.screenshot(path=f'y_{s}_win.png'); E("Object.keys(WK.W).forEach(WK.close)")
        E("WK.setup('combat')"); W(900); g.screenshot(path=f'y_{s}_com.png'); E("WK.setup('trade')"); W(700); g.screenshot(path=f'y_{s}_trd.png'); g.keyboard.press('Control+k'); W(200); E("Object.keys(WK.W).forEach(WK.close)"); W(150); g.screenshot(path=f'y_{s}_start.png'); g.keyboard.press('Escape')
        E("WK.boot(true)"); W(900); g.screenshot(path=f'y_{s}_boot.png'); g.keyboard.press('x'); W(600)
    # own background
    E("WK.setStyle('ws');WK.openApp('display')"); W(200)
    with g.expect_file_chooser() as fc: g.click('[data-do=wall]')
    fc.value.set_files('/tmp/mybg.png'); W(1200); print('pic',E("[document.querySelector('#wk').dataset.pic,getComputedStyle(document.querySelector('#wk-desk')).backgroundImage.slice(0,20)]")); g.screenshot(path='y_pic.png')
    g.select_option('.disp select[data-pref=fit]','contain'); W(150); print('fit',E("getComputedStyle(document.querySelector('#wk-desk')).backgroundSize")); g.select_option('.disp select[data-pref=fit]','cover')
    E("WK.setStyle('modern')"); W(700); E("WK.close('disp')"); g.screenshot(path='y_pic2.png'); g.reload(wait_until='domcontentloaded'); W(3500); print('after restart',E("[document.documentElement.dataset.wk,dmtCur(),document.querySelector('#wk').dataset.pic]"))
    E("WK.openApp('display')"); W(200); g.click('[data-do=unwall]'); W(500); print('removed',E("document.querySelector('#wk').dataset.pic+document.querySelector('#wk').dataset.wall")); print(er); b.close()
finally: hub.kill()
