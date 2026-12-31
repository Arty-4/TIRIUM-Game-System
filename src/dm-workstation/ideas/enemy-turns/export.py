# real squads out of the real generator, for the test fights; also every faction's fighting style
import json,os,subprocess,tempfile,time
from playwright.sync_api import sync_playwright
os.environ['TIRIUM_HOME']=tempfile.mkdtemp(); hub=subprocess.Popen(['/home/claude/kit/hub','/home/claude/rel3/page/dm.html','x'],stdout=subprocess.DEVNULL); time.sleep(1.5)
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(); g.route(lambda u:u.startswith('https://'),lambda r:r.abort()); g.goto('http://127.0.0.1:47312/',timeout=90000); g.wait_for_timeout(2500); g.keyboard.press('x'); g.wait_for_timeout(2500)
try:
  r=g.evaluate("""()=>{window.save=()=>{};const o={fac:allFactions().map(f=>({id:f.id,name:f.name,group:f.group,floor:f.skillFloor||'',typeset:f.typeset||'',inf:!!f.infected,types:Object.keys(facTypes(f)),blurb:(f.blurb||'').slice(0,160)})),sq:{}};
 const thin=m=>({id:m.id,name:m.name,role:m.role,label:m.label,skill:m.skill,infected:m.infected,burst:m.burst,claw:m.claw,evasion:m.evasion,atk:m.atk,move:m.move,vit:m.st.totalVitality,arm:m.st.baseArmor,med:m.med,nades:m.nades,pri:m.pri,sec:m.sec,sling:m.sling,melee:m.melee});
 const keep=S.squads.slice();
 for(const f of allFactions())for(const sk of SKILL_KEYS)for(const ty of (f.infected||f.typeset==='civ'?Object.keys(facTypes(f)).slice(0,3):['patrol','guard','assault','cell','sniper','recon','checkpoint','heavy'])){if(f.infected&&sk!=='regular')continue;const q=genSquad(f.id,ty,ty==='sniper'?3:7,sk);o.sq[f.id+'|'+sk+'|'+ty]={name:q.name,faction:f.id,type:q.type,skill:q.skill,typeName:q.typeName,members:q.members.map(thin)}}
 S.squads=keep;o.nadeKinds=[...new Set(Object.values(o.sq).flatMap(q=>q.members.flatMap(m=>(m.nades||[]).map(n=>n.name))))];o.rates=[...new Set(Object.values(o.sq).flatMap(q=>q.members.flatMap(m=>[m.pri,m.sec].filter(Boolean).map(n=>n.firerate))))];o.ranges=[...new Set(Object.values(o.sq).flatMap(q=>q.members.flatMap(m=>[m.pri,m.sec].filter(Boolean).map(n=>n.range))))];o.bands=RANGE_BANDS;o.rofFn=String(parseMaxRoF);o.disFn=String(computeRangeDisadvantageSteps);return o}""")
except Exception as e: print(str(e)[:600]); b.close(); hub.kill(); raise SystemExit
json.dump(r,open('data.json','w'),ensure_ascii=False); print(len(r['fac']),len(r['sq'])); print(r['nadeKinds'],r['rates'],r['ranges'],r['bands']); print(r['rofFn'][:900]); print(r['disFn'][:1200])
b.close(); hub.kill()
