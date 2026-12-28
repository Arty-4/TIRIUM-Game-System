from playwright.sync_api import sync_playwright
import subprocess,time,threading,json,urllib.request as U,os,io
from PIL import Image,ImageDraw
os.environ['TIRIUM_HOME']='/tmp/tirhome'; os.environ['no_proxy']='127.0.0.1,localhost'
subprocess.run('rm -rf /tmp/tirhome; mkdir -p /tmp/tirhome/assets; if [ -d /tmp/aud/a ]; then ln -s /tmp/aud/a /tmp/tirhome/assets/a; else ln -s /tmp/aud /tmp/tirhome/assets/a; fi',shell=True)
op=U.build_opener(U.ProxyHandler({}))
hub=subprocess.Popen(['hubtest/hub','dm.html','ws/import.html'],stdout=subprocess.DEVNULL); time.sleep(1.5)
PL={'pa':('Mason',51.5007,-0.1246),'pb':('Vale',51.5008,-0.1244),'pc':('Dunn',51.5030,-0.1246)}
got={c:[] for c in PL}; run=[1]
def post(path,b): op.open(U.Request('http://127.0.0.1:47300'+path,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=5).read()
def player(c):
    n,la,lo=PL[c]; ack=0
    post(f'/reply?cid={c}&name={n}',{'type':'tmpos','lat':la,'lon':lo})
    while run[0]:
        try:
            r=json.loads(op.open(f'http://127.0.0.1:47300/poll?cid={c}&name={n}&ack={ack}',timeout=5).read())
            for it in r['items']: got[c].append(it['body']); ack=max(ack,it['seq'])
        except Exception as e: pass
        time.sleep(.5)
def tile(u):
    im=Image.new('RGB',(256,256),(214,205,180) if 'Topo' in u else (92,110,82) if 'Imagery' in u else (200,210,220)); d=ImageDraw.Draw(im); d.rectangle((0,0,255,255),outline=(120,120,110)); d.text((8,8),u.split('/services/')[-1][:34],fill=(0,0,0)); b=io.BytesIO(); im.save(b,'PNG'); return b.getvalue()
urls=[]
try:
  for c in PL: threading.Thread(target=player,args=(c,),daemon=True).start()
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1600,'height':950}); er=[]
    g.on('pageerror',lambda e:er.append(str(e)[:300])); g.on('console',lambda m:er.append('C '+m.text[:200]) if m.type=='error' and 'ERR_' not in m.text and '404' not in m.text else None)
    g.route(lambda u:u.startswith('https://'),lambda r:(urls.append(r.request.url),r.fulfill(body=tile(r.request.url),content_type='image/png'))[1])
    E=g.evaluate; W=g.wait_for_timeout
    g.goto('http://127.0.0.1:47312/',wait_until='domcontentloaded',timeout=120000); W(1500); g.keyboard.press('x'); W(4000)
    print('hub',E("[MG.up,(MG.peers||[]).length]"), E("Object.keys(MG.pp||{})"))
    # real flow: generate two squads through the dialog
    g.dblclick('.ico[data-app=enemies]'); W(300); print('dialog',E("document.querySelector('#modal')?.innerText.slice(0,60)")); g.screenshot(path='u_gen.png')
    g.click('#modal [data-act=dogen]'); W(500); print('after gen',E("[WK.vis('gen'),WK.vis('squad'),S.squads.length,V.view,document.querySelector('[data-w=squad] .wt b').textContent]")); g.screenshot(path='u_squad.png')
    E("WK.open('gen')"); g.click('#modal [data-act=dogen]'); W(300)
    # map
    E("WK.setup('combat')"); W(2500); g.screenshot(path='u_combat0.png')
    print('switcher',E("(()=>{const e=document.querySelector('[data-w=map] .tms-b').getBoundingClientRect();const t=document.elementFromPoint(e.left+10,e.top+10);return t.className})()"))
    n0=len(urls); g.click('[data-w=map] .tms-b'); W(200); opts=E("[...document.querySelectorAll('[data-w=map] .tms-p *')].filter(x=>!x.children.length).map(x=>x.textContent.trim()).filter(Boolean)"); print('layers',opts); g.screenshot(path='u_layers.png')
    E("[...document.querySelectorAll('[data-w=map] .tms-p button,[data-w=map] .tms-p [data-id],[data-w=map] .tms-p div')].filter(x=>/satell|imag/i.test(x.textContent)&&!x.querySelector('button')).pop()?.click()"); W(1500); print('tile kinds',sorted({u.split('/services/')[-1].split('/MapServer')[0] if 'services' in u else u.split('/')[2] for u in urls}))
    E("V.ed.map.setView([51.5015,-0.1245],16,{animate:false})"); W(500)
    # draw AO with the mouse
    r=E("(()=>{const e=document.querySelector('[data-w=map] .tme-map').getBoundingClientRect();return [e.left,e.top,e.width,e.height]})()")
    g.click('[data-w=map] [data-tool=ao]'); g.mouse.move(r[0]+60,r[1]+60); g.mouse.down(); g.mouse.move(r[0]+r[2]-60,r[1]+r[3]-40,steps=10); g.mouse.up(); W(700); print('ao',E("!!S.mission.ao"))
    m0=E("(V.ed.map._mk=1,1)")
    # squads on map + distances
    g.keyboard.press('Escape'); [ (g.locator('[data-ccsq]').nth(i).click(),W(150)) for i in range(2)]
    ids=E("S.squads.map(s=>s.id)")
    for i in ids: g.select_option(f'[data-ccmk="{i}"]','+'); W(400)
    E("(()=>{S.mission.items[0].lat=51.5009;S.mission.items[0].lon=-0.1240;S.mission.items[1].lat=51.5060;S.mission.items[1].lon=-0.1246;S.mission={...S.mission};WK.paint('map',true)})()"); W(800)
    g.click('[data-cc=start]'); W(3500); g.screenshot(path='u_combat.png'); print('counts',{PL[c][0]:len([x for x in got[c] if x.get('type')=='cbsync'][-1]['enemies']) for c in PL}); d=g.evaluate("(()=>{const d=document.getElementById('sbframe').contentDocument;return d.body.innerText.slice(-200)})()")
    last={c:[x for x in got[c] if x.get('type')=='cbsync'][-1:] for c in PL}
    for c in PL: print(PL[c][0],{(e['id'][:0]+e['f'][:8],e['b']) for m in last[c] for e in m['enemies']}, 'inreq' in [x.get('type') for x in got[c]])
    print('state',E("[S.cb.on,inS().on,!!ffqSq,inOrder().length]"))
    # manual override for one player
    g.select_option(f'[data-ccb="pc|{ids[0]}"]','Close'); W(1500); print('override Dunn',{(e['id'][:0]+e['f'][:8],e['b']) for e in [x for x in got['pc'] if x.get('type')=='cbsync'][-1]['enemies']},'Mason',{(e['id'][:0]+e['f'][:8],e['b']) for e in [x for x in got['pa'] if x.get('type')=='cbsync'][-1]['enemies']})
    # players roll, attack squad 2
    for i,c in enumerate(PL): post(f'/reply?cid={c}&name=x',{'type':'inrl','v':15-i})
    en=[x for x in got['pa'] if x.get('type')=='cbsync'][-1]; tg=en['enemies'][-1]
    post('/reply?cid=pa&name=Mason',{'type':'cbatk','rid':'r1','gid':en['gid'],'w':'M4A1','n':3,'tg':[{'tid':tg['id'],'hits':[{'loc':'Thorax','dmg':22}]}]}); W(2500); g.screenshot(path='u_pend.png')
    print('pend',E("S.cb.pend.map(p=>p.who+' '+p.items[0].tn)")); hp=E("id=>{const m=S.squads.flatMap(s=>s.members).find(x=>x.id===id);return JSON.stringify(m).length}",tg['id'])
    g.click('[data-w=combat] [data-act=cbok]'); W(1500); print('approved',E("[S.cb.pend.length,S.cb.log[0]]"),[x for x in got['pa'] if x.get('type')=='cbres'][-1:])
    cur=E("inS().curId"); g.click('#wk-fight [data-cc=next]'); W(300); print('turn moved',cur!=E("inS().curId"),'PC window popped?',E("WK.vis('cb')"))
    # map drag smoothness / selection
    before=E("V.ed.map.getCenter().lng"); g.click('[data-w=map] [data-tool=sel]'); r=E("(()=>{const e=document.querySelector('[data-w=map] .tme-map').getBoundingClientRect();return [e.left,e.top,e.width,e.height]})()")
    E("window.__f=[];(function l(t){__f.push(t);requestAnimationFrame(l)})(performance.now())")
    g.mouse.move(r[0]+120,r[1]+90); g.mouse.down()
    for i in range(60): g.mouse.move(r[0]+120+i*14,r[1]+90+i*6)
    sel=E("getSelection().toString().length"); g.mouse.up(); W(300); print('drag moved',before!=E("V.ed.map.getCenter().lng"),'selected text',sel,'worst frame ms',E("Math.round(Math.max(...__f.slice(1).map((t,i)=>t-__f[i])))"))
    # window drag across iframe
    t=g.locator('[data-w=combat] .wt b').bounding_box(); g.mouse.move(t['x']+30,t['y']+6); g.mouse.down(); g.mouse.move(t['x']+400,t['y']+60,steps=15); g.mouse.up(); print('window',E("WK.W.combat.r.map(Math.round)"),E("getSelection().toString().length"),E("!!document.querySelector('.shield')"))
    E("WK.setup('combat')"); g.click('[data-w=combat] [data-cc=end]'); W(1200); print('ended',E("[S.cb.on,inS().on,!!ffqSq]"),[x.get('type') for x in got['pb']][-4:])
    E("WK.setup('trade')"); W(1500); g.screenshot(path='u_trd.png'); print('trader theme',E("document.querySelector('#trdhost iframe').contentDocument?.documentElement.dataset.dmt"))
    E("WK.setup('watch')"); W(1500); g.screenshot(path='u_watch.png')
    g.keyboard.press('Control+k'); W(200); g.screenshot(path='u_start.png'); g.keyboard.type('redact'); W(150); g.keyboard.press('Enter'); W(800); print('intel',E("[WK.vis('intel'),S.intel.tool]"))
    g.click('#wk-tasks [data-task=map]'); g.reload(wait_until='domcontentloaded'); W(1500); g.keyboard.press('x'); W(2500); print('kept',E("[S.squads.length,S.mission.items.length]")); E("WK.open('fac')"); W(500); g.screenshot(path='u_fac.png')
    W(1000); E("HARDCOPY.H.hold={},HARDCOPY.flush(true)"); W(2500); print('errors',er[:8]); b.close()
finally: run[0]=0; hub.kill()
