from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1480,'height':900}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:400]))
g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(900)
print(g.evaluate("""async()=>{const o=[];$('#setup').hidden=true;S.lay='offices';S.seed=7;S.view='dm';newFight();S.live=true;S.contact=true;DM.auto='auto';DM.down='let';const a=U[0],E=U.filter(u=>u.side==='e'&&u.g),e=E[0];let n=0,ok=0,open=0;
/* find a spot where he is behind cover from a, and one where he is in the open */
const spots=k=>{for(let y=0;y<BH();y++)for(let x=0;x<B.w;x++){if(B.at(x,y)||!free0(x,y,e))continue;e.x=x;e.y=y;e.stance='crouched';const L=BOARD.look(B,a,e);if(L.d>3&&(k?inCover(L)&&L.expo==='partial':L.expo==='open'))return true}return false};
const heal=()=>{e.sol=JSON.parse(s0);LINK.show(e)},s0=JSON.stringify(e.sol),a0=JSON.stringify(a.sol);
spots(1);a.act=2;a.g.am=30;setZone(e,[a.x,a.y]);e.act=2;await volley(a,[e],3);if(!outU(e))o.push('in cover: suppressed '+!!e.sup+', watch lost '+!e.zone+', can take a free shot '+!!RX.ready(e));heal();
startTurn(e);o.push('his turn: suppressed '+!!e.sup+', actions '+e.act+', can shoot again '+!!RX.ready(e));
spots(0);heal();a.act=2;a.g.am=30;await volley(a,[e],1);heal();o.push('in the open: suppressed '+!!e.sup);
e.act=2;const t=a;await volley(e,[t],1);o.push('player fired at: suppressed '+!!t.sup);a.sol=JSON.parse(a0);a.wake=0;LINK.show(a);a.stance='crouched';
/* the opportunity shot itself */
MIND.me(e).aw=2;MIND.turn(e,Math.atan2(a.y-e.y,a.x-e.x));const shots=async sup=>{MIND.me(e).aw=2;MIND.me(e).nt.add(a.id);let c=0;for(let i=0;i<30;i++){e.rx=0;e.g.am=20;e.ammo=20;e.sup=sup;e.stun=0;const L=RX.before(a);const s=volley;let f=0;volley=async()=>{f=1};const r=L.map(b=>Object.assign(b,b.w===e?{s:false,d:9,a:2}:{w:Object.assign(Object.create(b.w),{ammo:0,g:null})}));await RX.after(a,r);volley=s;c+=f}return c};
spots(0);let k=0;for(let y=0;y<BH()&&!k;y++)for(let x=0;x<B.w;x++)if(!B.at(x,y)&&free0(x,y,e)){e.x=x;e.y=y;if(BOARD.dist(e,a)<7&&BOARD.dist(e,a)>3&&BOARD.look(B,e,a).expo==='open'){k=1;break}}
o.push('free shots at a player coming round the corner: normal '+await shots(0)+' of 30, suppressed '+await shots(1)+' of 30');E[1].x=e.x;E.slice(1,4).forEach((q,i)=>{let d=0;for(let y=0;y<BH()&&!d;y++)for(let x=0;x<B.w;x++)if(!B.at(x,y)&&free0(x,y,q)&&BOARD.dist(q=Object.assign(q,{x,y}),a)<9&&BOARD.dist(q,a)>2&&BOARD.look(B,a,q).expo!=='unseen'){d=1;break}});e.sup=1;e.stun=1;e.burn=1;E[1].sup=1;E[2].stun=1;E[3].burn=1;S.sel=a;S.view='player';cam.z=46;return o.join('\\n')}"""))
g.evaluate("(()=>{const e=U.find(u=>u.side==='e'&&u.g);e.rx=0;U[1].burn=1;vis();ui();const q=pr(e.x+.5,e.y+.5);cam.x+=q[0]-650;cam.y+=q[1]-450;draw()})()"); g.wait_for_timeout(500); g.screenshot(path='sup.png',clip={'x':350,'y':250,'width':750,'height':500}); print(er[:3]); b.close()
