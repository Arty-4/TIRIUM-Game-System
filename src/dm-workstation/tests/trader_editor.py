from playwright.sync_api import sync_playwright
import subprocess,time,os
os.environ['TIRIUM_HOME']='/tmp/tirhome'; subprocess.run('rm -rf /tmp/tirhome/dm-hardcopy',shell=True)
hub=subprocess.Popen(['hubtest/hub','dm.html','ws/import.html'],stdout=subprocess.DEVNULL); time.sleep(1.2)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1500,'height':880}); er=[]; g.set_default_timeout(8000)
    g.on('pageerror',lambda e:er.append(str(e)[:300])); E=g.evaluate; W=g.wait_for_timeout; g.route(lambda u:u.startswith('https://'),lambda r:r.abort())
    g.goto('http://127.0.0.1:47312/',wait_until='domcontentloaded'); W(1200); g.keyboard.press('x'); W(4500)
    E("WK.openApp('traders')") if E("!!WK.GRP.traders") else E("WK.open('trd')"); W(2500); E("(()=>{const w=document.querySelector('.wk.front [data-do=max]');w&&w.click()})()"); W(700)
    f=[x for x in g.frames if x.parent_frame and x.evaluate("!!document.getElementById('lbar')")][0]; F=f.evaluate
    print('size',F("innerWidth+'x'+innerHeight"),'mode',F("LE.mode"),F("CUR.name"))
    g.screenshot(path='l1_walk.png')
    # rename in place
    f.click('#apName'); g.keyboard.type('Wrenna fox'); g.keyboard.press('Enter'); W(300); print('name',F("CUR.name+'|'+$('mn').textContent+'|'+$('lpick').selectedOptions[0].text"),'still walk-up',F("!open"))
    W(600); f.click('#lun'); W(300); print('undo',F("CUR.name")); f.click('#lre'); W(200); print('redo',F("CUR.name")); f.click('#lun'); W(200)
    f.click('#lin'); W(400); g.screenshot(path='l2_shop.png')
    # prices
    f.locator('.lprice').first.fill('2000'); W(100); print('price',F("CUR.tabs[selTab].items[0][2]+' '+document.querySelector('.lpay').textContent"))
    f.locator('.lst2 input').first.click(); g.keyboard.press('Control+a'); g.keyboard.type('7'); print('one click moved focus and typed',F("CUR.tabs[selTab].items[0][4]"))
    W(900); f.locator('.lacts button').nth(1).click(); W(300); print('req panel',F("[...document.querySelectorAll('#ed .qe:not(.lhide)')].filter(e=>e.offsetParent).length"))
    f.locator('#ldr [data-ra]').locator('visible=true').first.click(); W(400); g.screenshot(path='l3_req.png'); print('row shows',F("document.querySelector('.it .tag')&&document.querySelector('.it .tag').textContent"))
    # drag row 1 to 3
    n0=F("CUR.tabs[selTab].items.map(x=>x[0])"); a=f.locator('#mb .it .lgrip').nth(0).bounding_box(); c=f.locator('#mb .it .lgrip').nth(2).bounding_box()
    g.mouse.move(a['x']+5,a['y']+6); g.mouse.down(); g.mouse.move(c['x']+5,c['y']+2,steps=6); g.mouse.up(); W(300); print('reorder',n0[:3],'->',F("CUR.tabs[selTab].items.map(x=>x[0]).slice(0,3)"))
    # add from catalogue + blank with catalogue name
    f.click('text=+ Blank listing'); W(200); g.keyboard.type('HK USP .45'); W(300); print('auto price',F("JSON.stringify(CUR.tabs[selTab].items.slice(-1)[0])"))
    f.click('text=+ From the catalogue'); W(500); g.screenshot(path='l4_cat.png'); g.keyboard.press('Escape'); W(200); F("document.querySelectorAll('body>div').forEach(e=>{if(!e.id&&getComputedStyle(e).position==='fixed')e.remove()})")
    F("(()=>{const e=[...document.querySelectorAll('[id]')].filter(e=>/cat/i.test(e.id)&&e.id!=='catdl').map(e=>e.id);return e})()")
    # tabs: add, rename, tasks, talk
    for ty in ['Tasks and jobs','Conversation','Repair shop','Currency exchange','Services']:
        f.click('#tabs .ladd'); W(150); f.click(f'#ctx >> text={ty}'); W(350); print(ty,F("CUR.tabs[selTab].type+' '+CUR.tabs[selTab].name"))
        if 'Tasks' in ty:
            f.click('text=+ Add task'); W(200); g.keyboard.type('Find the van'); f.locator('.lqd textarea').first.fill('Look behind the depot.'); f.click('text=+ Money'); W(200); g.screenshot(path='l5_task.png'); print(F("JSON.stringify(CUR.tabs[selTab].quests)")); f.click('text=Requirements and replies'); W(300); g.screenshot(path='l5b.png')
        if ty=='Conversation':
            f.click('text=+ Add question'); W(200); g.keyboard.type('Who are you?'); f.locator('.lchat .n textarea').fill('Nobody.'); f.click('text=+ Follow-up question'); W(200); g.keyboard.type('Really?'); W(200); g.screenshot(path='l6_talk.png'); print(F("JSON.stringify(CUR.tabs[selTab].talk)"))
        if 'Repair' in ty: f.click('text=What is repaired, and prices'); W(300); g.screenshot(path='l7_rep.png')
    f.locator('#tabs .ltab').first.locator('span').last.click(); W(200); f.locator('#tabs .ltab.a .lce').click(); g.keyboard.press('Control+a'); g.keyboard.type('Guns'); g.keyboard.press('Enter'); print('tab renamed',F("CUR.tabs[0].name"))
    # flip side by dragging
    m=f.locator('#mh').bounding_box(); g.mouse.move(m['x']+380,m['y']+8); g.mouse.down(); g.mouse.move(m['x']+900,m['y']+20,steps=8); g.mouse.up(); W(400); print('side',F("CUR.side")); g.screenshot(path='l8_right.png')
    # dialogue
    f.locator('.lsl').fill('Morning.\nShop is open.'); print('says',F("JSON.stringify(CUR.lines.open)"))
    for k in ['who','scene','look','people','story','map']:
        f.click(f'#ldh [data-p={k}]'); W(300); g.screenshot(path=f'l9_{k}.png')
    n=F("document.querySelectorAll('.lth').length"); print('scenes',n)
    # own scene and layer movement
    from PIL import Image; Image.new('RGB',(1600,900),(30,60,90)).save('/tmp/01back.png'); Image.new('RGBA',(1600,900),(200,60,30,90)).save('/tmp/02front.png')
    f.click('#ldh [data-p=scene]')
    with g.expect_file_chooser() as fc: f.click('text=+ New scene from my pictures')
    fc.value.set_files(['/tmp/02front.png','/tmp/01back.png']); W(700); k0=F("CUR.scene"); F("(()=>{const r=document.querySelectorAll('#ldx input[type=range]')[1];r.value=.5;r.oninput()})()"); f.click('text=Save layer movement'); W(300); print('layer',k0,F("CUR.scene+' '+LAYSETS[CUR.scene].l.map(l=>l[1])"))
    g.screenshot(path='l10_scene.png'); f.click('#lun'); W(200); f.click('#lun'); W(200)
    # try it: nothing sticks
    F("CUR.tabs[0].items.forEach(i=>i[8]=undefined)"); before=F("JSON.stringify(D.traders)"); f.click('[data-m=try]'); W(2600); g.screenshot(path='l11_try.png'); f.click('#apGo'); W(500); F('D.player.w.USD=90000');f.locator('.cart:not([disabled])').first.click(); W(200); f.click('#dealbtn'); W(300); g.screenshot(path='l12_deal.png'); st=F("D.receipts.length+' stock '+CUR.tabs[0].items[0][4]"); f.click('[data-m=edit]'); W(400); print('try: receipts',st,'->',F("D.receipts.length"),'unchanged',before==F("JSON.stringify(D.traders)"))
    # new location, delete, undo
    f.click('#ladd2'); f.click('#ctx >> text=New location'); W(300); f.click('#lin'); W(200); f.locator('.ldesc').fill('A flooded pump room.'); W(200); g.screenshot(path='l13_loc.png'); print('loc',F("CUR.type+' '+CUR.desc")); W(500)
    c=F("D.traders.length"); f.click('#ladd2'); f.click('#ctx >> text=Delete'); W(200); d=F("D.traders.length"); f.click('#lun'); W(200); print('delete/undo',c,d,F("D.traders.length"),F("CUR.desc"))
    # sale from a player survives undo
    f.select_option('#lpick','t1'); W(500); f.click('#lin') if not F("open") else 0; W(200); f.locator('.lprice').nth(1).fill('999'); W(700); q=F("CUR.tabs[0].items[0][4]")
    E("(()=>{const w=[...document.querySelectorAll('iframe')].map(i=>i.contentWindow);const m={tr:1,t:'report',kind:'receipt',r:{tid:'t1',time:'1',trader:'x',lines:[],tt:'',who:'Mason'},stock:[]};window.__m=m;return w.length})()")
    F("window.postMessage({tr:1,t:'report',kind:'receipt',r:{tid:CUR.id,time:'1',trader:CUR.name,lines:[],tt:'',who:'Mason'},stock:[{tab:CUR.tabs[0].id,i:0,d:-1}]},'*')"); W(400); f.click('#lun'); W(200); print('sale kept after undo',q,F("CUR.tabs[0].items[0][4]"),'price back',F("CUR.tabs[0].items[1][2]"))
    f.click('[data-m=all]'); W(400); g.screenshot(path='l14_all.png'); print('all settings: nodes home',F("[!!$('ed').closest('#dm'),!!$('plc').closest('#dm'),!!$('pend').closest('#dm'),document.querySelectorAll('.lhide').length]")); f.click('[data-m=edit]'); W(300)
    W(1200); print('saved in campaign',E("JSON.stringify(TRDM.traders().map(t=>[t.name,t.type,t.tabs[0].name,(t.lines.open||[])[0]]))"))
    for s in ['ws','aero','modern','div','crt']: E(f"WK.setStyle('{s}')"); W(500); g.screenshot(path=f'l15_{s}.png')
    W(1500); g.reload(wait_until='domcontentloaded'); W(1500); g.keyboard.press('x'); W(4000); E("WK.open('trd')"); W(2500); f=[x for x in g.frames if x.parent_frame and x.evaluate("!!document.getElementById('lbar')")][0]; print('after restart',f.evaluate("JSON.stringify(D.traders.map(t=>[t.name,t.desc,t.tabs.length]))"))
    g.set_viewport_size({'width':1180,'height':720}); W(600); f.click('#lin'); W(400); g.screenshot(path='l16_small.png')
    print('errors',er); b.close()
finally: hub.kill()
