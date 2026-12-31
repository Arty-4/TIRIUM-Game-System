from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:400])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(700)
print(g.evaluate("""async()=>{const o=[];$('#setup').hidden=true;S.lay='site';S.site=Object.assign({},BOARD.GEN.PLACE.site,{n:0,gr:'desert'});S.seed=4;S.view='dm';DM.down='let';DM.auto='auto';newFight();S.live=S.contact=true;const T=window.setTimeout;const E=U.filter(u=>u.side==='e'&&u.g),P=U.filter(isPl);
/* an empty lane */let Y=-1,X0=0;for(let y=3;y<BH()-3&&Y<0;y++)for(let x=2;x<B.w-22;x++){let ok=1;for(let j=-2;j<3&&ok;j++)for(let i=0;i<20;i++)if(B.at(x+i,y+j)){ok=0;break}if(ok){Y=y;X0=x;break}}
U.forEach((u,i)=>{u.x=B.w-1-i%3;u.y=i%BH()});const S0=U.map(u=>JSON.stringify(u.sol)),fix=()=>U.forEach((u,i)=>{u.sol=JSON.parse(S0[i]);u.wake=u.stab=u.sup=0;LINK.show(u);u.stance='standing';u.lean=null});
const run=async(a,L,n,N)=>{const c=new Map();for(let i=0;i<N;i++){fix();a.act=2;a.g.am=a.g.mag;const f=U.map(u=>u.rep.f);S.gf=null;await volley(a,[L[0]],n);U.forEach((u,j)=>{if(u.rep.f<f[j])c.set(u,(c.get(u)||0)+1)})}return[L.map(u=>Math.round(100*(c.get(u)||0)/N)+'%').join(' ')]};
const place=(u,x,y)=>{u.x=X0+x;u.y=Y+y};S.watch=true;S.spd=9999;window.setTimeout=(f,m)=>T(f,0);
const sg=P[3],rf=P[0];
place(sg,0,0);place(E[0],6,0);place(E[1],6,1);place(E[2],7,-1);o.push('shotgun, three side by side at 6 SP, share hurt: '+await run(sg,[E[0],E[1],E[2]],1,60));
E[1].y=0;E[2].y=1;place(E[1],6,2);place(E[2],12,2);o.push('shotgun, others 2 squares to the side: '+await run(sg,[E[0],E[1],E[2]],1,60));
sg.x=B.w-1;sg.y=0;place(rf,0,0);place(E[0],10,0);place(E[1],14,0);place(E[2],10,2);o.push('rifle 3 rounds, target / man behind him / man beside: '+await run(rf,[E[0],E[1],E[2]],3,60));
place(P[1],5,0);place(E[1],14,2);o.push('rifle 3 rounds, target / teammate standing in front of him: '+await run(rf,[E[0],P[1]],3,60)+', warned: '+STRAY.friends(rf,E[0]).map(u=>u.name));
P[1].stance='crouched';o.push('teammate crouched in front of a standing shooter, in the way: '+STRAY.friends(rf,E[0]).length);
window.setTimeout=T;return o.join('\\n')}""")); print(er[:2]); b.close()
