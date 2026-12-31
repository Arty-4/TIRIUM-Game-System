# one fight on three screens: the DM and two players. Orders go through the net, the players' screens must match the DM's
import sys,json
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required','--allow-file-access-from-files']); g=b.new_page(viewport={'width':2400,'height':760}); er=[]
g.on('pageerror',lambda e:er.append(e.stack[:400])); g.on('console',lambda m:er.append(m.text[:500]) if m.type=='error' and 'ERR_' not in m.text else None)
g.goto('file:///home/claude/cb/nettest.html'); g.wait_for_timeout(2500)
f=[x for x in g.frames if 'index.html' in x.url]; H,A,Bf=f
lay=sys.argv[1] if len(sys.argv)>1 else 'office'
H.evaluate("(l)=>{S.view='dm';document.body.classList.add('dm');S.lay=l;S.site=BOARD.GEN.PLACE[l]?Object.assign({},BOARD.GEN.PLACE[l]):null;S.seed=7;S.en=5;S.squad=[0,1];newFight();$('#setup').hidden=true;S.live=false}",lay)
H.evaluate("()=>begin(false)"); g.wait_for_timeout(1500)
g.evaluate("()=>to('h',{op:'host'})"); 
ids=H.evaluate("()=>U.filter(isPl).map(u=>u.id)"); g.evaluate("(i)=>{to('h',{op:'own',list:[['a',i[0]],['b',i[1]]]});to('a',{op:'client',id:i[0]});to('b',{op:'client',id:i[1]})}",ids); g.wait_for_timeout(1500)
A.evaluate("()=>sndOn(true)"); H.evaluate("()=>{INI.click('all');INI.click('go')}"); g.wait_for_timeout(2500)
same="()=>JSON.stringify(U.filter(isPl).map(u=>[u.id,u.x,u.y,u.stance,Math.ceil(u.hp),u.ammo,u.act,u.mv,u.g.name]))"
def cmp(tag):
    for i in range(20):
        g.wait_for_timeout(300)
        h=H.evaluate(same)
        if not H.evaluate("S.busy") and h==A.evaluate(same)==Bf.evaluate(same): break
    ok=h==A.evaluate(same)==Bf.evaluate(same); print(tag,'same' if ok else 'DIFFERENT\n h '+h+'\n a '+A.evaluate(same)); return ok
cmp('start')
for t in range(int(sys.argv[2]) if len(sys.argv)>2 else 10):
    w=None
    for i in range(80):
        st=H.evaluate("()=>[S.over,S.busy,S.now&&S.now.id,!$('#ask').hidden]")
        if st[3]: H.evaluate("()=>{const q=$('#ask').querySelector('[data-r=\"y\"],[data-r=\"ok\"],button');q&&q.click()}")
        if st[0]: break
        if not st[1] and st[2] in ids: w=A if st[2]==ids[0] else Bf; break
        g.wait_for_timeout(400)
    if not w: print('stop',st); break
    g.wait_for_timeout(700)
    r=w.evaluate("""async()=>{const wt=ms=>new Promise(r=>setTimeout(r,ms)),u=S.sel,L=[];const idle=async()=>{for(let i=0;i<60&&(S.busy);i++)await wt(150);await wt(500)};
      if(u.hp<=0)return 'down';if(cur()!==u)return 'not mine '+(cur()&&cur().id);
      vis();const c=[...RCH].filter(q=>q[1]>1&&q[1]<=u.mv&&free0(q[0]%B.w,Math.floor(q[0]/B.w),u));if(c.length){const k=c[Math.floor(Math.random()*c.length)][0],h=[k%B.w,Math.floor(k/B.w)],o=[u.x,u.y];go(h,null,null);await idle();L.push('move '+o+' to '+h+' at '+[u.x,u.y])}
      const e=U.find(e=>e.side==='e'&&!outU(e)&&shown(e)&&sees(u,e));if(e&&u.act){const a=u.ammo;PL.openFC(e.id);document.querySelector('#fc [data-go]').click();await idle();L.push('fire at '+e.name+' '+a+'->'+u.ammo)}
      if(u.act){PL.click({st:'x'});document.body.insertAdjacentHTML('beforeend','<button id="" data-st="prone" class="zz">p</button>');document.querySelector('.zz').click();document.querySelector('.zz').remove();await idle();L.push(u.stance)}
      const hid=U.filter(q=>q.side==='e'&&!q.vis).every(q=>q.x===-9);L.push(hid?'hidden ok':'LEAK');document.querySelector('#end').click();await wt(700);return L.join(' | ')}""")
    print(t,'A' if w is A else 'B',r); 
    if t%3==2: cmp('check')
cmp('end'); print(g.evaluate("BY"),'fx',A.evaluate("[FX.length,SN.on,VB.size]")); g.screenshot(path='/tmp/net.png'); print('errors',len(er),er[:5]); b.close()
