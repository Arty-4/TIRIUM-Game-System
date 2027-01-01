# enemies who go down, or lie there wounded, mix cries of death, pain and agony; lines for being hit are only for those still up. usage: combat_voices.py <page/dm.html>
import sys
from playwright.sync_api import sync_playwright
bad=0
def must(n,v,ok):
    global bad
    print(n,v,'' if ok else 'WRONG'); bad|=not ok
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-proxy-server','--autoplay-policy=no-user-gesture-required']); g=b.new_page(viewport={'width':1440,'height':820}); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.route(lambda u:u.startswith('http'),lambda r:r.abort()); g.goto('file://'+sys.argv[1],wait_until='domcontentloaded',timeout=120000); g.wait_for_timeout(2500); g.keyboard.press('x'); g.wait_for_timeout(1500); g.evaluate("WK.open('board')"); g.wait_for_timeout(5000)
    H=[f for f in g.frames if f.url.startswith('blob:')][-1]
    H.evaluate("()=>{S.lay='office';S.seed=7;S.en=5;newFight();$('#play').click()}"); g.wait_for_timeout(5500); H.evaluate("()=>INI.click('go')"); g.wait_for_timeout(1500)
    H.evaluate("async()=>{SN.off=false;await sndOn(true);S.busy=true;S.contact=true;window.SAID=[];const o=clip;clip=async c=>{SAID.push(c);return o(c)};await Promise.all(['ru','we','sc','hx','ar','zb'].map(k=>new Promise(r=>{loadVoice(k,r);setTimeout(r,3000)})))}")
    for k in('ru','we','sc','hx','ar','zb'):
        r=H.evaluate("""async k=>{const E=U.filter(u=>u.side==='e'&&!u.gone).slice(0,4),P=VOICE[k],hit=new Set((P.hit||[]).map(c=>c[1])),R=[];lately=[];SAID.length=0;window.VLOG=[];E.forEach((u,i)=>{u.hp=0;u.dead=false;u.va=(P.death||P.pain)[i][0];u.vf={f:u.fac||S.fac,b:!!u.beast,v:[k,'all']}});
          for(let i=0;i<12;i++){await voice(E[i%4],'downed',1,true);R.push(E[i%4].downK)}const S1=SAID.slice();
          const no=await voice(E[0],'hit',1,true);E[0].hp=5;const up=await voice(E[0],'hit',1,true);
          return{R,twice:R.filter((x,i)=>i&&x===R[i-1]).length,hits:S1.filter(c=>hit.has(c[1])).length,same:S1.filter((c,i)=>S1.slice(Math.max(0,i-3),i).includes(c)).length,n:S1.length,no,up,log:VLOG.slice(0,2).map(x=>x[0]),kinds:['death','pain','dying'].filter(q=>(P[q]||[]).filter(c=>!hit.has(c[1])).length>2).length}}""",k)
        must(k,r,r['hits']==0 and r['n']==12 and (r['twice']==0 or r['kinds']==1) and not r['no'] and r['up'] and (r['same']==0 or r['kinds']==1))
    # the real thing: somebody goes down, then lies there
    r=H.evaluate("""async()=>{const u=U.filter(u=>u.side==='e'&&!u.gone)[1];u.vf=null;u.hp=0;u.dead=false;window.VLOG=[];drop(u);await new Promise(r=>setTimeout(r,1500));const a=VLOG.map(x=>x[0]);VLOG.length=0;u.rep.hurt=true;S.over=false;moanN=1;insN=1e15;ctN=1e15;await new Promise(r=>setTimeout(r,5500));return[a,VLOG.map(x=>x[0])]}"""); must('goes down, then lies there',r,len(r[0])>0 and r[0][0].startswith('downed') and any(x.startswith('downed') for x in r[1]) and not any(x in('hit','pain') for x in r[0]+r[1]))
    # a few rounds later they have passed out
    r=H.evaluate("""async()=>{const o=[],u=U.find(u=>u.side==='e'&&u.hp<=0&&u.dnR);U.forEach(q=>{if(q.side==='e'&&q!==u&&q.hp<=0)q.dead=true});const n0=u.dnR.n;const lie=async(q,n)=>{DM.quiet=q;S.round=n;u.rep.hurt=true;u.dead=false;VLOG.length=0;moanN=1;insN=1e15;ctN=1e15;await new Promise(r=>setTimeout(r,5500));return VLOG.length>0};
      o.push(await lie('3',n0+2),await lie('3',n0+3),await lie('0',n0+9));drop(u);o.push(u.dnR.n===S.round);DM.quiet='3';return o}"""); must('heard in round 2, quiet from 3, never quiet if set so, counts again',r,r==[True,False,True,True])
    must('setting',H.evaluate("()=>{S.view='dm';const s=document.querySelector('[data-dm=quiet],#dm-quiet,select[data-k=quiet]');return[DM.quiet,document.documentElement.innerHTML.includes('Downed enemies go quiet after')]}")[0],True)
    must('errors',er,not er); b.close()
sys.exit(1 if bad else 0)
