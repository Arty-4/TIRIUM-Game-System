#!/usr/bin/env python3
"""Builds the DM Dashboard page players' GM runs: base page (src/dm) + the desktop shell in this folder.
usage: patch.py <base.html> <out.html> <this folder>   (tools/build_dm.py calls this for you)   Stops if the Dashboard code it hooks into has changed."""
import re,sys,base64,os
src,out,here=sys.argv[1:4]
t=open(src,encoding='utf8').read(); ws=lambda n:open(os.path.join(here,'ws',n),encoding='utf8').read()
def one(a,b,n=1):
    global t
    c=t.count(a)
    if c!=n: sys.exit(f'hook changed: found {c}, expected {n}: {a[:90]!r}')
    t=t.replace(a,b)
# --- every "is this screen showing" test becomes "is this window open"
i=t.index('function render() {'); j=t.index('/* right-click the mission map: teleport connected players',i)
old=t[i:j]; body=old
k=old.index("if (V.view === 'map')"); k2=old.index('if (V.modal)',k)
paint=old[k:k2].rstrip()
paint=re.sub(r"V\.view === '(\w+)'",r"v === '\1'",paint).replace("$('#app')","host")
one_=lambda a,b:paint.replace(a,b)
assert paint.count('<div id="env-host"></div>')==2
p=paint.rindex('<div id="env-host"></div>'); paint=paint[:p]+'<div id="env-host-wx"></div>'+paint[p+len('<div id="env-host"></div>'):]
new="function render() { WK.render(); }\n/* paints one screen into its own window; the shell decides when */\nfunction dmPaint(v, host) {\n    "+paint+"\n}\n"
t=t[:i]+'\x00RENDER\x00'+t[j:]
t=re.sub(r"V\.view === '(\w+)'",r"dmIs('\1')",t); t=re.sub(r"V\.view !== '(\w+)'",r"!dmIs('\1')",t)
t=t.replace('\x00RENDER\x00',new)
one("const $ = s => document.querySelector(s);\nfunction toast","const $ = s => document.querySelector(s);\nfunction dmIs(v) { return WK.vis(v); }\nfunction toast")
# --- live repaints that wrote to the old single page
one("if (dmIs('sq')) { $('#app').innerHTML = sqShell(); }","if (dmIs('sq')) { WK.host('sq').innerHTML = sqShell(); }")
one("a.dataset.ini) return; $('#app').innerHTML = inShell();","a.dataset.ini) return; WK.host('ini').innerHTML = inShell();")
one("if (nb) nb.innerHTML = mgNpcsHtml(); return; }","if (nb && !(nb.contains(document.activeElement) && mgTyping())) nb.innerHTML = mgNpcsHtml(); }")
one("a.closest('#np-body,#mg-pane,#modal')","a.closest('#np-body,#mg-pane,.wkm')")
# --- soundboard and traders: frames live inside their own windows
a=t.index("function sbSync() {"); b=t.index("function dmStrip()",a); t=t[:a]+"function sbSync() { if (dmIs('sb')) sbEnsure(); }\n"+t[b:]
a=t.index("const h = document.getElementById('trdhost'); if (!h) return; const on = dmIs('trd');"); b=t.index("function placeMenuItems",a); t=t[:a]+"ensureFrame();\n    }\n    "+t[b:]
# --- weather gets its own holder so Custom Map and Weather can be open together
a=t.index("function mountWx() {"); one2="document.getElementById('env-host')"; b=t.index(one2,a); t=t[:b]+"document.getElementById('env-host-wx')"+t[b+len(one2):]
# --- dialogs become windows
one("V.modal = html; $('#modal').innerHTML = '<div class=\"box\">' + html + '</div>'; $('#modal').classList.remove('hidden');","WK.dialog(html);")
one("function cbDialog() {\n","let cbMute = false;\nfunction cbDialog() {\n    if (cbMute) { if (WK.FN.combat) WK.FN.combat.tick(); return; }\n")
one("function lmShown() { return !!(V.modal && V.modal.indexOf('data-lmroot') >= 0); }","function lmShown() { return WK.vis('lm'); }")
one("function cbShown() { return !!(V.modal && V.modal.indexOf('data-cbroot') >= 0); }","function cbShown() { return WK.vis('cb'); }")
# --- the mission map stays alive between clicks instead of being rebuilt
one("center: d.center, ao: d.ao, items: d.items }; save(); } });","center: d.center, ao: d.ao, items: d.items }; WK.mref = S.mission; save(); } }); WK.mref = S.mission;")
# --- heights follow the window, not the screen
cut=t.index('<script type="text/plain" id="sb-src">'); head,tail=t[:cut],t[cut:]
head=head.replace('calc(100vh -','calc(var(--wh,100vh) -'); t=head+tail
# --- theme registry
one("const DMT = { list: [['default', 'Division (default)']","const DMT = { list: [['ws', 'Workstation'], ['modern', 'Modern'], ['sheet', 'Character Sheet'], ['default', 'Division']")
one("localStorage.getItem('tirium_dm_theme') || 'default'","localStorage.getItem('tirium_dm_style') || 'ws'"); one("localStorage.setItem('tirium_dm_theme', id)","localStorage.setItem('tirium_dm_style', id)")
one('X.open = true; modal(panel());','X.open = true; modal(panel()); WK.xoff = () => { X.open = false; };')
# a file page cannot reach into the trader frame, so its look goes in when the frame is made
one("f.src = URL.createObjectURL(new Blob([u], { type: 'text/html' }));","f.src = URL.createObjectURL(new Blob([u, WK.frameLook()], { type: 'text/html' }));")
i=t.index("function menuView() {"); j=t.index("let h = '<div class=\"row\"",i); assert j-i<900; t=t[:j]+"let h = WK.addBar + '<div class=\"row\""+t[j+len("let h = '<div class=\"row\""):]
# --- live trader editor: goes into the trader page itself
m=re.search(r"const UI_B64 = '([A-Za-z0-9+/=]+)'",t); keep=t
t=base64.b64decode(m[1]).decode('utf8')
# added code is padded with spaces to a multiple of 3 bytes, so the unchanged rest encodes to the same text as in the base page (dual.py shares it)
_one=one; pad=lambda a,b:b+' '*(-(len(b.encode())-len(a.encode()))%3); one=lambda a,b:_one(a,pad(a,b))
one("const $=id=>document.getElementById(id),esc=","var LEon=false;\nconst $=id=>document.getElementById(id),esc=")
one("function sayEv(k,own){","function sayEv(k,own){if(LEon)return;")
one("function renderPlayer(){renderPlayer0();H.persist()}","function renderPlayer(){renderPlayer0();if(MODE==='dm'&&$('lbar'))LE.after();H.persist()}")
one("if(want&&!apOn)apShow();else if(!want&&apOn&&!apLeaving)apHide(true);","if(LEon){want?LE.still():LE.apOff()}else if(want&&!apOn)apShow();else if(!want&&apOn&&!apLeaving)apHide(true);")
one("addEventListener('keydown',e=>{if(view!=='player')return;","addEventListener('keydown',e=>{if(view!=='player'||LEon||/INPUT|TEXTAREA|SELECT/.test(e.target.tagName))return;")
one("function renderDM(){H.dirty();","function renderDM(){const l=MODE==='dm'&&$('lbar'),y=l&&$('ldb').scrollTop;if(LEon)edTab=selTab;renderDM0();if(l){LE.draw();$('ldb').scrollTop=y}}\nfunction renderDM0(){H.dirty();")
one("function reqOK(o){","function reqOK(o){if(LEon)return{ok:true,why:[]};")
one("function apLeave(){","function apLeave(){if(LEon)return;")
one("renderPlayer();renderDM();postAcc()}\n else if(m.t==='cur')","if(MODE==='dm')LE.start();else{renderPlayer();renderDM()}postAcc()}\n else if(m.t==='cur')")
one("addEventListener('message',ev=>{const m=ev.data;if(!m||!m.tr)return;",ws('live.js')+"\naddEventListener('message',ev=>{const m=ev.data;if(!m||!m.tr)return;")
i=t.rindex('</style>'); t=t[:i]+pad('',ws('live.css'))+t[i:]; one=_one
t=keep[:m.start(1)]+base64.b64encode(t.encode()).decode()+keep[m.end(1):]
themes=''.join(f'<script type="text/plain" id="dmt-src-ws{s}">{ws("theme"+s+".css")}</script>' for s in('','-fr','-trd'))+''.join(f'<script type="text/plain" id="dmt-src-modern{s}">{ws("theme-modern"+s+".css")}</script>' for s in('','-fr','-trd'))+''.join(f'<script type="text/plain" id="dmt-src-sheet{s}">{ws("theme-sheet"+s+".css")}</script>' for s in('','-fr','-trd'))
one('<script type="text/plain" id="dmt-src-aero-fr">','<script type="text/plain" id="dmt-src-aero2">'+ws('theme-aero-add.css')+'</script><script type="text/plain" id="dmt-src-aero-fr">')
one("function dmtSrc(k) { const e = document.getElementById('dmt-src-' + k); return e ? e.textContent : ''; }","function dmtSrc(k) { const e = document.getElementById('dmt-src-' + k); return e ? e.textContent + (k === 'aero' ? document.getElementById('dmt-src-aero2').textContent : '') + (k.indexOf('sheet') === 0 ? WK.toneCss(k) : '') : ''; }")
# --- leaflet travels with the app, so the map tools never wait on a download
lf=os.path.join(here,'leaflet'); css=open(lf+'/leaflet.css').read()
css=re.sub(r'url\(images/([\w.-]+)\)',lambda m:'url(data:image/png;base64,'+base64.b64encode(open(lf+'/images/'+m[1],'rb').read()).decode()+')',css)
leaf='<style id="tm-lf-css">'+css+'</style><script id="tm-lf-js">'+open(lf+'/leaflet.js').read().replace('</script','<\\/script')+'</script>'
fonts=''
for fam,wt,fn in(('WSVGA','400','vt323-latin-400-normal'),('WSUI','400','arimo-latin-400-normal'),('WSUI','700','arimo-latin-700-normal')):
    fonts+="@font-face{font-family:%s;font-weight:%s;src:url(data:font/woff2;base64,%s)}"%(fam,wt,base64.b64encode(open(f'{here}/fonts/{fn}.woff2','rb').read()).decode())
