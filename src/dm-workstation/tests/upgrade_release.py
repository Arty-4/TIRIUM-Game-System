"""Upgrade test from a published version: saves a campaign in the old page, opens it in the new one and lists every difference.
  python3 upgrade_release.py <hub> <old dm.html, taken from the published Mac zip> <new dm.html>
Expected changes: new default traders at the end of the list, their scenes, and Rhodes Island renamed Open Harbour."""
import sys
from playwright.sync_api import sync_playwright
import subprocess,time,os,json,tempfile
T=tempfile.mkdtemp(prefix='up2'); os.environ['TIRIUM_HOME']=T+'/home'; os.mkdir(T+'/home')
HUB,OLD,NEW=map(os.path.abspath,sys.argv[1:4])
def run(page,fn):
    hub=subprocess.Popen([HUB,page,'x'],stdout=subprocess.DEVNULL); time.sleep(1.5)
    try:
        with sync_playwright() as p:
            c=p.chromium.launch_persistent_context(T+'/prof',executable_path='/usr/bin/google-chrome',viewport={'width':1500,'height':880}); g=c.pages[0]; er=[]
            g.on('pageerror',lambda e:er.append(str(e)[:250])); g.route(lambda u:u.startswith('https://'),lambda r:r.abort()); g.goto('http://127.0.0.1:47312/',wait_until='domcontentloaded',timeout=90000); g.wait_for_timeout(3000); g.keyboard.press('x'); g.wait_for_timeout(5500); fn(g); print(os.path.basename(page),'errors',er); g.wait_for_timeout(2500); c.close()
    finally: hub.kill(); hub.wait()
ALL="(()=>({S:JSON.parse(JSON.stringify(S)),T:JSON.parse(JSON.stringify(TRDM.traders())),sc:Object.keys(TRDM.T.scenes||{}).sort(),ls:Object.keys(localStorage).sort()}))()"
def fr(g): return [x for x in g.frames if x.parent_frame and x.evaluate("typeof D!=='undefined'&&!!D.traders")][0]
def seed(g):
    global a; E=g.evaluate
    for i in range(3): E("(()=>{V.view='menu';ACT.gen({dataset:{}});document.querySelector('[data-act=dogen]').click()})()"); g.wait_for_timeout(500)
    E("""(()=>{S.squads[0].name='RHODES ISLAND Patrol 9';S.squads[0].faction='pu_undertow';S.squads[1].name='Bravo renamed';S.squads[2].members[0].name='Named Guy';
     S.mission={center:[59.9,30.3],ao:[[59.8,30.2],[59.95,30.4]],items:[{id:'a',k:'mk',t:'hostile',lat:59.9,lon:30.3,label:'OBJ'}]};
     mgS().contacts.unshift({id:'c1',kind:'name',label:'Boss',pfp:'',org:{sel:'def:undertow',name:'',logo:''}},{id:'c2',kind:'name',label:'Mine',pfp:'',org:{sel:'custom',name:'My Org',logo:'data:x'}});save()})()""")
    E("WK.open('trd')"); g.wait_for_timeout(3000); f=fr(g)
    f.evaluate("""(()=>{const t=D.traders[0];t.name='Wren Custom';t.tabs[0].items[0][2]=4321;LAYSETS.my_x={name:'Scene: mine',w:10,h:10,l:[['data:image/gif;base64,R0lGODlhAQABAAAAACw=',1]]};t.scene='my_x';D.traders[2].tabs[0].name='Renamed tab';D.traders.push(Object.assign(newTrader(),{name:'Brand New'}));H.dirty()})()"""); g.wait_for_timeout(1500)
    E("TRDM.moveTo(TRDM.traders()[0].id,59.93,30.31,true)"); g.wait_for_timeout(3000); a=E(ALL); print('2.0.0 campaign:',[s['name'] for s in a['S']['squads']],[(t['name'],t.get('live')) for t in a['T']])
def diff(x,y,p=''):
    if type(x)!=type(y): return [(p,str(x)[:60],str(y)[:60])]
    if isinstance(x,dict): return [d for k in sorted(set(x)|set(y)) for d in (diff(x[k],y[k],p+'.'+k) if k in x and k in y else [(p+'.'+k,'added' if k in y else 'MISSING',str(y.get(k,''))[:50])])]
    if isinstance(x,list): return ([(p,'length',len(x),len(y))] if len(x)!=len(y) else [])+[d for i,(m,n) in enumerate(zip(x,y)) for d in diff(m,n,p+'[%d]'%i)]
    return [] if x==y else [(p,str(x)[:60],str(y)[:60])]
def after(g):
    global b; b=g.evaluate(ALL); print('traders now',[(t['name'],t.get('live')) for t in b['T']]); print('changes to saved data:',diff({k:a[k] for k in('S','ls','sc')},{k:b[k] for k in('S','ls','sc')})); print('changes to his traders:',diff(a['T'],b['T'][:len(a['T'])]))
    print('contact shows',g.evaluate("mgOrgOf({org:'def:undertow'}).name")); g.evaluate("WK.open('trd')"); g.wait_for_timeout(3000); f=fr(g); print('editor opens on',f.evaluate("[CUR.name,CUR.scene,CUR.live,CUR.lat,CUR.tabs[0].items[0][2]]")); g.screenshot(path=T+'/upgrade.png')
def again(g): c=g.evaluate(ALL); print('second start changes:',diff(b,c))
def back(g): c=g.evaluate(ALL); print('2.0.0 reads it back: traders',len(c['T']),'changes',diff(b['T'],c['T'])[:4],diff(b['S'],c['S'])[:4])
run(OLD,seed); run(NEW,after); run(NEW,again); run(OLD,back)
