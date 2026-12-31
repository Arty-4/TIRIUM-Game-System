# two pairs of ears: camera and character; cracks; deafness
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required']); g=b.new_page(viewport={'width':1500,'height':900}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:300])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(600)
g.evaluate("()=>{S.lay='farm';S.wx='clear';S.site=BOARD.GEN.PLACE.farm?Object.assign({},BOARD.GEN.PLACE.farm):null;S.seed=5;newFight();begin();ui()}"); g.evaluate("()=>sndOn(true)"); g.wait_for_timeout(1500)
print(g.evaluate("""async()=>{const R={},m=meEar(),D=()=>{deafTill=0;ringFrom.x=0};R.me=m&&m.name;R.sel=S.sel===m;const w=ms=>new Promise(r=>setTimeout(r,ms));
 const far=()=>{for(let i=0;i<60&&BOARD.dist(listener(),m)<20;i++){cam.x+=60;cam.y+=0;if(i===30&&BOARD.dist(listener(),m)<5){cam.x-=3600}}return BOARD.dist(listener(),m)};
 R.camAway=far();const L=listener();R.atMe=hearFrom(m.x+1.5,m.y+.5).d;R.atCam=hearFrom(L.x+.5,L.y+.5).d;
 deafTill=0;ringFrom(L.x+.5,L.y+.5,'frag');R.blastAtCamera=deafTill;ringFrom(m.x+2.5,m.y+.5,'frag');R.blastAtMe=+(deafTill-AC.currentTime).toFixed(1);await w(500);R.lowpass=Math.round(BUS.mf.frequency.value);R.vol=+BUS.mg.gain.value.toFixed(2);
 const e=live('e')[0],o=U.find(u=>u.side==='p'&&u!==m);const rifle=e.g;window.CRK=0;window.CRKM=0;crackBy(e,m,now()+20);R.shotAtMe=[CRK,CRKM];crackBy(e,Object.assign({},m,{x:m.x+1,name:'x'}),now());R.shotNextToMe=[CRK,CRKM];R.gun=rifle.name;
 return JSON.stringify(R)}"""))
g.evaluate("()=>{window.CRK=0;window.CRKM=0;S.seed=8;newFight();begin(true)}"); g.wait_for_timeout(45000); print('watch',g.evaluate("[CRK,CRKM,SN.on,ME&&ME.name]"),'errors',er[:3]); b.close()
