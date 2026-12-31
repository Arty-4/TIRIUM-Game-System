# both versions out of the one page: identical to their own files, load time, and the switch with the Mac app's "put start-up data back" behaviour
import subprocess,time,os,tempfile,json
from playwright.sync_api import sync_playwright
import sys
if len(sys.argv)<3: sys.exit('usage: legacy_switch.py <hub> <page folder with dm.html, desktop.html and base.html>')
HUB,P=sys.argv[1],sys.argv[2].rstrip('/')+'/'; os.environ['TIRIUM_HOME']=tempfile.mkdtemp(prefix='dual'); hub=subprocess.Popen([HUB,P+'dm.html','x'],stdout=subprocess.DEVNULL); time.sleep(1.5)
U='http://127.0.0.1:47312/'; OUT=tempfile.mkdtemp()+'/'; p=sync_playwright().start(); T=tempfile.mkdtemp()
c=p.chromium.launch_persistent_context(T,executable_path='/usr/bin/google-chrome',viewport={'width':1500,'height':880}); g=c.pages[0]; er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.route(lambda x:x.startswith('https://'),lambda r:r.abort())
SIG="""(()=>{const h=s=>{let x=2166136261;for(let i=0;i<s.length;i+=7){x^=s.charCodeAt(i);x=Math.imul(x,16777619)}return s.length+':'+(x>>>0)};return [...document.scripts].filter(s=>!s.src).map(s=>h(s.textContent)).join()+' | '+[...document.querySelectorAll('style')].filter(s=>!s.id||!/dmt/.test(s.id)).map(s=>h(s.textContent)).join()})()"""
try:
    t0=time.time(); g.goto(U,wait_until='load',timeout=90000); print('desktop load %.1fs'%(time.time()-t0)); a=g.evaluate(SIG)
    g.wait_for_timeout(2000); g.keyboard.press('x'); g.wait_for_timeout(5000)
    print(er, g.evaluate("[...document.body.children].map(e=>e.tagName+'#'+e.id+' '+(e.type||'')+' '+e.textContent.length).join(', ')")[:1500]);print('mode',g.evaluate("[__UI,typeof WK,document.querySelectorAll('.ico').length].join()"))
    # Mac: from here on every load first puts back the data read at start-up
    D=g.evaluate("JSON.stringify(Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage[k]])))")
    c.add_init_script("(()=>{if(window.top!==window)return;const D="+D+";for(const k in D)if(localStorage[k]!==D[k])localStorage[k]=D[k]})()")
    g.evaluate("(()=>{for(let i=0;i<3;i++){V.view='menu';ACT.gen({dataset:{}});document.querySelector('[data-act=dogen]').click()}S.squads[0].name='Kept squad';save()})()"); g.wait_for_timeout(1500)
    g.evaluate("WK.open('disp')"); g.wait_for_timeout(1200); g.locator('[data-do=legacy]').scroll_into_view_if_needed(); g.screenshot(path=OUT+'sw1.png'); g.click('[data-do=legacy]'); g.wait_for_timeout(9000)
    print('after switch:',g.evaluate("[__UI,typeof WK,S.squads.map(s=>s.name).join('/'),window.name.length].join(' | ')")); b=g.evaluate(SIG); g.screenshot(path=OUT+'leg1.png')
    g.evaluate("S.squads[1].name='Renamed in legacy';save();1"); g.evaluate("location.hash=''"); g.click('#dmt-btn'); g.wait_for_timeout(400); g.screenshot(path=OUT+'leg2.png')
    g.evaluate("ACT.trdview?ACT.trdview():0"); g.wait_for_timeout(3500); f=[x for x in g.frames if x.parent_frame and x.evaluate("typeof D!=='undefined'&&!!D.traders")][0]; print('legacy traders',f.evaluate("D.traders.map(t=>t.name).join()"),'live editor',f.evaluate("typeof LE")); f.evaluate("(()=>{CUR=D.traders.find(t=>t.id==='t9');renderDM()})()"); g.wait_for_timeout(1500); g.screenshot(path=OUT+'leg3.png')
    f.evaluate("(()=>{CUR.markup=33;H.dirty()})()")
    if not g.is_visible('#dmt-menu'): g.click('#dmt-btn')
    g.click('text=Go to the updated Dashboard'); g.wait_for_timeout(9000); g.keyboard.press('x'); g.wait_for_timeout(4000)
    print('back:',g.evaluate("[__UI,typeof WK,S.squads.map(s=>s.name).join('/')].join(' | ')"),'boris markup',g.evaluate("TRDM.traders().find(t=>t.id==='t9').markup"))
    # the switch was interrupted: never carry on with old data
    g.evaluate("sessionStorage.setItem('tirium_keep','5');window.name='';location.reload()"); g.wait_for_timeout(4000); print('interrupted:',g.evaluate("document.body.innerText.slice(0,90)"),g.evaluate("typeof S"))
    print('errors',er)
finally: c.close(); hub.kill(); hub.wait()
# compare with the stand-alone files
for nm,f,sig in(('desktop','desktop.html',a),('legacy','base.html',b)):
    hub=subprocess.Popen([HUB,P+f,'x'],stdout=subprocess.DEVNULL); time.sleep(1.5); br=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=br.new_page(viewport={'width':1500,'height':880}); g.route(lambda x:x.startswith('https://'),lambda r:r.abort()); t0=time.time(); g.goto(U,wait_until='load',timeout=90000); dt=time.time()-t0; s=g.evaluate(SIG); 
    A,B=sig.split(' | ')[0].split(','),s.split(' | ')[0].split(','); print(nm,'own file load %.1fs'%dt,'scripts',len(B),'missing',[x for x in B if x not in A],'extra',[x for x in A if x not in B],'styles same',sig.split(' | ')[1]==s.split(' | ')[1]); br.close(); hub.kill(); hub.wait()