img=lambda n:'data:image/%s;base64,'%n.rsplit('.',1)[1]+base64.b64encode(open(f'{here}/img/{n}','rb').read()).decode()
themes+='<script type="text/plain" id="dmt-src-default-trd">'+ws('theme-default-trd.css')+'</script>'
one('<header id="top" class="sticky"></header>\n<main id="app"></main>\n<div id="sbhost" style="display:none"></div>\n<div id="modal" class="hidden"></div>',
 '<header id="top" hidden></header><div id="wk"></div>'+themes+leaf+'<script>window.WK_SEAL="'+img('seal.webp')+'";</script>')
one('/* ===== Top navigation: four tabs with sub-tabs and a live status strip ===== */',ws('icons.js')+'\n'+ws('shell.js')+'\n/* ===== Top navigation ===== */')
# --- player combat: several squads at once, and a distance per player (the sheets already accept this)
one("function cbBody() {\n    const C = cbS(), sq = cbSq(), fac = sq ? ((facById(sq.faction) || {}).name || sq.name) : '', en = [];\n    if (sq) sq.members.forEach(m => {","function cbBody(cid) {\n    const C = cbS(), en = [];\n    cbSqs().forEach(sq => { const fac = (facById(sq.faction) || {}).name || sq.name; sq.members.forEach(m => {")
one("b: cbBand(C.mem[m.id]), e: Number(m.evasion) || 10, s: cbState(m) }); });","b: cbBandFor(cid, sq, m), e: Number(m.evasion) || 10, s: cbState(m) }); }); });")
one("const b = cbBody(); (cids || Object.keys(C.to)).forEach(c => {","(cids || Object.keys(C.to)).forEach(c => { const b = cbBody(c);")
one("function cbState(m) {","function cbSqs() { const C = cbS(); return S.squads.filter(s => s.members && s.members.some(m => C.mem[m.id] != null)); }\nfunction cbFind(id) { for (const s of cbSqs()) { const m = s.members.find(x => x.id === id); if (m) return [s, m]; } return [null, null]; }\nfunction cbState(m) {")
one("const C = cbS(), i = C.pend.findIndex(x => x.id === id); if (i < 0) return; const p = C.pend.splice(i, 1)[0], sq = cbSq(),","const C = cbS(), i = C.pend.findIndex(x => x.id === id); if (i < 0) return; const p = C.pend.splice(i, 1)[0], sq = cbSqs()[0],")
one("const m = sq.members.find(x => x.id === it.tid); if (!m) return;","const m = cbFind(it.tid)[1]; if (!m) return;")
one("const sq = cbSq(), say = (ok, msg, lines)","const sq = cbSqs()[0], say = (ok, msg, lines)")
one("const m = sq.members.find(x => x.id === t.tid); if (!m) return;","const [ms, m] = cbFind(t.tid); if (!m) return;")
one("items.push({ tid: m.id, tn: cbName(sq, m), hits });","items.push({ tid: m.id, tn: cbName(ms, m), hits });")
one("if (!C || !C.on) return; const sq = cbSq(); if (!sq || sq.members.indexOf(sol) < 0 || C.mem[sol.id] == null) return;","if (!C || !C.on || !C.mem || C.mem[sol.id] == null) return;")
one("return !!(C && C.on && C.sq === sid); }","return !!(C && C.on && cbSqs().some(s => s.id === sid)); }")
one("return !!(C && C.on && C.sq === x.sq && C.mem && C.mem[x.id] != null); }","return !!(C && C.on && C.mem && C.mem[x.id] != null); }")
# the backdrop-click handlers belonged to the old overlay
t,n=re.subn(r"\$\('#modal'\)\.addEventListener\('(mousedown|click)'.*?\n",'\n',t); assert n==2,n
k=t.index('</head>') if '</head>' in t[:900000] else None
BODY='<body><style id="wk-css">'+fonts+':root{--seal:url('+img('seal.webp')+')}'+ws('cursors.css')+ws('shell.css')+ws('styles.css')+ws('style-sheet.css')+'</style>'; i=t.index('<body>'); t=t[:i]+BODY+t[i+6:]
i=t.rindex('</body>'); t=t[:i]+'<script>'+ws('combat.js')+'\nWK.start();</script>'+t[i:]
open(out,'w',encoding='utf8').write(t); print('built',len(t)//1048576,'MB')
