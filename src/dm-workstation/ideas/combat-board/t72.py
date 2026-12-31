# every special action resolves to something, every active one runs, turn order and extra actions
from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1300,'height':860}); er=[]; g.on('pageerror',lambda e:er.append(e.stack[:400])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(900)
print(g.evaluate("""async()=>{const T0=window.setTimeout;window.setTimeout=(f,ms)=>T0(f,0);const o=[],K={};SALIB.forEach(e=>{const k=SAX.kindOf(e[0]);K[k]=(K[k]||0)+1});o.push(JSON.stringify(K));
const LN=new Set(SALIB.map(e=>e[0]));o.push('names not in library: '+Object.keys(SAX.T).concat(Object.keys(SA.PA),Object.keys(SA.PT),SA.PM.map(q=>q[0])).filter(n=>!LN.has(n)).join(', '));
/* names used in the code but not in the library */
let src='';for(const f of['sa','sax','fight','gun','fx','react','mind','board','stray','effects','ai'])try{src+=await(await fetch(f+'.js')).text()}catch(e){}
$('#setup').hidden=true;window.dialog=async(h,f)=>f?f('5'):'5';window.SAERR=[];const never=[],ran=[],bad=[],why={};
const M0=WRECK.mine;const setup=(n,tryN)=>{WRECK.mine=M0;S.lay='offices';S.seed=3+tryN;S.fac='ru';S.light='night';newFight();$('#setup').hidden=true;S.live=true;S.watch=false;Object.assign(DM,{down:'let',then:'let'});const P=U.filter(isPl),u=P[tryN%P.length];P.forEach((m,i)=>{});const E=U.filter(q=>q.side==='e');U.forEach(q=>{q.sup=false});
 u.sa=[n];u.sau={};S.now=u;S.order=U.slice();S.turn=U.indexOf(u);S.round=1;S.contact=false;S.sel=u;u.act=2;u.mv=12;u.had=1;return[u,P,E]};
const spot=(near,u,r)=>{for(let R=r||1;R<20;R++)for(let j=-R;j<=R;j++)for(let i=-R;i<=R;i++){const x=near[0]+i,y=near[1]+j;if(Math.max(Math.abs(i),Math.abs(j))===R&&B.in(x,y)&&lv(y)===lv(near[1])&&(!B.at(x,y)||B.at(x,y).pass)&&!isVoid(x,y)&&!U.some(q=>!q.gone&&q.x===x&&q.y===y))return[x,y]}};
const acts=SALIB.map(e=>e[0]).filter(n=>SAX.kindOf(n)==='act');
for(const n of acts){const x=SAX.T[n];let done=0,w='';for(let t=0;t<10&&!done;t++){const[u,P,E]=setup(n,t);
 /* a scene where it makes sense */
 const e=E[0],m=P.find(q=>q!==u);
 if(t%5===1||/adj/.test(x.t)||x.d===1.5){const a=spot([u.x,u.y],u);if(/foe/.test(x.t)||t%5===1){e.x=a[0];e.y=a[1]}else{m.x=a[0];m.y=a[1]}}
 if(t%5===2){outer:for(let y=0;y<B.h;y++)for(let X=0;X<B.w-1;X++){if(isVoid(X,y)||B.at(X,y)&&!B.at(X,y).pass)continue;const k=WRECK.between([X,y],[X+1,y]);const d=k&&B.dr[k];if(d||/window|glass/i.test(WRECK.edge(k)?.name||'')){if(d){d.open=false;d.locked=/Hack|Lock/.test(n)}u.x=X;u.y=y;break outer}}}
 if(t%5===3){for(const c of B.objs)if(c.mat&&!c.pass&&c.x!=null&&!c.solid){const a=spot([c.x,c.y],u);if(a){u.x=a[0];u.y=a[1];break}}}
 if(t>4){const W=[];for(let y=0;y<B.h;y++)for(let X=0;X<B.w-1;X++){const k=WRECK.between([X,y],[X+1,y]),o=WRECK.edge(k);if(o&&o.tall&&!o.solid&&!o.glass&&!isVoid(X,y)&&(!B.at(X,y)||B.at(X,y).pass))W.push([X,y])}const c=W[t*7%W.length];if(c){u.x=c[0];u.y=c[1]}u.chg=1}
 /* hurt people, states */
 const inj=(q,k)=>{try{for(let i=0;i<k;i++)LINK.give(q,LINK.ask(q,[{dmg:5,type:'p',expo:'open',mat:0,ap:'+'}]));LINK.show(q)}catch(z){why.inj=z.message}};
 if(/allyadj|allyme/.test(x.t)||/Second|Triage|CPR|Revive|Dose/.test(n)){inj(m,1+t);if(x.t==='allyme')inj(u,1);if(/Burn|Splint|Fracture|Chest|Overdose|Antidote|Surgery|Hemo|Tourni|Pack|Triage/.test(n)){const st=m.sol.st;const lab={B:'burn'}}}
 if(/Sweep|Zip|Muzzle|Hostage/.test(n))EF.add(e,'held',1,{n:'x'});if(/Escape/.test(n))EF.add(u,'pinned',1,{n:'x'});
 if(/Dead Center/.test(n))e.arm=0;if(/Lead/.test(n))e.moved=3;if(/Bring/.test(n))u.shot=true;if(/Suppression/.test(n))e.sup=true;if(/Persuade/.test(n))e.t=0;
 if(/Rack|Field|Repair|Barrel/.test(n)){u.g.jam=1;u.g.heat=30;u.g.bar=50}if(/Barrel|Machine|Heavy Fire|Fixed|Bunker Buster/.test(n)){const q=P.find(z=>z.g&&z.g.cap===4);if(q&&q!==u){u.g=q.g}}
 if(/Shell/.test(n)){const q=P.find(z=>z.guns.some(G=>G.snd==='sg'));if(q&&q!==u)continue;u.g=u.guns.find(G=>G.snd==='sg')}if(/Tactical Reload|Shell|Resupply|Distrib/.test(n)){u.g.am=1}if(/Demolition Timer|Blow and/.test(n)){(B.chg=B.chg||[]);WRECK.mine=()=>[1]}
 if(/Rocket|Demolition Gunner/.test(n))u.nades=Object.assign({},u.nades,{rocket:1});if(/Toss|Cook|Smoke|Flash|Incend|Gas|Cluster/.test(n)&&!u.rig)continue;
 if(x.t[0]==='f'){if(!/adj/.test(x.t)){const far=/One Shot|Hold Breath|Lead/.test(n);let c=null;for(let k=0;k<4000&&!c;k++){const X=Math.random()*B.w|0,Y=Math.random()*B.h|0;if(isVoid(X,Y)||B.at(X,Y)&&!B.at(X,Y).pass||U.some(q=>q.x===X&&q.y===Y))continue;e.x=X;e.y=Y;const d=BOARD.dist(u,e);if((far?d>52&&d<100:d<(/Tunnel/.test(n)?3.4:14))&&sees(u,e))c=1}}e.vis=true;U.forEach(q=>{if(q.mi)q.mi.at.clear()})}
 B.ver++;vis();e.vis=true;const f0=foes=>0;w=SAX.why(u,n);if(w){why[n]=w;continue}
 const a0=u.act,m0=u.mv,s=JSON.stringify([u.ef,S.order.length]);S.sel=u;SAX.cancel();
 try{const L=SAX.targets(u,x);let q=u;if(L)q=L[0];else if(x.t==='spot'){q=null;for(let j=-8;j<=8&&!q;j++)for(let i=-8;i<=8&&!q;i++){const X=u.x+i,Y=u.y+j;if((i||j)&&B.in(X,Y)&&(x.p?x.p(u,X,Y):lv(Y)===lv(u.y))&&(x.d||99)>=Math.hypot(i,j)-.5)q=[X,Y]}if(!q){why[n]='no square';continue}}
  const log0=S.log?S.log.length:0;await Promise.race([SAX.fire1(u,n,q),new Promise((r,j)=>T0(()=>j(new Error('hangs')),6000))]);done=1;delete why[n];const c=x.c!=null?x.c:SA.LIB[n][0]==='A'?1:0;ran.push([n,a0-u.act,c]);if(a0-u.act!==c)bad.push(n+' cost '+(a0-u.act)+' not '+c)}catch(z){bad.push(n+': '+z.message);done=1}
 S.lend=null}
 if(!done)never.push(n+': '+why[n])}
o.push(ran.length+' of '+acts.length+' ran');o.push('NEVER: '+never.join(' | '));o.push('BAD: '+bad.join(' | '));o.push('ERR: '+[...new Set(SAERR)].join(' | '));return o.join('\\n')}""")); print(er[:4]); b.close()
