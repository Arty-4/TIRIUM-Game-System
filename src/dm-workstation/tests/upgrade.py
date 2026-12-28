from playwright.sync_api import sync_playwright
import subprocess,time,os,json,glob,tempfile
T=tempfile.mkdtemp(prefix='dmup'); os.environ['TIRIUM_HOME']=T+'/home'; os.mkdir(T+'/home')
def run(page,fn):
    hub=subprocess.Popen(['hubtest/hub',page,'x'],stdout=subprocess.DEVNULL); time.sleep(1.5)
    try:
        with sync_playwright() as p:
            c=p.chromium.launch_persistent_context(T+'/prof',executable_path='/usr/bin/google-chrome',viewport={'width':1500,'height':880}); g=c.pages[0]; er=[]
            g.on('pageerror',lambda e:er.append(str(e)[:250])); g.route(lambda u:u.startswith('https://'),lambda r:r.abort()); g.goto('http://127.0.0.1:47312/',wait_until='domcontentloaded',timeout=90000); g.wait_for_timeout(3000); g.keyboard.press('x'); g.wait_for_timeout(5000); fn(g); print(page,'errors',er); g.wait_for_timeout(1500); c.close()
    finally: hub.kill(); hub.wait()
SUM="""(()=>({squads:S.squads.map(s=>s.name+':'+s.members.length),mission:S.mission&&S.mission.items.length,ao:!!(S.mission&&S.mission.ao),npcs:(S.npcs||[]).length,tr:TRDM.traders().map(t=>[t.name,t.live,t.lat,(t.tabs[0].items||[]).length,((t.tabs[0].items||[])[0]||[])[2]]),scenes:Object.keys(TRDM.T.scenes||{}).filter(k=>/^my_/.test(k))}))()"""
def seed(g):
    E=g.evaluate
    for i in range(3): E("(()=>{V.view='menu';render();ACT.gen({dataset:{}});document.querySelector('[data-act=dogen]').click()})()"); g.wait_for_timeout(400)
    E("(()=>{S.squads[1].name='Bravo renamed';S.mission={center:[51.5,-0.12],ao:[[51.49,-0.13],[51.51,-0.11]],items:[{id:'a',k:'mk',t:'hostile',lat:51.5,lon:-0.12,label:'OBJ'}]};save();V.view='trd';render()})()"); g.wait_for_timeout(2500)
    f=[x for x in g.frames if x.parent_frame and x.evaluate("typeof D!=='undefined'&&!!D.traders")][0]
    f.evaluate("(()=>{const t=D.traders[0];t.name='Wren Custom';t.tabs[0].items[0][2]=4321;LAYSETS.my_x={name:'Scene: mine',w:10,h:10,l:[['data:image/gif;base64,R0lGODlhAQABAAAAACw=',1]]};t.scene='my_x';D.traders.push(Object.assign(newTrader(),{name:'Brand New'}));H.dirty()})()"); g.wait_for_timeout(1500); E("TRDM.moveTo(TRDM.traders()[0].id,51.5,-0.1,true)"); g.wait_for_timeout(2500)
    global a; a=E(SUM); print('before',json.dumps(a))
def after(g):
    b=g.evaluate(SUM); print('after update identical:',b==a, '' if b==a else json.dumps(b)); g.evaluate("WK.open('trd')"); g.wait_for_timeout(2500); g.screenshot(path='up.png')
    f=[x for x in g.frames if x.parent_frame and x.evaluate("!!document.getElementById('lbar')")][0]; print('editor shows',f.evaluate("[CUR.name,CUR.scene,CUR.live]")); print('title',g.title(),'beta words',g.evaluate("/\\bbeta\\b/i.test(document.querySelector('#wk').innerText)")); g.evaluate("WK.openApp('display')"); g.wait_for_timeout(300); g.screenshot(path='up2.png'); print('import option gone',g.evaluate("!document.querySelector('[data-do=imp1]')"))
def back(g):
    b=g.evaluate(SUM); print('old version still reads it:',b==a, '' if b==a else json.dumps(b))
run('base.html',seed); run('dm.html',after); run('dm.html',lambda g:print('second start identical:',g.evaluate(SUM)==a)); run('base.html',back); print('hard copy',[ (os.path.basename(f),os.path.getsize(f)) for f in glob.glob(T+'/home/dm-hardcopy/latest/*')])
