/* ---- live editor: the GM edits the trader on the same screen the players see ---- */
const LE=(()=>{
 let mode='edit',pan='',sel=null,snd='open',hist=[],fut=[],last='',at=['',0],tm=0,lt=0,down=false,saved=null,fresh=new WeakSet(),pos={},tpar={},ready=false,depth=null;
 const mk=(t,c,h)=>{const e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e},isLoc=()=>CUR.type==='location',tab=()=>CUR.tabs[selTab]||CUR.tabs[0];
 const vlist=(l,v)=>l.map(([k,n])=>`<option value="${esc(k)}" ${String(k)===String(v)?'selected':''}>${esc(n)}</option>`).join('');
 const LOY=LLN.map((n,i)=>[i,(i+1)+' · '+n]);
 /* ---- undo ---- */
 const snap=()=>JSON.stringify({t:D.traders,f:D.flags,x:D.extraFlags},(k,v)=>k==='lat'||k==='lon'||k==='live'?undefined:v);
 function commit(){clearTimeout(tm);if(!ready||saved)return;const j=snap();if(j!==last){hist.push({j:last,id:at[0],tab:at[1]});if(hist.length>80)hist.shift();fut=[];last=j;at=[CUR.id,selTab]}bar()}
 const touch=()=>{if(!ready||saved)return;clearTimeout(tm);tm=setTimeout(commit,450)};
 const settle=()=>{clearTimeout(tm);last=snap();at=[CUR.id,selTab]};
 function step(from,to){if(mode==='try')return;commit();const s=from.pop();if(!s)return;to.push({j:last,id:CUR.id,tab:selTab});D.traders.forEach(t=>pos[t.id]=[t.lat,t.lon,t.live]);const o=JSON.parse(s.j);
  o.t.forEach(t=>{const p=pos[t.id]||[null,null,false];t.lat=p[0]===undefined?null:p[0];t.lon=p[1]===undefined?null:p[1];t.live=!!p[2]});D.traders=o.t;D.flags=o.f||{};D.extraFlags=o.x||[];CUR=D.traders.find(t=>t.id===s.id)||D.traders[0];selTab=edTab=Math.min(s.tab||0,CUR.tabs.length-1);sel=null;cart={};fresh=new WeakSet();renderPlayer();renderDM();settle();od.call(H);bar()}
 const undo=()=>step(hist,fut),redo=()=>step(fut,hist);
 /* a sale made by a real player must survive an undo */
 function rebase(m){if(m.t==='report'&&m.stock&&m.r){const fix=s=>{const o=JSON.parse(s.j),t=o.t.find(x=>x.id===m.r.tid),c=D.traders.find(x=>x.id===m.r.tid);if(t&&c)m.stock.forEach(k=>{const a=(t.tabs.find(x=>x.id===k.tab)||{}).items,b=(c.tabs.find(x=>x.id===k.tab)||{}).items,n=b&&b[k.i]&&b[k.i][0],it=a&&(a[k.i]&&a[k.i][0]===n?a[k.i]:a.find(x=>x[0]===n));if(it)it[4]=Math.max(0,it[4]+k.d)});s.j=JSON.stringify(o)};hist.forEach(fix);fut.forEach(fix)}settle()}
 const od=H.dirty;H.dirty=()=>{if(saved)return;od.call(H);touch()};
 addEventListener('message',e=>{const m=e.data;if(!m||!m.tr)return;if(!/^(report|place|select)$/.test(m.t))return;if(saved){leaveTry();go('edit');toast('Back to editing: something changed on the table.')}commit();setTimeout(()=>{if(m.t==='select'){if(mode!=='all')go('edit');sel=null}else if(m.t==='report'&&LEon&&!busy())renderPlayer();rebase(m);bar()},0)});
 addEventListener('pointerdown',()=>down=true,true);['pointerup','pointercancel','blur'].forEach(k=>addEventListener(k,()=>down=false,true));
 const busy=()=>{const a=document.activeElement;return !!(a&&a!==document.body&&a.closest('#menu,#ap,.hud')&&(a.isContentEditable||/INPUT|TEXTAREA|SELECT/.test(a.tagName)))};
 /* the side panel catches up a moment after you stop, never while a button is held */
 function later(){clearTimeout(lt);lt=setTimeout(()=>{const a=document.activeElement;if(down||(a&&a.closest&&a.closest('#ldr')&&/INPUT|TEXTAREA|SELECT/.test(a.tagName)))return later();renderDM()},350)}
 const changed=()=>{H.dirty();texts();later()};
 /* ---- small builders ---- */
 const grow=e=>{e.style.height='auto';e.style.height=e.scrollHeight+2+'px'};
 function fld(o){const e=document.createElement(o.ta?'textarea':o.opts?'select':'input');e.className='lx '+(o.c||'');if(o.opts)e.innerHTML=vlist(o.opts,o.v);else{if(o.num){e.type='number';if(o.min!=null)e.min=o.min}if(o.chk){e.type='checkbox';e.checked=!!o.v}else e.value=o.v==null?'':o.v;if(o.ph)e.placeholder=o.ph;if(o.list)e.setAttribute('list',o.list)}if(o.t)e.title=o.t;if(o.ta){e.rows=1;setTimeout(()=>grow(e),0)}
  e.oninput=()=>{o.set(o.chk?e.checked:o.num?+e.value||0:e.value,e);if(o.ta)grow(e);changed()};if(o.re)e.onchange=()=>setTimeout(renderPlayer,0);return e}
 const lab=(t,e)=>{const l=mk('label','ll',`<span>${t}</span>`);l.appendChild(e);return l};
 const btn=(t,f,c,ti)=>{const b=mk('button','btn sm '+(c||''),t);if(ti)b.title=ti;b.onclick=e=>{e.stopPropagation();f(e)};return b};
 const redraw=()=>{H.dirty();renderPlayer();renderDM()};
 function sortable(g,el,box,q,horiz,mv){g.onpointerdown=e=>{e.preventDefault();e.stopPropagation();const its=[...box.querySelectorAll(q)],a=its.indexOf(el);let to=a;g.setPointerCapture(e.pointerId);el.classList.add('ldrag');
  g.onpointermove=v=>{to=a;let best=1e9;its.forEach((x,i)=>{const r=x.getBoundingClientRect(),d=horiz?Math.hypot(v.clientX-r.left-r.width/2,(v.clientY-r.top-r.height/2)*3):Math.abs(v.clientY-r.top-r.height/2);if(d<best){best=d;to=i}});its.forEach((x,i)=>{x.classList.toggle('lb',i===to&&to<a);x.classList.toggle('la',i===to&&to>a)})};
  const end=()=>{g.onpointermove=g.onpointerup=g.onpointercancel=null;its.forEach(x=>x.classList.remove('lb','la','ldrag'));if(to!==a)mv(a,to)};g.onpointerup=end;g.onpointercancel=()=>{to=a;end()}}}
 const mvIn=(l,a,b)=>l.splice(b,0,l.splice(a,1)[0]);
 const needs=o=>o&&o.req&&o.req.r&&o.req.r.length?'Needs: '+o.req.r.map(ruleWhy).join(', ')+(o.req.hide?' (hidden until then)':''):'';
 /* ---- text you click and type over ---- */
 function ce(id,get,set,ti){const e=$(id);e.title=ti||'Click to change';e.classList.add('lce');
  e.addEventListener('focus',()=>{if(!LEon)return;e.dataset.f=1;e.textContent=get();const r=document.createRange();r.selectNodeContents(e);const s=getSelection();s.removeAllRanges();s.addRange(r)});
  e.addEventListener('input',()=>{if(!LEon)return;set(e.textContent.replace(/\s+/g,' ').replace(/^ /,''));if(id==='apName')apFit();changed()});
  e.addEventListener('keydown',v=>{if(LEon&&(v.key==='Enter'||v.key==='Escape')){v.preventDefault();e.blur()}});
  e.addEventListener('blur',()=>{if(!e.dataset.f)return;delete e.dataset.f;if(id==='apName')delete e.dataset.nm;texts();if(apOn)still()})}
 const CE=['apName','apU','apF','loc','sub','mn'];
 function texts(){const put=(id,v)=>{const e=$(id);if(!e.dataset.f&&e.textContent!==v)e.textContent=v};
  put('loc',(LEon?'':CUR.remote?'CONNECTED · ':'SAVED LOCATION · ')+(CUR.loc||(LEon?'Add a location':'')));put('sub',CUR.hud==null?(CUR.loc?String(CUR.loc).toUpperCase():'ST. PETERSBURG SEZ')+' · '+CUR.fac:(CUR.hud?CUR.hud+' · ':'')+CUR.fac);put('mn',CUR.name.toUpperCase());put('apF',CUR.fac);put('apU',CUR.unit||(LEon?'+ unit':''));
  $('mf').textContent=(CUR.unit?CUR.unit+' · ':'')+CUR.fac+' · '+CUR.loc;if(!$('apName').dataset.f)apFill();if(LEon&&!CUR.unit&&!$('apU').dataset.f)$('apU').textContent='+ unit';bar()}
 /* ---- walk-up screen, held still ---- */
 function still(){apClear();apOn=true;apLeaving=false;$('player').classList.add('apv');const a=$('ap');a.classList.remove('fade');a.classList.add('on');['apName','apLogo','apUnit'].forEach(i=>{$(i).classList.remove('hid','gi','go','tin','fin','crtp');$(i).classList.add('nin','wr')});$('apAct').classList.add('on');apFit()}
 function apOff(){apClear();apOn=false;apLeaving=false;$('player').classList.remove('apv');$('ap').classList.remove('on','fade');$('apAct').classList.remove('on');['apName','apLogo','apUnit'].forEach(i=>$(i).classList.remove('nin'))}
 function intro(){if(open){open=false;renderPlayer()}apOff();window.__av&&__av.reset();apShow()}
 /* ---- the shop, editable ---- */
 function tabsUI(){const box=$('tabs');box.innerHTML='';if(isLoc()){box.innerHTML='<div class="a">About</div>';return}
  CUR.tabs.forEach((t,i)=>{const on=i===selTab,d=mk('div','ltab'+(on?' a':'')),g=mk('span','lgrip','⠿');g.title='Drag to reorder';d.appendChild(g);sortable(g,d,box,'.ltab',true,(a,b)=>{mvIn(CUR.tabs,a,b);selTab=CUR.tabs.indexOf(t);redraw()});
   if(on){const s=mk('span','lce');s.contentEditable='plaintext-only';s.textContent=t.name;s.title='Click to rename';s.oninput=()=>{t.name=s.textContent.trim()||'Tab';if(t.gen)G(t);changed()};s.onkeydown=v=>{if(v.key==='Enter'||v.key==='Escape'){v.preventDefault();s.blur()}};d.appendChild(s);
    if(needs(t)){const k=mk('span','','🔒');k.title=needs(t);d.appendChild(k)}
    const x=mk('span','lico','✕');x.title='Remove this tab';x.onclick=()=>{if(CUR.tabs.length<2)return toast('A trader needs at least one tab');CUR.tabs.splice(i,1);selTab=Math.max(0,i-1);sel=null;redraw();toast('Tab removed. Undo brings it back.')};d.appendChild(x)}
   else{const s=mk('span');s.textContent=t.name+(needs(t)?' 🔒':'');d.appendChild(s);d.onclick=()=>pick(i)}
   box.appendChild(d)});
  const p=mk('div','ladd','+ Tab');p.onclick=e=>{e.stopPropagation();ctxShow(e,[['Goods for sale','goods','Goods'],['Services','services','Services'],['Tasks and jobs','tasks','Work'],['Conversation','talk','Talk'],['Repair shop','repair','Repair'],['Buys loot from players','buyback','Sell'],['Currency exchange','exchange','Exchange']].map(([l,ty,n])=>[l,()=>{const t={id:uid(),name:n,type:ty,items:[]};if(ty==='tasks')t.quests=[];CUR.tabs.push(t);selTab=CUR.tabs.length-1;sel=null;redraw()}]))};box.appendChild(p)}
 function pick(i){commit();selTab=i;sel=null;cart={};renderPlayer();renderDM();settle()}
 function goods(b,t){const G_=t.type==='goods',L=t.items;
  L.forEach((it,i)=>{const row=mk('div','it le'),adj=CUR.markup+((t.gen&&t.gen.adj)||0),pay=mk('div','lpay');
   const cost=()=>{const c=CUR.qm?'CR':it[3],u=G_&&!CUR.qm?Math.round(it[2]*(1+adj/100)):it[2];pay.innerHTML=u?(G_&&!CUR.qm&&adj?'Players pay ':'')+(G_&&!CUR.qm&&adj?ic(money(u,c)):''):'Free'};cost();
   const g=mk('span','lgrip','⠿');g.title='Drag to reorder';sortable(g,row,b,'.it',false,(a,z)=>{mvIn(L,a,z);sel=null;redraw()});
   const m=mk('div','lmain');m.appendChild(fld({v:it[0],c:'n',list:'catdl',ph:'Name, or pick from the catalogue',set:v=>{it[0]=v;if(CATL.length){const c=CATL.find(x=>x[1]===v);it[9]=c?{c:c[0],n:c[1]}:undefined;if(c&&it[7]==null)it[7]=basePrice(c[0],c[1]);if(c&&fresh.has(it)){it[2]=Math.round(conv(it[7],'USD',it[3]));row.querySelector('.lprice').value=it[2];cost()}}}}));m.appendChild(fld({v:it[1],c:'d',ph:'Description',set:v=>it[1]=v}));
   if(needs({req:it[8]}))m.appendChild(mk('span','tag',esc(needs({req:it[8]}))));
   const p=mk('div','lpr'),pl=mk('div','lpl');pl.appendChild(fld({v:it[2],num:1,min:0,c:'lprice',t:G_?'Price before markup':'Price',set:v=>{it[2]=v;fresh.delete(it);cost()}}));if(CUR.qm)pl.appendChild(mk('span','dim','cr'));else pl.appendChild(fld({v:it[3],opts:CURS.map(c=>[c.code,c.code]),t:'Currency',set:v=>{it[3]=v;cost()}}));p.append(pl,pay);
   const s=mk('div','lst2');s.appendChild(lab(G_?'Stock':'Qty',t.inf&&G_?mk('b','amb','∞'):fld({v:it[4],num:1,min:0,set:v=>it[4]=v})));s.appendChild(lab('Loyalty',fld({v:it[5]||0,opts:[0,1,2,3].map(n=>[n,n+1]),t:'Lowest loyalty that can buy it',set:v=>it[5]=+v})));
   const a=mk('div','lacts');if(G_){const pn=btn('📌',()=>{it[6]=it[6]?0:1;pn.classList.toggle('on',!!it[6]);H.dirty()},it[6]?'on':'','Pinned listings stay when you reroll the stock');a.appendChild(pn)}a.appendChild(btn('🔒',()=>choose('item',i),needs({req:it[8]})?'on':'','Requirements: what a player must do first'));a.appendChild(btn('✕',()=>{L.splice(i,1);sel=null;redraw()},'','Remove'));
   row.append(g,m,p,s,a);if(sel&&sel.k==='item'&&sel.i===i)row.classList.add('sel');
   row.oncontextmenu=v=>{if(v.target.matches('input'))return;v.preventDefault();ctxShow(v,[['Inspect',()=>openInsp(t,i)],['Duplicate',()=>{L.splice(i+1,0,JSON.parse(JSON.stringify(it)));sel=null;redraw()}],['Requirements',()=>choose('item',i)],['Remove',()=>{L.splice(i,1);sel=null;redraw()}]])};b.appendChild(row)});
  if(!L.length)b.appendChild(mk('div','dim lnone','Nothing for sale here yet.'));
  const f=mk('div','lfoot');if(CATL.length&&G_)f.appendChild(btn('+ From the catalogue',()=>{openCatPick(t);after();$('cpq').focus()},'pri'));
  f.appendChild(btn('+ Blank listing',()=>{const it=[G_?'':'New service','',100,(CURS.find(c=>c.code==='USD')||CURS[0]).code,G_?3:99,0];if(G_)fresh.add(it);L.push(it);redraw();const n=$('mb').querySelectorAll('.it .n');if(n.length){n[n.length-1].focus();n[n.length-1].select()}}));
  if(G_){f.appendChild(btn('Reroll stock',()=>{reroll(t);cart={};redraw();toast('New stock. Undo brings the old stock back.')},'','Fills this tab at random. Pinned listings stay.'));f.appendChild(btn('Stock settings',()=>{sel=null;panel('tab',1)}))}b.appendChild(f)}
 function tasks(b,t){const qs=Q(t);let q=qs.find(x=>x.id===selQ)||qs[0];selQ=q?q.id:null;const g=mk('div','qg'),l=mk('div','ql'),d=mk('div','qd lqd');
  qs.forEach((x,i)=>{const e=mk('div','qi'+(x===q?' a':'')),h=mk('div','lqh'),gr=mk('span','lgrip','⠿');sortable(gr,e,l,'.qi',false,(a,z)=>{mvIn(qs,a,z);redraw()});h.appendChild(gr);h.appendChild(mk('div','n',esc(x.title||'Untitled')));e.appendChild(h);e.appendChild(mk('div','s',(x.min?'Loyalty '+(x.min+1):'Open to anyone')+(needs(x)?' 🔒':'')));e.onclick=()=>{selQ=x.id;if(sel)sel={k:'task',i};renderPlayer();renderDM()};l.appendChild(e)});
  l.appendChild(btn('+ Add task',()=>{const n={id:uid(),title:'New task',brief:'',obj:[],min:0,auto:false,rw:{cash:[],rep:0,items:''}};qs.push(n);selQ=n.id;sel=null;redraw();const e=$('mb').querySelector('.lt1');if(e){e.focus();e.select()}},'pri'));
  if(q){const G1=(t,e)=>{d.appendChild(mk('div','grp',t));d.appendChild(e)};d.appendChild(fld({v:q.title,c:'lt1',ph:'Task title',set:v=>{q.title=v;const n=l.querySelector('.qi.a .n');if(n)n.textContent=v||'Untitled'}}));d.appendChild(fld({v:q.brief,ta:1,ph:'The briefing the player reads',set:v=>q.brief=v}));
   G1('Objectives, one per line',fld({v:(q.obj||[]).join('\n'),ta:1,ph:'Add an objective',set:v=>q.obj=v.split('\n').map(s=>s.trim()).filter(Boolean)}));
   const r=mk('div','lrw');(q.rw.cash||[]).forEach((c,k)=>{const w=mk('span','lcash');w.append(fld({v:c[1],num:1,set:v=>c[1]=v}),fld({v:c[0],opts:CURS.map(x=>[x.code,x.code]),set:v=>c[0]=v}),btn('✕',()=>{q.rw.cash.splice(k,1);redraw()}));r.appendChild(w)});r.appendChild(btn('+ Money',()=>{q.rw.cash.push([CURS[0].code,100]);redraw()}));r.appendChild(lab('Standing',fld({v:q.rw.rep||0,num:1,set:v=>q.rw.rep=v})));if(CUR.qm)r.appendChild(lab('Allowance',fld({v:q.rw.al||0,num:1,set:v=>q.rw.al=v})));G1('Rewards',r);d.appendChild(fld({v:q.rw.items,ta:1,ph:'Item rewards, one per line, like M67 Frag Grenade x2',set:v=>q.rw.items=v}));
   const o=mk('div','lrw');o.appendChild(lab('Loyalty needed',fld({v:q.min||0,opts:LOY,set:v=>q.min=+v})));o.appendChild(lab('Pay without asking me',fld({v:q.auto,chk:1,set:v=>q.auto=v})));G1('Rules',o);if(needs(q))d.appendChild(mk('div','dim',esc(needs(q))));
   const f=mk('div','lfoot'),i=qs.indexOf(q);f.append(btn('Requirements and replies',()=>choose('task',i)),btn('Duplicate',()=>{const n=JSON.parse(JSON.stringify(q));n.id=uid();qs.splice(i+1,0,n);selQ=n.id;redraw()}),btn('Remove task',()=>{qs.splice(i,1);sel=null;redraw()}));d.appendChild(f)}else d.innerHTML='<div class="dim">No tasks yet.</div>';
  g.append(l,d);b.appendChild(g)}
 let selT=null;
 function talk(b,t){const k=T(t),tp=k.topics;let q=tp.find(x=>x.id===selT)||tp[0];selT=q?q.id:null;const g=mk('div','qg'),l=mk('div','ql'),d=mk('div','qd lqd'),seen=new Set();
  l.appendChild(lab('Opening line',fld({v:k.greet,ta:1,ph:'First message, optional',set:v=>k.greet=v})));
  const walk=(p,dp)=>tp.filter(x=>(x.parent||'')===p&&!seen.has(x.id)).forEach(x=>{seen.add(x.id);const e=mk('div','qi'+(x===q?' a':''),`<div class="n">${esc(x.q||'Untitled')}</div><div class="s">${dp?'Follow-up':'Always there'}${x.once?' · once':''}${needs(x)?' 🔒':''}</div>`);e.style.marginLeft=dp*14+'px';e.onclick=()=>{selT=x.id;if(sel)sel={k:'topic',i:tp.indexOf(x)};renderPlayer();renderDM()};l.appendChild(e);walk(x.id,dp+1)});walk('',0);tp.forEach(x=>{if(!seen.has(x.id)){x.parent='';walk('',0)}});
  const add=p=>{const n={id:uid(),q:'New question',a:'',parent:p,once:false,fx:{rep:0,flag:'',items:''}};tp.push(n);selT=n.id;sel=null;redraw();const e=$('mb').querySelector('.lask');if(e){e.focus();e.select()}};l.appendChild(btn('+ Add question',()=>add(''),'pri'));
  if(q){const i=tp.indexOf(q),fx=q.fx=q.fx||{},c=mk('div','tkl lchat'),y=mk('div','tkm y'),n=mk('div','tkm n');y.append(mk('b','w','Player asks'),fld({v:q.q,ta:1,c:'lask',ph:'What the player asks',set:v=>{q.q=v.replace(/\n/g,' ');const z=l.querySelector('.qi.a .n');if(z)z.textContent=q.q||'Untitled'}}));n.append(mk('b','w',esc(CUR.name)+' answers'),fld({v:q.a,ta:1,ph:'The answer. A blank line starts a new message.',set:v=>q.a=v}));c.append(y,n);d.appendChild(c);
   const below=id=>{const o=new Set([id]);let z;do{z=o.size;tp.forEach(x=>{if(o.has(x.parent))o.add(x.id)})}while(o.size>z);return o},kids=below(q.id);
   d.appendChild(mk('div','grp','The first time it is asked'));const r=mk('div','lrw');r.append(lab('Standing',fld({v:fx.rep||0,num:1,set:v=>fx.rep=v})),lab('Turn on story flag',fld({v:fx.flag,list:'flagdl',ph:'none',set:v=>fx.flag=v.trim()})));d.appendChild(r);d.appendChild(fld({v:fx.items,ta:1,ph:'Items handed over, one per line',set:v=>fx.items=v}));
   d.appendChild(mk('div','grp','Rules'));const o=mk('div','lrw');o.append(lab('Appears',fld({v:q.parent||'',opts:[['','Always']].concat(tp.filter(x=>!kids.has(x.id)).map(x=>[x.id,'After: '+String(x.q).slice(0,34)])),re:1,set:v=>q.parent=v})),lab('Only once',fld({v:q.once,chk:1,set:v=>q.once=v})));d.appendChild(o);if(needs(q))d.appendChild(mk('div','dim',esc(needs(q))));
   const f=mk('div','lfoot');f.append(btn('+ Follow-up question',()=>add(q.id)),btn('Requirements',()=>choose('topic',i)),btn('Remove',()=>{tp.splice(i,1);tp.forEach(x=>{if(x.parent===q.id)x.parent=q.parent||''});sel=null;redraw()}));d.appendChild(f)}else d.innerHTML='<div class="dim">No questions yet.</div>';
  g.append(l,d);b.appendChild(g)}
 function payBar(){const d=$('deal');d.innerHTML='';if(isLoc())return;d.append(lab('Takes',fld({v:CUR.pay||'cash',opts:[['cash','Hard cash only'],['acct','Bank account only'],['both','Cash or bank account']],set:v=>CUR.pay=v})));if(!CUR.qm)d.append(lab('Markup %',fld({v:CUR.markup,num:1,set:v=>CUR.markup=v,re:1})));d.append(lab('Quartermaster',fld({v:CUR.qm,chk:1,re:1,t:'Gives gear against an allowance instead of money',set:v=>CUR.qm=v})));const t=tab();if(t.type==='goods')d.append(lab('Endless stock',fld({v:t.inf,chk:1,re:1,set:v=>t.inf=v})));$('wal').innerHTML='<span>Only you see these controls. Players see their deal and wallet here.</span>'}
 function after(){document.body.classList.toggle('led',LEon);document.body.classList.toggle('lsr',CUR.side==='r');document.body.classList.toggle('lopen',open);document.body.classList.toggle('ldw',LEon&&!!pan);CE.forEach(i=>{$(i).contentEditable=LEon?'plaintext-only':'false'});
  {const s=$('player').style;['lsay','ctx','catpick'].filter($).forEach(i=>['--rgb','--amber','--amber2','--line','--panel'].forEach(v=>$(i).style.setProperty(v,s.getPropertyValue(v))))}
  if(!LEon){bar();return}
  $('prompt').style.display='none';$('demoBack').style.display='none';$('speech').classList.remove('show');texts();say();
  if(!open)return;const b=$('mb'),t=tab(),y=b.scrollTop,qy=[...b.querySelectorAll('.ql,.qd')].map(e=>e.scrollTop);b.classList.remove('linert');b.querySelectorAll('.lnote').forEach(e=>e.remove());tabsUI();
  if(isLoc()){b.innerHTML='';b.appendChild(fld({v:CUR.desc,ta:1,c:'ldesc',ph:'What players read when they step inside',set:v=>CUR.desc=v}));payBar();return}
  if(t.type==='repair'||t.type==='exchange'||t.type==='buyback'){const n=mk('div','lnote',t.type==='repair'?'This is what the player sees, with sample gear. ':t.type==='buyback'?'This is what the player sees, with sample loot. ':'The exchange runs on the live rate, so there is nothing to list. ');n.appendChild(btn(t.type==='repair'?'What is repaired, and prices':t.type==='buyback'?'What is bought, and prices':'Tab settings',()=>{sel=null;panel('tab',1)}));b.prepend(n);b.classList.add('linert');payBar();return}
  b.innerHTML='';(t.type==='tasks'?tasks:t.type==='talk'?talk:goods)(b,t);payBar();b.scrollTop=y}
 /* ---- what the trader says, edited in the box where it appears ---- */
 let pi=0;
 function sayKeys(){return evl().map(([k,l])=>[k,l]).concat(LLN.map((n,i)=>['ll'+i,'Opens, for a '+n])).concat(open&&!isLoc()?[['tab','Opens the "'+tab().name+'" tab']]:[])}
 function sayGet(){return snd==='tab'?tab().line||'':/^ll/.test(snd)?(CUR.openLL||[])[+snd[2]]||'':((CUR.lines||{})[snd]||[]).join('\n')}
 function say(){const s=$('lsay');if(s.contains(document.activeElement))return;const K=sayKeys();if(!K.some(k=>k[0]===snd))snd='open';s.innerHTML='';const h=mk('div','lsh');h.appendChild(mk('span','w',esc(CUR.name)+' says when'));const o=fld({v:snd,opts:K,set:()=>{}});o.oninput=()=>{snd=o.value;o.blur();say()};h.appendChild(o);h.appendChild(btn('▶ Hear it',()=>{const a=sayGet().split('\n').map(x=>x.trim()).filter(Boolean);if(!a.length)return toast('Nothing written for that yet');play(a[pi++%a.length])},'','Shows the line the way players see it'));s.appendChild(h);
  s.appendChild(fld({v:sayGet(),ta:1,c:'lsl',ph:/^ll/.test(snd)?'Empty: uses the ordinary opening lines':'One line per row. One is picked at random.',set:v=>{if(snd==='tab')tab().line=v;else if(/^ll/.test(snd))(CUR.openLL=CUR.openLL||['','','',''])[+snd[2]]=v.replace(/\n/g,' ');else(CUR.lines=CUR.lines||{})[snd]=v.split('\n').map(x=>x.trim()).filter(Boolean)}}))}
 function play(t){LEon=false;sayEv('',t);LEon=true;const s=$('lsay');s.style.visibility='hidden';$('speech').style.zIndex=20;setTimeout(()=>{s.style.visibility='';$('speech').style.zIndex=''},2600+t.length*56+300)}
 /* ---- side panel: the full settings, showing only what you clicked ---- */
 const PAN=[['who','Details'],['scene','Scene'],['look','Look'],['tab','This tab'],['people','Players'],['story','Story'],['map','Map']];
 const nameP=()=>PAN.filter(p=>!(p[0]==='tab'&&(isLoc()||!open))&&!(isLoc()&&p[0]==='people'));
 function panel(p,keep){if(!keep)sel=null;pan=pan===p&&!keep?'':p;draw();after()}
 function choose(k,i){sel={k,i};pan='tab';renderDM();after()}
 const F=(c,s)=>c.matches(s)||!!c.querySelector(s);
 function filter(){const e=$('ed'),kids=[];[...e.children].forEach(c=>c.classList.contains('trw')?kids.push(...c.children):kids.push(c));
  const f=n=>'[data-f="'+n+'"]';let inTab=false,prev='who';const tags=kids.map(c=>{
   if(c.tagName==='H3'&&F(c,'#addTab')){inTab=true;return prev='x'}
   if(F(c,'#flNew')||c.id==='flagdl'){inTab=false;return prev='story'}if(F(c,'#giveIt'))return prev='story';
   if(c.classList.contains('grp')&&/^Standing with/.test(c.textContent)){inTab=false;return prev='people'}if(c.id==='stand')return prev='people';if(F(c,'#repU'))return prev='x';
   if(inTab){if(F(c,'[data-et]')||c.classList.contains('lst')||c.id==='addIt'||c.id==='addCat'||c.id==='addQ'||c.id==='addTk')return prev='x';if(F(c,'[data-tk="g"]'))return prev='x';if(c.tagName==='DETAILS'&&/individual listings/.test(c.firstElementChild.textContent))return 'item';if(c.classList.contains('qe'))return tab().type==='talk'?'topic':'task';return prev='tab'}
   if(F(c,[f('font'),f('intro'),f('after'),f('mstyle'),f('mfont'),f('manim'),f('bstyle'),f('rad'),f('side'),'[data-acc]'].join()))return prev='look';
   if(F(c,f('scene')))return prev='x';if(F(c,[f('markup'),f('pay'),'[data-qmf]','[data-ln]'].join()))return prev='x';
   if(c.classList.contains('grp')&&c.textContent==='Appearance')return prev='look';
   if(F(c,'[data-f],[data-fac],#logoIn'))return prev='who';return prev});
  const want=pan==='tab'&&sel?sel.k:pan;let n=-1;
  kids.forEach((c,i)=>{let on=tags[i]===want;if(want==='task'||want==='topic'){if(tags[i]===want){n++;on=n===sel.i}}c.classList.toggle('lhide',!on)});
  if(want==='item'){const d=kids[tags.indexOf('item')];if(d){d.open=true;d.classList.add('lone');[...d.querySelectorAll(':scope>.qe')].forEach((q,i)=>{q.classList.toggle('lhide',i!==sel.i);if(i===sel.i)q.querySelectorAll('details').forEach(x=>x.open=true)})}}
  if(want==='task'||want==='topic')e.querySelectorAll('.qe:not(.lhide) details').forEach(x=>x.open=true)}
 function draw(){if(mode==='all')return;const w=$('ldr');w.style.display=pan?'':'none';bar();if(!pan)return;if(!nameP().some(p=>p[0]===pan))pan='who';
  const h=$('ldh');h.innerHTML=nameP().map(p=>`<span class="${p[0]===pan?'a':''}" data-p="${p[0]}">${p[1]}</span>`).join('')+'<span class="lx2" title="Close">✕</span>';h.querySelectorAll('[data-p]').forEach(s=>s.onclick=()=>{sel=null;pan=s.dataset.p;draw()});h.querySelector('.lx2').onclick=()=>{pan='';draw();after()};
  const b=$('ldb'),x=$('ldx');x.innerHTML='';$('ed').style.display=pan==='scene'||pan==='map'?'none':'';$('plc').style.display=pan==='map'?'':'none';rcCard.style.display=pan==='people'?'':'none';
  if(pan==='scene')scenes(x);else if(pan!=='map')filter();
  if(sel&&pan==='tab'){x.appendChild(btn('← All settings for this tab',()=>{sel=null;draw();after()}))}
  if(pan==='look'){x.appendChild(btn('▶ Play the walk-up',intro));x.appendChild(mk('div','dim','Drag the shop window by its title to put it on the other side.'))}
  if(pan==='story')x.appendChild(mk('div','dim','Flags belong to the whole campaign, not just this trader.'))}
 /* ---- scenes, as pictures ---- */
 const scName=k=>k==='wren'?'Port':k==='wolf'?'Forest':String(LAYSETS[k].name||k).replace(/^Scene: /,'');
 function scenes(x){const cur=LAYSETS[CUR.scene]?CUR.scene:'wren',g=mk('div','lscn');Object.keys(LAYSETS).forEach(k=>{if(LAYSETS[k].old&&k!==cur)return;const d=mk('div','lth'+(k===cur?' a':''));LAYSETS[k].l.forEach(l=>{const i=new Image();i.src=l[0];d.appendChild(i)});d.appendChild(mk('span','',esc(scName(k))));d.onclick=()=>{CUR.scene=k;depth=null;redraw()};g.appendChild(d)});x.appendChild(g);
  x.appendChild(btn('+ New scene from my pictures',()=>$('scUp').click(),'pri'));x.appendChild(mk('div','dim','Pick the layers together, back to front. They are sorted by file name, so 01, 02, 03 works. Cut-out PNGs or WebPs give depth; one picture works too.'));
  {const c=lab('',fld({v:CUR.cam!==false,chk:1,set:v=>{CUR.cam=v?undefined:false;if(v)delete CUR.cam;$('scan').style.display=v?'':'none'}}));c.classList.add('lck');c.firstChild.remove();c.appendChild(mk('span','','Camera lines over the scene'));x.appendChild(c);
   x.appendChild(btn('Use this for every trader',()=>{const off=CUR.cam===false;D.traders.forEach(t=>{if(off)t.cam=false;else delete t.cam});redraw();toast('Camera lines are now '+(off?'off':'on')+' for every trader.')}))}
  if(/^my_/.test(cur)&&LAYSETS[cur].l.length){x.appendChild(mk('div','grp','How much each layer moves'));const v=LAYSETS[cur].l.map(l=>l[1]);v.forEach((m,i)=>{const r=mk('input');r.type='range';r.min=0;r.max=1;r.step=.01;r.value=m;r.oninput=()=>{v[i]=+r.value;if(L[i])L[i][1]=v[i];ap.disabled=false};x.appendChild(lab(i===0?'Back':i===v.length-1?'Front':'Layer '+(i+1),r))});
   const ap=btn('Save layer movement',()=>{const o=LAYSETS[cur],nk='my_'+uid();LAYSETS[nk]=Object.assign({},o,{l:o.l.map((l,i)=>[l[0],v[i]].concat(l.slice(2)))});o.old=1;D.traders.forEach(t=>{if(t.scene===cur)t.scene=nk});redraw();toast('Saved for every place that uses this scene.')});ap.disabled=true;x.appendChild(ap)}}
 /* ---- the bar on top ---- */
 function newPlace(loc){const t=newTrader();if(loc){t.type='location';t.name='New Location';t.fac='';t.desc='';t.tabs=[{id:uid(),name:'About',type:'services',items:[]}]}D.traders.push(t);use(t);open=false;pan='who';redraw();if(!loc){const n=$('apName');n.focus()}}
 function use(t){commit();CUR=t;selTab=edTab=0;sel=null;cart={};pi=0;depth=null}
 function del(){const id=CUR.id,i=D.traders.indexOf(CUR),n=CUR.name;pos[id]=[CUR.lat,CUR.lon,CUR.live];commit();D.traders.splice(i,1);H.send({t:'deleted',id});if(!D.traders.length)D.traders.push(newTrader());CUR=D.traders[Math.min(i,D.traders.length-1)];selTab=edTab=0;sel=null;redraw();toast(n+' deleted. Undo brings it back.')}
 function bar(){if(!$('lbar'))return;const s=$('lpick'),h=D.traders.map(t=>`<option value="${t.id}" ${t===CUR?'selected':''}>${t.live?'● ':''}${esc(t.name)}${t.type==='location'?' (location)':''}</option>`).join('');if(document.activeElement!==s&&s.innerHTML!==h){s.innerHTML=h}s.value=CUR.id;
  $('lun').disabled=mode==='try'||!hist.length;$('lre').disabled=mode==='try'||!fut.length;document.querySelectorAll('#lbar [data-m]').forEach(b=>b.classList.toggle('a',b.dataset.m===mode));document.querySelectorAll('#lbar [data-s]').forEach(b=>b.classList.toggle('a',(b.dataset.s==='in')===open));$('lin').textContent=isLoc()?'Inside':'Shop';
  $('lstage').style.display=mode==='edit'?'':'none';$('lset').style.display=mode==='edit'?'':'none';$('lset').classList.toggle('a',!!pan);$('lrep').style.display=mode==='try'?'':'none';$('lrep').value=ll(D.player.rep);$('llive').classList.toggle('a',!!CUR.live);$('llive').textContent=CUR.live?'● Live':'Not live';$('llive').title=CUR.live?'Players can see and visit. Click to hide.':'Players cannot see this yet. Click to go live.';const n=D.pending.length;$('lpen').style.display=n&&mode==='edit'?'':'none';$('lpen').textContent=n+' waiting';$('ladd2').disabled=mode==='try';s.disabled=mode==='try'}
 let dmHome,edHome,plHome,rcCard,rcHome;
 function home(all){if(all){edHome.appendChild($('ed'));plHome.insertAdjacentElement('afterend',$('plc'));rcHome.appendChild(rcCard);$('ed').style.display=$('plc').style.display=rcCard.style.display='';document.querySelectorAll('.lhide').forEach(e=>e.classList.remove('lhide'))}else $('ldb').append($('ed'),$('plc'),rcCard)}
 const KP=['name','w','q','asked','talk','items','acct','reps','repts','gear','have'];
 function enterTry(){commit();clearTimeout(H._d);H.save();saved=JSON.stringify({t:D.traders,f:D.flags,x:D.extraFlags,r:D.receipts,p:D.pending,k:KP.reduce((o,k)=>{if(D.player[k]!==undefined)o[k]=D.player[k];return o},{}),id:CUR.id})}
 function leaveTry(){if(!saved)return;const o=JSON.parse(saved);D.traders=o.t;D.flags=o.f;D.extraFlags=o.x;D.receipts=o.r;D.pending=o.p;KP.forEach(k=>{if(k in o.k)D.player[k]=o.k[k];else delete D.player[k]});CUR=D.traders.find(t=>t.id===o.id)||D.traders[0];selTab=Math.min(selTab,CUR.tabs.length-1);cart={};saved=null}
 function go(m){if(m===mode&&ready){return}const was=mode;if(was==='try')leaveTry();closeInsp();ctxHide();clearInterval(sayEv.iv);$('speech').classList.remove('show');mode=m;LEon=m==='edit';$('mb').classList.remove('linert');apOff();
  if(m==='try')enterTry();
  if(m==='all'){home(1);view='dm';$('dm').classList.add('on');$('player').style.visibility='hidden';edTab=selTab;after();renderDM()}else{home(0);view='player';$('dm').classList.remove('on');$('player').style.visibility='visible';apDismissed=false;if(m==='try'){open=false;selTab=0}renderPlayer();renderDM()}
  $('lside').style.display=m==='edit'?'':'none';if(m!=='try')settle();bar()}
 function build(){dmHome=$('dm');edHome=$('ed').parentNode;plHome=$('plc').previousElementSibling;rcCard=$('pend').closest('.card');rcHome=rcCard.parentNode;
  const b=mk('div','',`<select id="lpick" title="Which place you are editing"></select><button id="ladd2">New / More ▾</button><i></i><button id="lun" title="Undo (Ctrl+Z)">↶ Undo</button><button id="lre" title="Redo (Ctrl+Y)">↷</button><i></i><span class="lsg"><button data-m="edit">Edit</button><button data-m="try" title="Use it as a player would. Nothing you do here is kept.">Try it</button><button data-m="all" title="Every setting on one page">All settings</button></span><span id="lstage"><i></i><span class="lsg"><button data-s="out">Walk-up</button><button data-s="in" id="lin">Shop</button></span></span><select id="lrep" title="Loyalty of the pretend player">${LOY.map(l=>`<option value="${l[0]}">Loyalty ${l[1]}</option>`).join('')}</select><span class="lgap"></span><button id="lpen"></button><button id="llive"></button><button id="lset">Settings</button>`);b.id='lbar';document.body.appendChild(b);
  const s=mk('div','','<div id="ldr"><div id="ldh"></div><div id="ldb"><div id="ldx"></div></div></div><div id="lsay"></div>');s.id='lside';document.body.appendChild(s);document.body.appendChild($('ctx'));document.body.appendChild($('toast'));
  $('lpick').onchange=e=>{const t=D.traders.find(x=>x.id===e.target.value);e.target.blur();if(t){use(t);renderPlayer();renderDM();settle()}};
  $('ladd2').onclick=e=>{const c=f=>()=>{commit();f()};ctxShow(e,[['New trader',()=>newPlace()],['New location',()=>newPlace(1)],['Duplicate '+CUR.name,c(()=>{$('dupTr').click();selTab=0;sel=null;renderPlayer()})],['Import from a file',c(()=>$('impTr').click())],['Export '+CUR.name,()=>$('expOne').click()],['Export all',()=>$('expAll').click()],['Place on the map',()=>H.send({t:'pickmap',id:CUR.id})],['Delete '+CUR.name,del]])};
  $('lun').onclick=undo;$('lre').onclick=redo;b.querySelectorAll('[data-m]').forEach(x=>x.onclick=()=>go(x.dataset.m));b.querySelectorAll('[data-s]').forEach(x=>x.onclick=()=>stage(x.dataset.s==='in'));
  $('lrep').onchange=e=>{D.player.rep=LLT[+e.target.value];e.target.blur();renderPlayer()};$('llive').onclick=()=>{if(saved)return;if(!CUR.live&&CUR.lat==null&&!CUR.remote){pan='map';draw();after();return toast('Put '+CUR.name+' on the map first')}CUR.live=!CUR.live;H.send({t:'live',id:CUR.id,live:CUR.live});renderDM()};
  $('lset').onclick=()=>panel(pan||(open?'tab':'who'));$('lpen').onclick=()=>{pan='people';sel=null;draw();after()};
  ce('apName',()=>CUR.name,v=>CUR.name=v||'Unnamed','Click to rename');ce('mn',()=>CUR.name,v=>CUR.name=v||'Unnamed','Click to rename');ce('apU',()=>CUR.unit||'',v=>CUR.unit=v.trim(),'Click to set the unit');ce('loc',()=>CUR.loc||'',v=>CUR.loc=v,'Click to change the location name');ce('sub',()=>CUR.hud==null?'':CUR.hud,v=>CUR.hud=v,'Click to change this header line');
  ce('apF',()=>CUR.fac,v=>{const f=FACS.find(x=>x.name.toLowerCase()===v.trim().toLowerCase());CUR.fac=f?f.name:v;CUR.facId=f?f.id:''},'Click to change the faction');$('apF').addEventListener('mousedown',e=>{if(LEon){e.preventDefault();pan='who';sel=null;draw();after()}});
  const lg=e=>{if(!LEon)return;e.preventDefault();e.stopPropagation();ctxShow(e,[['Choose a faction',()=>{pan='who';sel=null;draw();after()}],['Use my own logo',()=>$('logoIn').click()]].concat(CUR.logo?[['Back to the faction logo',()=>{CUR.logo='';redraw()}]]:[]))};$('logo').addEventListener('click',lg);$('apLogo').addEventListener('click',lg);
  $('mf').addEventListener('click',()=>{if(LEon){pan='who';sel=null;draw();after()}});
  $('player').addEventListener('dblclick',e=>{if(LEon&&!e.target.closest('#menu,#ap,.hud,#insp')){pan='scene';sel=null;draw();after()}});
  {const m=$('mh');m.addEventListener('pointerdown',e=>{if(!LEon||e.target.closest('button,.lce,#logo,#mf'))return;e.preventDefault();const x=e.clientX;m.setPointerCapture(e.pointerId);const mv=v=>{$('menu').style.transform=`translateX(${v.clientX-x}px)`},up=v=>{m.removeEventListener('pointermove',mv);m.removeEventListener('pointerup',up);m.removeEventListener('pointercancel',up);$('menu').style.transform='';const r=CUR.side==='r',dx=v.clientX-x;if(v.type==='pointerup'&&Math.abs(dx)>innerWidth*.15&&(dx<0)===r){CUR.side=r?'l':'r';redraw()}};m.addEventListener('pointermove',mv);m.addEventListener('pointerup',up);m.addEventListener('pointercancel',up)})}
  $('ldr').addEventListener('input',()=>H.dirty());$('ldr').addEventListener('change',()=>H.dirty());$('ldr').addEventListener('click',e=>{if(e.target.closest('button,.tl'))H.dirty()});
  addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&mode!=='try'&&/^[zy]$/i.test(e.key)){e.preventDefault();const a=document.activeElement;if(a&&a.blur)a.blur();e.key.toLowerCase()==='y'||e.shiftKey?redo():undo()}else if(LEon&&e.key==='Escape'&&$('catpick')&&$('catpick').classList.contains('on')){$('catpick').classList.remove('on')}else if(LEon&&e.key==='Escape'){if(INSP)closeInsp();else ctxHide()}},true);
  addEventListener('contextmenu',e=>{if(LEon&&!e.target.closest('input,textarea,#menu'))e.preventDefault()})}
 function stage(inside){if(!LEon||inside===open)return;open=inside;apDismissed=false;sel=null;if(!inside&&pan==='tab')pan='';if(open)apOff();renderPlayer();draw()}
 function start(){if(!$('lbar'))build();mode='';ready=false;saved=null;hist=[];fut=[];go('edit');ready=true;settle();bar()}
 return {start,after,still,apOff,draw,get mode(){return mode},undo,redo,commit}
})();
