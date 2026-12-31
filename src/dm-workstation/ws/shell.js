/* ===== WORKSTATION SHELL: every Dashboard screen and dialog runs in its own window ===== */
const WK = (function () {
  'use strict';
  const LS = 'tirium_dm_wk1', q = (s, r) => (r || document).querySelector(s), qa = (s, r) => [...(r || document).querySelectorAll(s)];
  const E = t => String(t == null ? '' : t).replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
  let P = {}; try { P = JSON.parse(localStorage.getItem(LS)) || {}; } catch (e) { }
  window.WK_ICONS.sheet = window.WK_ICONS.div; /* tinted to the sheet color by CSS */ if (P.style && !window.WK_ICONS[P.style]) P.style = 'ws';
  P = Object.assign({ style: 'ws', fit: 'cover', fx: 'light', click: 2, cur: 1, cs: 75, boot: 1, wall: 'seal', pos: {}, ico: {}, pic: {}, set: {} }, P);
  let pT = 0; const keep = () => { clearTimeout(pT); pT = setTimeout(() => { try { localStorage.setItem(LS, JSON.stringify(P)); } catch (e) { say('That picture is too big to save.'); } }, 300); };
  const say = t => { try { toast(t); } catch (e) { } };
  /* every screen: id, tab name, how it opens (v: a screen, a: an action that opens a dialog, r: runs at once, f: built here), size in % */
  const SCR = [
    ['combat', 'Fight', 'f', [48, 62]], ['menu', 'Squads', 'v', [48, 60]], ['ini', 'Turn order', 'v', [40, 72]], ['cb', 'Player Combat', 'a:cbdlg', [42, 76]], ['log', 'Log', 'a:log', [44, 66]],
    ['gen', 'Squad', 'a:gen', [48, 72]], ['solo', 'Single enemy', 'a:solodlg', [48, 66]], ['unit', 'Vehicle or gun', 'a:unitdlg', [50, 78]], ['fac', 'Factions', 'a:facdlg', [52, 84]], ['tok', 'Token pictures', 'a:tokdlg', [48, 70]],
    ['map', 'Mission map', 'v', [64, 90]], ['tpmap', 'Teleport', 'v', [64, 90]], ['sq', 'Player squads', 'v', [56, 80]], ['envm', 'Custom map', 'v', [68, 90]],
    ['party', 'Party', 'v', [60, 84]], ['loot', 'Gifts', 'a:lootdlg', [50, 80]], ['lm', 'Loot Menu', 'a:lmdlg', [56, 86]], ['msg', 'Messages', 'v', [60, 86]], ['npc', 'NPCs', 'v', [56, 82]],
    ['trd', 'Traders', 'v', [80, 94]], ['envw', 'Weather', 'v', [58, 86]], ['vx', 'Vehicles', 'v', [54, 80]], ['sb', 'Soundboard', 'v', [66, 92]], ['cine', 'Cinematics', 'v', [68, 90]], ['intel', 'Intel', 'v', [70, 92]],
    ['shr', 'Overview', 'v', [48, 54]], ['xfer', 'Send to a Dashboard', 'a:xfer', [44, 72]], ['export', 'Export to a file', 'r:export'], ['import', 'Import from a file', 'r:import'], ['disp', 'Settings', 'f', [38, 88]],
    ['squad', 'Squad', 'v', [62, 90]], ['dlg', 'Dialog', 'a', [46, 70]]
  ];
  /* what sits on the desktop: id, name, picture, the screens inside it as tabs */
  const GRP = [
    ['combat', 'Combat', 'combat', ['combat', 'menu', 'ini', 'cb', 'log']], ['enemies', 'Add Enemies', 'enemies', ['gen', 'solo', 'unit', 'fac', 'tok']], ['maps', 'Maps', 'maps', ['map', 'tpmap', 'sq', 'envm']], ['party', 'Party', 'party', ['party']],
    ['world', 'World', 'world', ['envw', 'vx']], ['traders', 'Traders', 'traders', ['trd']], ['sound', 'Soundboard', 'sound', ['sb']], ['messages', 'Messages', 'messages', ['msg']], ['loot', 'Loot', 'loot', ['loot', 'lm']], ['npcs', 'NPCs', 'npcs', ['npc']],
    ['cinema', 'Cinematics', 'cinema', ['cine']], ['intel', 'Intel', 'intel', ['intel']], ['sharing', 'DM Sharing', 'sharing', ['shr', 'xfer', 'export', 'import']], ['display', 'Settings', 'display', ['disp']]
  ];
  const app = id => SCR.find(a => a[0] === id), grp = id => GRP.find(g => g[3].includes(id)) || (id === 'squad' ? ['squad', 'Squad', 'combat', ['squad']] : ['dlg', 'Dashboard', 'display', ['dlg']]);
  const SETS = {
    combat: ['Combat', { map: [0, 0, 46, 59], combat: [0, 59, 56, 41], party: [46, 0, 32, 59], ini: [78, 0, 22, 59], sb: [56, 59, 44, 41] }],
    watch: ['Map watch', { map: [0, 0, 64, 100], party: [64, 0, 36, 56], envw: [64, 56, 36, 44] }],
    world: ['World', { tpmap: [0, 0, 50, 100], vx: [50, 0, 50, 46], envw: [50, 46, 50, 54] }],
    trade: ['Traders', { trd: [0, 0, 100, 100] }]
  };
  const FN = {}, W = {}, slots = {};           // built-in panels, open windows, dialog contents
  let cur = '', slot = '', z = 20, lastModal = '', sqCur = null, launching = '', desk;
  const isDlg = id => { const a = app(id); return !!a && a[2][0] === 'a'; };
  const narrow = () => innerWidth <= 820;

  /* ---- windows ---- */
  function make(id) {
    const a = app(id), e = document.createElement('section'); e.className = 'wk' + (isDlg(id) ? ' wkm' : ''); e.dataset.w = id;
    e.innerHTML = '<div class="wt">' + pic(grp(id)[2]) + '<b></b><button data-wb="min" title="Minimize"><i class="g-min"></i></button><button data-wb="max" title="Maximize"><i class="g-max"></i></button><button data-wb="close" title="Close"><i class="g-x"></i></button></div>' + (grp(id)[3].length > 1 ? '<div class="wg">' + grp(id)[3].map(k => '<button data-tab="' + k + '"' + (k === id ? ' class="on"' : '') + '>' + app(k)[1] + '</button>').join('') + '</div>' : '') + '<div class="wkb"><div class="wkv"></div></div>' + ['n', 's', 'e', 'w', 'ne', 'nw', 'se', 'sw'].map(d => '<div class="wr r-' + d + '" data-r="' + d + '"></div>').join('');
    const n = Object.keys(W).filter(k => W[k].open).length % 7, s = a[3] || [46, 70], pk = grp(id)[0];
    W[id] = { id, e, v: q('.wkv', e), b: q('.wkb', e), r: P.pos[pk] ? [...P.pos[pk]] : [Math.min(100 - s[0], Math.max(12, 21600 / innerWidth) + n * 2.2), Math.min(98 - s[1], 2 + n * 3), s[0], s[1]], open: false, min: false, max: false, z: 0 };
    q('.wt b', e).textContent = grp(id)[1]; q('.wt', e).addEventListener('pointerdown', ev => drag(ev, id)); q('.wt', e).addEventListener('dblclick', ev => { if (!ev.target.closest('button')) toggleMax(id); });
    qa('.wr', e).forEach(h => h.addEventListener('pointerdown', ev => drag(ev, id, h.dataset.r)));
    new ResizeObserver(() => size(id)).observe(W[id].b); desk.append(e); put(id); return W[id];
  }
  let rzT = 0;
  function size(id) { const w = W[id]; w.e.style.setProperty('--wh', Math.max(200, w.b.clientHeight - 16) + 'px'); if (w.open && !w.min) { clearTimeout(rzT); rzT = setTimeout(() => dispatchEvent(new Event('resize')), 60); } }
  function put(id) { const w = W[id], r = w.max || narrow() ? [0, 0, 100, 100] : w.r; w.e.style.left = r[0] + '%'; w.e.style.top = r[1] + '%'; w.e.style.width = r[2] + '%'; w.e.style.height = r[3] + '%'; w.e.style.zIndex = w.z || 5; w.e.classList.toggle('off', !w.open || w.min); w.e.classList.toggle('max', w.max); }
  const vis = id => { const w = W[id]; return !!(w && w.open && !w.min) || painting === id; };
  let painting = '';
  function show(id, front) { const w = W[id] || make(id); w.open = true; w.min = false; w.tab = false; if (front !== false) focus(id); put(id); bar(); return w; }
  function focus(id) {
    const w = W[id]; if (!w) return; cur = id; if (w.z !== z) w.z = ++z; w.e.style.zIndex = w.z; qa('.wk', desk).forEach(e => e.classList.toggle('front', e === w.e));
    slot = isDlg(id) ? id : ''; if (slot) mark(id); else if (app(id)[2] === 'v') { V.view = id; if (id === 'squad' && sqCur) S.cur = sqCur; } bar();
  }
  function mark(id) { qa('#modal').forEach(e => e.removeAttribute('id')); W[id].v.id = 'modal'; }     // dialog code looks itself up as #modal
  /* tabs: the other screens of the same app take over this window; the one you leave stays loaded */
  function tab(from, to) {
    if (from === to) return; const a = W[from]; if (app(to)[2][0] === 'r') return open(to); const was = W[to], shown = was && was.open && !was.min && !was.tab; if (shown) return show(to);
    setting = true; open(to); setting = false; const b = W[to]; if (!b || !b.open || b.min) { slot = ''; focus(from); return; } b.r = [...a.r]; b.max = a.max; put(to); a.min = true; a.tab = true; put(from); bar();
  }
  function closeAll(id) { const g = grp(id)[3]; const l = g.filter(k => k !== id && W[k] && W[k].tab); l.forEach(k => { W[k].tab = false; }); const c0 = cur; l.forEach(close); cur = c0; }
  function close(id) { const w = W[id]; if (!w || !w.open) return; w.open = false; w.tab = false; w.max = false; put(id); if (isDlg(id)) { delete slots[id]; w.v.innerHTML = ''; if (w.v.id) w.v.removeAttribute('id'); } if (id === 'map' && V.ed) { try { V.ed.destroy(); } catch (e) { } V.ed = null; w.v.innerHTML = ''; } if (id === 'tpmap' && V.tp) { try { V.tp.map.remove(); } catch (e) { } V.tp = null; w.v.innerHTML = ''; } if (id === 'envm' || id === 'envw') { w.v.innerHTML = ''; if (!vis('envm') && !vis('envw')) try { ENVX.unmount(); } catch (e) { } } const sib = grp(id)[3].map(k => W[k]).find(k => k && k.open && k.tab); if (sib) { sib.r = [...w.r]; sib.min = sib.tab = false; put(sib.id); if (cur === id) focus(sib.id); } else if (cur === id) next(); bar(); }
  function next() { const a = Object.values(W).filter(w => w.open && !w.min).sort((x, y) => y.z - x.z)[0]; cur = ''; slot = ''; if (a) focus(a.id); }
  function min(id) { W[id].min = true; put(id); next(); bar(); }
  function toggleMax(id) { W[id].max = !W[id].max; put(id); }
  /* moving and resizing: a shield covers the screen meanwhile, so nothing underneath can grab the mouse or select text */
  function drag(ev, id, dir) {
    if (ev.button || ev.target.closest('button') || narrow()) return; ev.preventDefault(); focus(id); const w = W[id], D = desk.getBoundingClientRect(), sx = ev.clientX, sy = ev.clientY; let o = [...w.r], snap = null, moved = false, raf = 0, last = ev;
    const sh = document.createElement('div'); sh.className = 'shield' + (dir ? ' s-' + dir : ''); document.body.append(sh); document.body.classList.add('drag'); try { sh.setPointerCapture(ev.pointerId); } catch (e) { }
    const go = () => { raf = 0; const dx = (last.clientX - sx) / D.width * 100, dy = (last.clientY - sy) / D.height * 100; if (!moved && Math.abs(last.clientX - sx) + Math.abs(last.clientY - sy) < 4) return;
      if (!moved) { moved = true; if (w.max && !dir) { w.max = false; o = [Math.max(0, (sx - D.left) / D.width * 100 - o[2] / 2), 0, o[2], o[3]]; } }
      let r = [...o]; if (!dir) { r[0] = Math.max(8 - r[2], Math.min(94, o[0] + dx)); r[1] = Math.max(0, Math.min(94, o[1] + dy)); const x = last.clientX - D.left, y = last.clientY - D.top; snap = y < 6 ? [0, 0, 100, 100] : x < 8 ? [0, 0, 50, 100] : x > D.width - 8 ? [50, 0, 50, 100] : null; ghost(snap); }
      else { if (dir.includes('e')) r[2] = Math.max(16, o[2] + dx); if (dir.includes('s')) r[3] = Math.max(16, o[3] + dy); if (dir.includes('w')) { r[2] = Math.max(16, o[2] - dx); r[0] = o[0] + o[2] - r[2]; } if (dir.includes('n')) { r[3] = Math.max(16, o[3] - dy); r[1] = Math.max(0, o[1] + o[3] - r[3]); } }
      w.r = r; put(id); };
    sh.onpointermove = m => { last = m; if (!raf) raf = requestAnimationFrame(go); };
    const end = () => { if (raf) { cancelAnimationFrame(raf); go(); } sh.onlostpointercapture = null; sh.remove(); document.body.classList.remove('drag'); ghost(null); if (snap) w.r = snap; put(id); if (moved) { P.pos[grp(id)[0]] = w.r; keep(); } };
    sh.onpointerup = end; sh.onpointercancel = end; sh.onlostpointercapture = end;
  }
  function ghost(r) { let g = q('.ghost', desk); if (!r) { if (g) g.remove(); return; } if (!g) { g = document.createElement('div'); g.className = 'ghost'; desk.append(g); } g.style.cssText = 'left:' + r[0] + '%;top:' + r[1] + '%;width:' + r[2] + '%;height:' + r[3] + '%'; }

  /* ---- painting: the Dashboard's own code fills each window ---- */
  const LIVE = ['map', 'tpmap', 'envm', 'envw'], FRAMES = ['sb', 'trd'], SOFT = ['menu', 'squad', 'ini', 'sq', 'vx', 'party'];
  function host(id) { return (W[id] || make(id)).v; }
  function paint(id, force) {
    const w = W[id] || make(id);
    if (FRAMES.includes(id)) { painting = id; try { id === 'sb' ? sbEnsure() : TRDM.sync(); } finally { painting = ''; } return; }
    if (id === 'map' && V.ed && w.v.firstChild && WK.mref === S.mission && !force) return;
    if (id !== 'map' && LIVE.includes(id) && w.v.firstChild && !force) return;
    if (id === 'map' && V.ed) { try { V.ed.destroy(); } catch (e) { } V.ed = null; }
    if (id === 'tpmap' && V.tp) { try { V.tp.map.remove(); } catch (e) { } V.tp = null; }
    const was = S.cur, st = w.b.scrollTop, sl = qa('.list,.tabs,.scroll', w.v).map(e => [e.scrollTop, e.scrollLeft]); painting = id;
    if (id === 'squad') { if (S.cur) sqCur = S.cur; else S.cur = sqCur; if (!curSq()) { painting = ''; sqCur = S.cur = null; close('squad'); return; } q('.wt b', w.e).textContent = 'Squad: ' + curSq().name; }
    try { dmPaint(id, w.v); } finally { painting = ''; if (id === 'squad') S.cur = cur === 'squad' ? sqCur : was; }
    w.b.scrollTop = st; const nl = qa('.list,.tabs,.scroll', w.v); if (nl.length === sl.length) nl.forEach((e, i) => { e.scrollTop = sl[i][0]; e.scrollLeft = sl[i][1]; });
  }
  let seen = '';
  function render() {
    if (!desk) return; let v = V.view; if (v === 'squad' && !curSq()) v = V.view = 'menu';
    const w = W[v], nav = v !== seen || !w || !w.open || w.min; seen = v;
    if (nav && booted) { show(v); } if (booted) paint(v);
    SOFT.forEach(id => { if (id !== v && vis(id) && !busy(id)) try { paint(id); } catch (e) { } });
    if (FN.combat) FN.combat.tick(); try { inHud(); } catch (e) { } try { dmStrip(); } catch (e) { } bar();
  }
  const busy = id => { const a = document.activeElement; return !!(a && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName) && W[id].e.contains(a)); };
  /* ---- dialogs ---- */
  function dialog(html) {
    const id = html.includes('data-cbroot') ? 'cb' : html.includes('data-lmroot') ? 'lm' : launching || slot || 'dlg', w = W[id] || make(id), fresh = !w.open, m = html.match(/<h2[^>]*>(.*?)<\/h2>/s);
    slots[id] = html; const st = w.b.scrollTop; w.v.innerHTML = '<div class="box">' + html + '</div>'; q('.wt b', w.e).textContent = id === 'dlg' ? (m ? m[1].replace(/<[^>]+>/g, '') : 'Dashboard') : grp(id)[1]; w.e.dataset.h = m ? '1' : '';
    w.b.scrollTop = fresh ? 0 : st; mark(id); if (fresh || launching) { show(id); if (fresh && !P.pos[grp(id)[0]] && !setting) { const D = desk.clientHeight, need = (w.v.offsetHeight + 48 + (q('.wg', w.e) ? q('.wg', w.e).offsetHeight : 0)) / D * 100; if (need < w.r[3]) { w.r[3] = Math.max(22, need); put(id); } } }
    else if (cur !== id && !['cb', 'lm'].includes(id)) show(id);
    // text that grows after opening (a longer faction description, say) must not push the buttons out of sight
    if (!fresh && !P.pos[grp(id)[0]] && !w.max && isDlg(id) && w.b.scrollHeight > w.b.clientHeight + 1) { const D = desk.clientHeight; w.r[3] = Math.min(96 - w.r[1], w.r[3] + (w.b.scrollHeight - w.b.clientHeight + 2) / D * 100); put(id); }
    if (launching || fresh) { slot = id; }
  }
  Object.defineProperty(V, 'modal', { configurable: true, get: () => slot ? slots[slot] || null : null, set: v => { if (v == null) { if (slot && slots[slot]) close(slot); } else dialog(v); } });

  /* adding enemies, right where the squads are */
  const addBar = '<div class="row wk-add"><button class="btn pri" data-act="gen">+ Generate Squad</button><button class="btn" data-act="solodlg">+ Single Enemy</button><button class="btn" data-act="unitdlg">+ Vehicle / Emplacement</button><button class="btn" data-act="facdlg">Factions</button></div>';

  /* ---- opening things ---- */
  function open(id) {
    const a = app(id); if (!a) return; hideStart();
    if (a[2] === 'f') { show(id); FN[id].paint(W[id].v); return; }
    if (a[2] === 'v') { if (W[id] && W[id].open) { show(id); return; } V.view = id; if (id === 'menu') S.cur = null; seen = ''; if (id === 'cine') { cnOpenView(); return; } render(); if (id === 'msg' || id === 'party') try { mgTick(); } catch (e) { } return; }
    const act = a[2].slice(2); if (a[2][0] === 'r') { ACT[act]({ dataset: {} }); return; }
    if (W[id] && W[id].open) { show(id); return; }
    launching = id; slot = id; try { ACT[act]({ dataset: {} }); } finally { launching = ''; } if (!W[id] || !W[id].open) { slot = ''; next(); }
  }
  function openApp(g) { const x = GRP.find(k => k[0] === g); if (!x) return; const o = x[3].map(k => W[k]).filter(w => w && w.open && !w.tab).sort((a, b) => b.z - a.z)[0]; hideStart(); o ? show(o.id) : open(x[3][0]); }
  function setup(k) { const s = P.set[k] || SETS[k]; if (!s) return; hideStart(); setting = true; Object.values(W).forEach(w => { if (w.open && !s[1][w.id]) { w.min = true; w.tab = false; put(w.id); } }); Object.keys(s[1]).forEach(id => { open(id); const w = W[id]; if (!w) return; w.max = false; w.r = [...s[1][id]]; put(id); }); const f = Object.keys(s[1])[0]; if (W[f]) focus(f); setting = false; bar(); }
  function saveSetup(k) { const r = {}; Object.values(W).filter(w => w.open && !w.min && w.id !== 'squad' && w.id !== 'dlg').forEach(w => { r[w.id] = w.max ? [0, 0, 100, 100] : w.r.map(n => Math.round(n * 10) / 10); }); if (!Object.keys(r).length) return say('Open some windows first.'); P.set[k] = [SETS[k][0], r]; keep(); say(SETS[k][0] + ' setup saved'); }
  function showDesk() { const o = Object.values(W).filter(w => w.open && !w.min); if (o.length) { back = o.map(w => w.id); o.forEach(w => { w.min = true; put(w.id); }); cur = slot = ''; } else back.forEach(id => { if (W[id] && W[id].open) { W[id].min = false; put(id); } }); if (!o.length) next(); bar(); }
  let back = [], setting = false;

  /* ---- desktop, taskbar, Start ---- */
  const pic = k => '<img' + (P.pic[k] ? ' class="own"' : '') + ' src="' + (P.pic[k] || window.WK_ICONS[P.style][k]) + '" alt="" draggable="false">', IW = 100, IH = 92;
  const rows = () => Math.max(1, Math.floor((desk.clientHeight - 8) / IH));
  function icons() { const H = rows(); qa('.ico', desk).forEach(e => e.remove()); GRP.forEach((g, n) => { const b = document.createElement('button'), p = P.ico[g[0]] || [Math.floor(n / Math.min(H, 7)), n % Math.min(H, 7)]; b.className = 'ico'; b.dataset.app = g[0]; b.style.left = 8 + p[0] * IW + 'px'; b.style.top = 8 + Math.min(p[1], H - 1) * IH + 'px'; b.innerHTML = pic(g[2]) + '<span>' + g[1] + '</span>'; desk.prepend(b); }); }
  function icoDrag(ev, b) {
    if (ev.button) return; ev.preventDefault(); b.focus(); qa('.ico.on').forEach(x => x.classList.remove('on')); b.classList.add('on'); const x0 = ev.clientX, y0 = ev.clientY, l = b.offsetLeft, t = b.offsetTop; let mv = false; b.setPointerCapture(ev.pointerId);
    b.onpointermove = m => { if (!mv && Math.hypot(m.clientX - x0, m.clientY - y0) < 6) return; mv = true; document.body.classList.add('drag'); b.style.left = l + m.clientX - x0 + 'px'; b.style.top = t + m.clientY - y0 + 'px'; b.style.zIndex = 9; };
    const end = () => { b.onpointermove = b.onpointerup = b.onpointercancel = null; document.body.classList.remove('drag'); if (!mv) return; b._mv = Date.now(); const H = rows(); let c = Math.max(0, Math.round((b.offsetLeft - 8) / IW)), r = Math.max(0, Math.min(H - 1, Math.round((b.offsetTop - 8) / IH)));
      qa('.ico', desk).forEach(i => { P.ico[i.dataset.app] = P.ico[i.dataset.app] || [Math.round((i.offsetLeft - 8) / IW), Math.round((i.offsetTop - 8) / IH)]; }); const id = b.dataset.app, other = Object.keys(P.ico).find(k => k !== id && P.ico[k][0] === c && P.ico[k][1] === r), from = [Math.round((l - 8) / IW), Math.round((t - 8) / IH)]; if (other) P.ico[other] = from; P.ico[id] = [c, r]; keep(); icons(); };
    b.onpointerup = end; b.onpointercancel = end;
  }
  function setPic(gid) { const id = GRP.find(g => g[0] === gid)[2]; const i = document.createElement('input'); i.type = 'file'; i.accept = 'image/*'; i.onchange = () => { const f = i.files[0]; if (!f) return; const u = URL.createObjectURL(f), im = new Image(); im.onload = () => { const c = document.createElement('canvas'); c.width = c.height = 96; const k = Math.min(96 / im.width, 96 / im.height), x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(im, (96 - im.width * k) / 2, (96 - im.height * k) / 2, im.width * k, im.height * k); P.pic[id] = c.toDataURL('image/png'); URL.revokeObjectURL(u); keep(); icons(); bar(1); }; im.onerror = () => say('That file is not a picture I can read.'); im.src = u; }; i.click(); }
  let barH = '';
  function bar(force) {
    const t = q('#wk-tasks'); if (!t) return; const h = Object.values(W).filter(w => w.open && !w.tab).map(w => '<button class="task' + (w.id === cur && !w.min ? ' on' : '') + '" data-task="' + w.id + '">' + pic(grp(w.id)[2]) + '<span>' + E(w.id === 'squad' || w.id === 'dlg' || grp(w.id)[3].length < 2 ? q('.wt b', w.e).textContent : app(w.id)[1]) + '</span></button>').join(''); if (h !== barH || force) { barH = h; t.innerHTML = h; }
  }
  function hideStart() { q('#wk-start').hidden = true; q('#wk-sb').classList.remove('on'); }
  function start() { const m = q('#wk-start'); if (!m.hidden) return hideStart(); m.hidden = false; q('#wk-sb').classList.add('on'); q('#wk-q').value = ''; list(); q('#wk-q').focus(); }
  let hits = [], hi = 0;
  function cmds() {
    const r = SCR.filter(a => a[0] !== 'squad' && a[0] !== 'dlg').map(a => [a[1], grp(a[0])[1], () => open(a[0])]); Object.keys(SETS).forEach(k => r.push([SETS[k][0] + ' setup', 'Setup', () => setup(k)]));
    try { INTEL_TOOLS.forEach(t => r.push([t.name || t.label || t.n || t.id, 'Intel', () => { S.intel = S.intel || {}; S.intel.tool = t.id; open('intel'); V.view = 'intel'; render(); }])); } catch (e) { }
    try { S.squads.forEach(s => r.push([s.name, 'Squad', () => { ACT.open({ dataset: { id: s.id } }); }])); } catch (e) { }
    try { (mgS().contacts || []).forEach(c => r.push([c.label, 'NPC', () => { ACT.npcedit({ dataset: { id: c.id } }); }])); } catch (e) { }
    if (FN.combat) FN.combat.cmds().forEach(c => r.push(c)); r.push(['Change background', 'Settings', wallPick], ...Object.keys(STY).map(k => ['Style: ' + STY[k][0], 'Settings', () => setStyle(k)]), ['Show desktop', 'Windows', showDesk], ['Close all windows', 'Windows', () => Object.keys(W).forEach(close)], ['Restart the workstation', 'System', () => boot(true)]); return r;
  }
  function list() {
    const s = q('#wk-q').value.toLowerCase().split(/\s+/).filter(Boolean), l = q('#wk-list');
    if (!s.length) { hits = []; l.innerHTML = '<div class="sm-set"><h5>Setups</h5>' + Object.keys(SETS).map(k => '<div class="sm-r"><button data-set="' + k + '">' + SETS[k][0] + '</button><button class="sm-s" data-saveset="' + k + '" title="Save the windows as they are now">Save here</button></div>').join('') + '<h5>Windows</h5><button data-do="desk">Show desktop</button><button data-do="closeall">Close all</button><button data-do="boot">Restart</button></div>' + GRP.map(g => '<div class="sm-g"><button class="sm-a" data-app2="' + g[0] + '">' + pic(g[2]) + '<b>' + g[1] + '</b></button>' + (g[3].length > 1 ? g[3].map(k => '<button data-scr="' + k + '">' + app(k)[1] + '</button>').join('') : '') + '</div>').join(''); l.className = 'grid2'; return; }
    hits = cmds().filter(c => s.every(w => (c[0] + ' ' + c[1]).toLowerCase().includes(w))).slice(0, 30); hi = Math.min(hi, Math.max(0, hits.length - 1)); l.className = ''; l.innerHTML = hits.map((c, i) => '<button data-hit="' + i + '" class="hit' + (i === hi ? ' on' : '') + '"><span>' + E(c[0]) + '</span><em>' + E(c[1]) + '</em></button>').join('') || '<p>Nothing by that name.</p>'; const o = q('.hit.on', l); if (o) o.scrollIntoView({ block: 'nearest' });
  }
  function ctx(x, y, I) { let m = q('#wk-ctx'); if (!m) { m = document.createElement('div'); m.id = 'wk-ctx'; document.body.append(m); } m.innerHTML = I.map((i, k) => i ? '<button data-c="' + k + '">' + E(i[0]) + '</button>' : '<hr>').join(''); m.hidden = false; m.style.left = Math.min(x, innerWidth - m.offsetWidth - 4) + 'px'; m.style.top = Math.min(y, innerHeight - m.offsetHeight - 4) + 'px'; m.onclick = e => { const b = e.target.closest('[data-c]'); m.hidden = true; if (b) I[b.dataset.c][1](); }; }

  /* ---- Settings: style, background and habits ---- */
  const STY = { ws: ['90s Workstation', 'ws'], aero: ['2000s Aero', 'aero'], modern: ['Modern', 'modern'], div: ['Division', 'default'], crt: ['CRT Terminal', 'crt'], sheet: ['Character Sheet', 'sheet'] };
  /* ---- Character Sheet style: the sheet's seven colors, and pointers drawn to match. Drawn here instead of stored, so they follow the color ---- */
  const TONE = { chimera: ['Chimera', '#10b981'], oberon: ['Oberon', '#eab308'], onyx: ['Onyx', '#ef4444'], bastion: ['Bastion', '#3b82f6'], monarch: ['Monarch', '#a855f7'], ursus: ['Ursus', '#f97316'], ivory: ['Ivory', '#f3efe4'] }, tone = () => (TONE[P.tone] || TONE.chimera)[1];
  /* pointer size: the same pictures, shown smaller or larger (a picture of 32 dots at 1.333 dots per pixel is 24 wide) */
  const ptrSize = (t, s) => t.replace(/cursor:url\([^)]*\) [\d.]+ [\d.]+,[\w-]+(!important)?;/g, '').replace(/ ([12])x(?=[,)])/g, (m, n) => ' ' + (n / s).toFixed(3) + 'x').replace(/x\) ([\d.]+) ([\d.]+),/g, (m, a, b) => 'x) ' + Math.round(a * s) + ' ' + Math.round(b * s) + ',');
  function ptrFit() { let e = q('#wk-ptr'); if (!e) { e = document.createElement('style'); e.id = 'wk-ptr'; document.body.append(e); } const s = (+P.cs || 75) / 100, k = P.style + s + P.cur; if (e.dataset.k === k) return; e.dataset.k = k; e.textContent = +P.cur && P.style !== 'sheet' && P.style !== 'modern' ? ptrSize((q('#wk-css').textContent.match(/[^{}]*\{cursor:[^}]*image-set[^}]*\}/g) || []).filter(r => r.includes('data-wk=' + P.style)).join(''), s) : ''; }
  let ptrK = '', ptrC = '';
  function pointers() {
    const c = tone(); if (ptrK === c + P.cs) return ptrC; ptrK = c + P.cs;
    /* each is drawn on a 32 px square: dark edge first, then the shape, so it shows on any map */
    const D = {
      arrow: [2, 2, x => { const p = [[2, 2], [2, 23], [7.5, 18], [11.5, 26.5], [15.5, 24.6], [11.6, 16.5], [18.5, 16.5]]; x.poly(p, '#e8edf2'); x.line([[2, 2], [2, 23], [7.5, 18]], c, 2.4); }],
      hand: [2, 2, x => { const p = [[2, 2], [2, 23], [7.5, 18], [11.5, 26.5], [15.5, 24.6], [11.6, 16.5], [18.5, 16.5]]; x.poly(p, c); [[22, 6, 27, 6, 27, 11], [27, 21, 27, 26, 22, 26]].forEach(q => x.line([[q[0], q[1]], [q[2], q[3]], [q[4], q[5]]], c, 2.2, 1)); }],
      grab: [16, 16, x => { [0, 1, 2, 3].forEach(k => { const r = (a, b) => [[16 + a, 16 + b], [16 - b, 16 + a], [16 - a, 16 - b], [16 + b, 16 - a]][k]; x.poly([r(0, -13), r(5.5, -7), r(-5.5, -7)], '#e8edf2'); }); x.poly([[16, 12.5], [19.5, 16], [16, 19.5], [12.5, 16]], c); }],
      hold: [16, 16, x => { [0, 1, 2, 3].forEach(k => { const r = (a, b) => [[16 + a, 16 + b], [16 - b, 16 + a], [16 - a, 16 - b], [16 + b, 16 - a]][k]; x.poly([r(0, -10.5), r(5, -5), r(-5, -5)], c); }); x.poly([[16, 13.5], [18.5, 16], [16, 18.5], [13.5, 16]], '#e8edf2'); }],
      text: [16, 16, x => { x.line([[11, 5], [21, 5]], '#e8edf2', 2.2, 1); x.line([[16, 5], [16, 27]], '#e8edf2', 2.2, 1); x.line([[11, 27], [21, 27]], '#e8edf2', 2.2, 1); x.line([[16, 12], [16, 20]], c, 2.2); }],
      wait: [16, 16, x => { for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, p = (r, d) => [16 + Math.cos(a + d) * r, 16 + Math.sin(a + d) * r]; x.poly([p(12, -.27), p(12, .27), p(7, .3), p(7, -.3)], i < 5 ? c : '#5b6874'); } }]
    };
    [['ew', 0], ['nwse', 45], ['ns', 90], ['nesw', 135]].forEach(([n, a]) => { D[n] = [16, 16, x => { const t = a * Math.PI / 180, r = (u, v) => [16 + u * Math.cos(t) - v * Math.sin(t), 16 + u * Math.sin(t) + v * Math.cos(t)]; x.line([r(-8, 0), r(8, 0)], c, 2.4, 1); x.poly([r(-13, 0), r(-7, -5), r(-7, 5)], '#e8edf2'); x.poly([r(13, 0), r(7, -5), r(7, 5)], '#e8edf2'); }]; });
    const img = (f, k) => { const e = document.createElement('canvas'); e.width = e.height = 32 * k; const g = e.getContext('2d'); g.scale(k, k); g.lineJoin = 'miter'; const path = p => { g.beginPath(); p.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); };
      f({ poly(p, col) { path(p); g.closePath(); g.strokeStyle = '#0a0d10'; g.lineWidth = 3; g.stroke(); g.fillStyle = col; g.fill(); }, line(p, col, w, edge) { path(p); if (edge) { g.strokeStyle = '#0a0d10'; g.lineWidth = w + 2.6; g.stroke(); } g.strokeStyle = col; g.lineWidth = w; g.stroke(); } }); return 'url(' + e.toDataURL('image/png') + ')'; };
    const cur = (n, fb, imp) => { const [a, b, f] = D[n], u = img(f, 1), v = img(f, 2), s = imp ? '!important' : '', end = ' ' + a + ' ' + b + ',' + fb + s; return '{cursor:' + u + end + ';cursor:-webkit-image-set(' + u + ' 1x,' + v + ' 2x)' + end + ';cursor:image-set(' + u + ' 1x,' + v + ' 2x)' + end + '}'; };
    const h = 'html[data-dmt="sheet"]:not(.syscur):not([data-syscur])', S = (l, r) => l.split('|').map(x => h + (x ? ' ' + x : '')).join(',') + r;
    ptrC = S('|body', cur('arrow', 'default')) + S('button|select|label|summary|a|input[type=checkbox]|input[type=radio]|input[type=range]|input[type=color]|input[type=file]|.ico|.card|.tab|.tile|[data-act]|.list .it|.fpick-it|.task', cur('hand', 'pointer')) + S('.wt|#mapc|.leaflet-grab', cur('grab', 'grab')) + S('body.drag|body.drag *|.leaflet-dragging .leaflet-grab|.shield', cur('hold', 'grabbing', 1)) + S('input:not([type])|input[type=text]|input[type=number]|input[type=search]|textarea|[contenteditable]:not([contenteditable=false])', cur('text', 'text')) + S('#wk-boot', cur('wait', 'wait')) + S('.r-n|.r-s|.s-n|.s-s', cur('ns', 'ns-resize', 1)) + S('.r-e|.r-w|.s-e|.s-w', cur('ew', 'ew-resize', 1)) + S('.r-se|.r-nw|.s-se|.s-nw', cur('nwse', 'nwse-resize', 1)) + S('.r-ne|.r-sw|.s-ne|.s-sw', cur('nesw', 'nesw-resize', 1));
    return ptrC = ptrSize(ptrC, (+P.cs || 75) / 100);
  }
  const toneVar = c => '--sp:' + c + ';--spr:' + [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)).join(',');
  function toneCss(k) { return '\nhtml{' + toneVar(tone()) + '}' + (+P.cur || k === 'sheet' ? pointers() : ''); }
  function setTone(k) { P.tone = k; keep(); qa('iframe').forEach(f => { f.__dmt = ''; }); prefs(); dmtApply('sheet'); frameTell(); if (W.disp && W.disp.open) FN.disp.paint(W.disp.v); }
  function setStyle(k) { P.style = k; P.wall0 = 1; keep(); dmtApply(STY[k][1]); frameTell(); sbTint(); prefs(); icons(); bar(1); qa('.wk', desk).forEach(e => { const i = q('.wt img', e); if (i) i.outerHTML = pic(grp(e.dataset.w)[2]); }); if (W.disp && W.disp.open) FN.disp.paint(W.disp.v); setTimeout(() => dispatchEvent(new Event('resize')), 80); }
  /* the trader tools sit in a sealed frame, so their look is handed over by message */
  const look = () => { const k = dmtCur(); return { wkLook: k === 'default' ? '' : k, css: dmtSrc(k + '-trd') }; };
  /* the soundboard frame remembers the accent it was made with; Division needs its own yellow */
  function sbTint() { try { const d = q('#sbframe').contentDocument.documentElement; if (dmtCur() === 'default') d.style.setProperty('--g', '#ffe600'); else d.style.removeProperty('--g'); } catch (e) { } }
  setInterval(() => { if (P.style === 'div') sbTint(); }, 2000);
  function frameTell() { const f = q('#trdhost iframe'); if (f) try { f.contentWindow.postMessage(look(), '*'); } catch (e) { } }
  function frameLook() { return '<scr' + 'ipt>(function(){function a(m){var s=document.getElementById("dmt-fr")||document.head.appendChild(Object.assign(document.createElement("style"),{id:"dmt-fr"}));s.textContent=m.css;var h=document.documentElement;m.wkLook?h.setAttribute("data-dmt",m.wkLook):h.removeAttribute("data-dmt")}addEventListener("message",function(e){if(e.data&&typeof e.data.wkLook==="string")a(e.data)});a(' + JSON.stringify(look()).replace(/</g, '\\u003c') + ')})()</scr' + 'ipt>'; }
  /* your own background: kept in its own store, well away from the campaign data */
  const wdb = (mode, f) => new Promise((ok, no) => { const o = indexedDB.open('tirium_dm_wk', 1); o.onupgradeneeded = () => o.result.createObjectStore('kv'); o.onerror = () => no(o.error); o.onsuccess = () => { const t = o.result.transaction('kv', mode), x = f(t.objectStore('kv')); t.oncomplete = () => { o.result.close(); ok(x && x.result); }; t.onerror = () => no(t.error); }; });
  let wallURL = '';
  async function wallLoad() { try { const b = await wdb('readonly', s => s.get('wall')); if (wallURL) URL.revokeObjectURL(wallURL); wallURL = b ? URL.createObjectURL(b) : ''; } catch (e) { wallURL = ''; } prefs(); if (W.disp && W.disp.open) FN.disp.paint(W.disp.v); }
  function wallPick() { const i = document.createElement('input'); i.type = 'file'; i.accept = 'image/*'; i.onchange = () => { if (i.files[0]) wallSet(i.files[0]); }; i.click(); }
  function wallSet(f) { const u = URL.createObjectURL(f), im = new Image(); im.onerror = () => { URL.revokeObjectURL(u); say('That file is not a picture I can read.'); }; im.onload = () => { const k = Math.min(1, 3840 / im.width, 2400 / im.height), c = document.createElement('canvas'); c.width = Math.max(1, Math.round(im.width * k)); c.height = Math.max(1, Math.round(im.height * k)); const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(im, 0, 0, c.width, c.height); URL.revokeObjectURL(u); c.toBlob(async b => { try { await wdb('readwrite', s => s.put(b, 'wall')); P.wall = 'pic'; keep(); await wallLoad(); say('Background changed'); } catch (e) { say('That picture could not be saved.'); } }, 'image/jpeg', .92); }; im.src = u; }
  FN.disp = { paint(h) {
    const o = (k, l, a) => '<fieldset><legend>' + l + '</legend>' + a.map(x => '<label><input type="radio" name="wk-' + k + '" data-pref="' + k + '" value="' + x[0] + '"' + (String(P[k]) === String(x[0]) ? ' checked' : '') + '> ' + x[1] + '</label>').join('') + '</fieldset>', own = P.wall === 'pic' && wallURL;
    h.innerHTML = '<div class="disp"><fieldset><legend>Style</legend><div class="sty">' + Object.keys(STY).map(k => '<button data-style="' + k + '" class="' + (P.style === k ? 'on' : '') + '" aria-pressed="' + (P.style === k) + '"><i class="pv pv-' + k + '"></i><span>' + STY[k][0] + '</span></button>').join('') + '</div></fieldset>' + (P.style === 'sheet' ? '<fieldset><legend>Sheet color</legend><div class="tones">' + Object.keys(TONE).map(k => '<button data-tone="' + k + '" style="--t:' + TONE[k][1] + '" class="' + ((P.tone || 'chimera') === k ? 'on' : '') + '" aria-pressed="' + ((P.tone || 'chimera') === k) + '"><i></i>' + TONE[k][0] + '</button>').join('') + '</div></fieldset>' : '') +
      '<fieldset><legend>Desktop background</legend><div class="bgr">' + (wallURL ? '<div class="bgth" style="background-image:url(' + wallURL + ')"></div>' : '') + '<div><label><input type="radio" name="wk-wall" data-pref="wall" value="seal"' + (!own && P.wall !== 'plain' ? ' checked' : '') + '> Directorate seal</label><label><input type="radio" name="wk-wall" data-pref="wall" value="plain"' + (P.wall === 'plain' ? ' checked' : '') + '> Plain</label>' + (wallURL ? '<label><input type="radio" name="wk-wall" data-pref="wall" value="pic"' + (own ? ' checked' : '') + '> My picture</label>' : '') + '</div></div><div class="row"><button class="btn' + (wallURL ? '' : ' pri') + '" data-do="wall">' + (wallURL ? 'Change picture\u2026' : 'Use my own picture\u2026') + '</button>' + (own ? '<select data-pref="fit" aria-label="How the picture fits">' + [['cover', 'Fill the screen'], ['contain', 'Show all of it'], ['tile', 'Tile it']].map(f => '<option value="' + f[0] + '"' + (P.fit === f[0] ? ' selected' : '') + '>' + f[1] + '</option>').join('') + '</select>' : '') + (wallURL ? '<button class="btn" data-do="unwall">Remove picture</button>' : '') + '</div></fieldset>' +
      (P.style === 'ws' || P.style === 'crt' ? o('fx', 'Screen lines', [['off', 'Off'], ['light', 'Behind windows'], ['strong', 'Over everything']]) : '') + (P.style === 'modern' ? '' : o('cur', 'Mouse pointer', [[1, 'Match the style'], [0, 'My computer\'s own']]).replace('</fieldset>', +P.cur ? '<label style="display:flex;gap:10px;align-items:center;margin-top:6px">Size <input type="range" min="40" max="150" step="5" value="' + (+P.cs || 75) + '" id="wk-cs" aria-label="Pointer size" style="flex:1;max-width:220px"><span>' + (+P.cs || 75) + '%</span></label></fieldset>' : '</fieldset>')) + o('click', 'Open desktop apps with', [[2, 'Double-click'], [1, 'One click']]) + o('boot', 'When it starts', [[1, 'Play the startup'], [0, 'Go straight to the desktop']]) +
      '<div class="row"><button class="btn" data-do="line">Line up icons</button><button class="btn" data-do="unset">Reset setups</button></div>' + (window.__uiSwitch ? '<fieldset><legend>Version</legend><div class="row"><button class="btn" data-do="legacy">Go back to legacy</button></div><div class="muted small" style="margin-top:6px">The Dashboard the way it looked before the desktop. It has the same campaign, traders and dead drops. To return, open Settings at its top right and pick "Go to the updated Dashboard".</div></fieldset>' : '') + '</div>'; } };
  document.addEventListener('input', e => { if (e.target.id !== 'wk-cs') return; P.cs = +e.target.value; e.target.nextElementSibling.textContent = P.cs + '%'; keep(); ptrFit(); if (P.style === 'sheet') { qa('iframe').forEach(f => { f.__dmt = ''; }); dmtApply('sheet'); frameTell(); } });
  function prefs() { ptrFit(); const h = document.documentElement, w = q('#wk'); h.style.setProperty('--sp', tone()); h.dataset.sheetcolor = P.tone || 'chimera'; h.style.setProperty('--spr', toneVar(tone()).split('--spr:')[1]); h.dataset.wk = P.style; if (dmtCur() !== STY[P.style][1]) try { dmtApply(STY[P.style][1]); } catch (e) { } h.classList.toggle('syscur', !+P.cur); const own = P.wall === 'pic' && wallURL; w.dataset.pic = own ? 1 : 0; w.dataset.wall = P.wall === 'pic' ? (own ? 'pic' : 'seal') : P.wall; w.dataset.fit = P.fit; w.style.setProperty('--wall', own ? 'url("' + wallURL + '")' : 'none'); const fx = q('#wk-fx'), home = P.fx === 'strong' ? w : q('#wk-desk'); fx.dataset.fx = P.fx; if (fx.parentNode !== home) home.appendChild(fx); }

  /* ---- startup: a 1990s PC coming up ---- */
  let booted = false, bootT = [];
  function boot(again) {
    hideStart(); const b = document.createElement('div'); b.id = 'wk-boot'; b.className = 'b-' + P.style; b.innerHTML = '<div class="post"><pre></pre></div><div class="splash" hidden><img src="' + window.WK_SEAL + '" alt="The Directorate"><div class="band"><i></i></div></div>'; document.body.append(b);
    const pre = q('pre', b), later = (ms, f) => bootT.push(setTimeout(f, ms)), n = (a, f) => { try { return f(); } catch (e) { return a; } }, line = s => { pre.textContent += s; };
    const done = () => { bootT.forEach(clearTimeout); bootT = []; b.classList.add('out'); setTimeout(() => b.remove(), 450); removeEventListener('keydown', key, true); if (!booted) { booted = true; first(); } }, key = e => { e.preventDefault(); e.stopPropagation(); done(); };
    b.onclick = done; addEventListener('keydown', key, true); if (!+P.boot && !again) return done();
    if (P.style !== 'ws' && P.style !== 'crt') { q('.post', b).hidden = true; q('.splash', b).hidden = false; later(P.style === 'aero' ? 3400 : 1900, done); return; }
    line('DM-BIOS (C) 1994 Field Systems Division\nWorkstation Release 4.51\n\n'); later(350, () => line('80486DX2 CPU at 66 MHz\nMemory Test :      0K')); let k = 0; const mem = () => { k = Math.min(32768, k + 1408); pre.textContent = pre.textContent.replace(/Memory Test :.*$/, 'Memory Test : ' + String(k).padStart(6) + 'K' + (k >= 32768 ? ' OK' : '')); if (k < 32768) later(38, mem); }; later(600, mem);
    const T = 1650; later(T, () => line('\n\nDetecting Primary Master   ... FIXED DISK 540 MB')); later(T + 330, () => line('\nDetecting Primary Slave    ... None')); later(T + 520, () => line('\nDetecting Secondary Master ... CD-ROM 4X')); later(T + 760, () => line('\nDetecting Floppy Drive A   ... 1.44 MB, 3.5 in.'));
    later(T + 1100, () => line('\n\nField link  : ' + (n(false, () => MG.up) ? 'hub on port 47300' : 'waiting for hub') + '\nSquads      : ' + n(0, () => S.squads.length) + ' on file\nCharacters  : ' + n(0, () => (MG.peers || []).length) + ' known\n')); later(T + 1550, () => line('\nStarting Workstation...\n')); 
    later(T + 2200, () => { q('.post', b).hidden = true; }); later(T + 2550, () => { q('.splash', b).hidden = false; }); later(T + 5600, done);
  }
  function first() { icons(); prefs(); bar(1); }

  /* ---- wiring ---- */
  function init() {
    const r = q('#wk'); r.innerHTML = '<div id="wk-desk"></div><div id="wk-bar"><button id="wk-sb"><img src="' + window.WK_SEAL + '" alt=""><b>Start</b></button><div id="wk-quick">' + ['combat', 'watch', 'world'].map(k => '<button data-set="' + k + '" title="Open the ' + SETS[k][0] + ' windows">' + SETS[k][0] + '</button>').join('') + '</div><div id="wk-tasks"></div><div id="wk-fight"></div><div id="wk-tray"><div id="dm-strip" class="dmstrip"></div><span id="wk-clock"></span></div></div><div id="wk-start" hidden><div class="sm-side">Workstation</div><div class="sm-main"><input id="wk-q" type="text" autocomplete="off" spellcheck="false" placeholder="Search apps, squads, NPCs, actions"><div id="wk-list"></div></div></div><div id="wk-fx"></div>'; desk = q('#wk-desk');
    document.documentElement.dataset.wk = P.style; wallLoad(); make('sb').v.innerHTML = '<div id="sbhost"></div>'; make('trd').v.innerHTML = '<div id="trdhost"></div>'; prefs();
    const clk = () => { q('#wk-clock').textContent = new Date().toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }); }; clk(); setInterval(clk, 5000);
    document.addEventListener('pointerdown', e => { const w = e.target.closest && e.target.closest('.wk'); if (w && w.dataset.w !== cur) focus(w.dataset.w); if (!e.target.closest('#wk-start,#wk-sb')) hideStart(); if (!e.target.closest('#wk-ctx')) { const c = q('#wk-ctx'); if (c) c.hidden = true; } const i = e.target.closest('.ico'); if (i) icoDrag(e, i); else if (e.target === desk) qa('.ico.on').forEach(x => x.classList.remove('on')); }, true);
    document.addEventListener('focusin', e => { const w = e.target.closest && e.target.closest('.wk'); if (w && w.dataset.w !== cur) focus(w.dataset.w); });
    addEventListener('blur', () => setTimeout(() => { const f = document.activeElement; if (f && f.tagName === 'IFRAME') { const w = f.closest('.wk'); if (w && w.dataset.w !== cur) focus(w.dataset.w); hideStart(); } }));
    document.addEventListener('dragstart', e => { if (!e.target.closest || !e.target.closest('[draggable=true]')) e.preventDefault(); });
    r.addEventListener('click', e => { const t = e.target, g = s => t.closest(s); let x;
      if (x = g('[data-wb]')) { const id = x.closest('.wk').dataset.w; x.dataset.wb === 'min' ? min(id) : x.dataset.wb === 'max' ? toggleMax(id) : (closeAll(id), isDlg(id) ? (slot = id, closeModal(), close(id)) : close(id)); return; }
      if (g('#wk-sb')) return start(); if (x = g('[data-style]')) return setStyle(x.dataset.style); if (x = g('[data-tone]')) return setTone(x.dataset.tone); if (x = g('[data-set]')) return setup(x.dataset.set); if (x = g('[data-saveset]')) return saveSetup(x.dataset.saveset); if (x = g('[data-app2]')) return openApp(x.dataset.app2); if (x = g('[data-scr]')) return open(x.dataset.scr); if (x = g('[data-tab]')) return tab(x.closest('.wk').dataset.w, x.dataset.tab); if (x = g('[data-hit]')) { hideStart(); return hits[x.dataset.hit][2](); }
      if (x = g('[data-task]')) { const id = x.dataset.task; return cur === id && !W[id].min ? min(id) : show(id); }
      if (x = g('.ico')) { if (+P.click === 1 && !(Date.now() - x._mv < 300)) openApp(x.dataset.app); return; }
      if (x = g('[data-do]')) { const d = x.dataset.do; if (d === 'wall') return wallPick(); if (d === 'unwall') { P.wall = 'seal'; keep(); wdb('readwrite', s => s.delete('wall')).then(wallLoad); return; } hideStart(); if (d === 'desk') showDesk(); if (d === 'closeall') Object.keys(W).forEach(close); if (d === 'boot') boot(true); if (d === 'line') { P.ico = {}; keep(); icons(); } if (d === 'legacy') return __uiSwitch('legacy'); if (d === 'unset') { P.set = {}; P.pos = {}; keep(); say('Setups are back to how they came.'); } } });
    r.addEventListener('dblclick', e => { const i = e.target.closest('.ico'); if (i && +P.click === 2) openApp(i.dataset.app); });
    r.addEventListener('change', e => { const d = e.target.dataset; if (d.pref) { P[d.pref] = e.target.value; keep(); prefs(); icons(); if (d.pref === 'cur' && P.style === 'sheet') setTone(P.tone || 'chimera'); } if (d.pref && W.disp && W.disp.open) FN.disp.paint(W.disp.v); });
    r.addEventListener('contextmenu', e => { const i = e.target.closest('.ico'), t = e.target.closest('.wt,.task'); if (i) { e.preventDefault(); const id = i.dataset.app; ctx(e.clientX, e.clientY, [['Open', () => openApp(id)], ['Change picture…', () => setPic(id)]].concat(P.pic[GRP.find(g => g[0] === id)[2]] ? [['Use the original picture', () => { delete P.pic[GRP.find(g => g[0] === id)[2]]; keep(); icons(); bar(1); }]] : [])); } else if (t) { e.preventDefault(); const id = t.dataset.task || t.parentNode.dataset.w; ctx(e.clientX, e.clientY, [['Bring to front', () => show(id)], ['Minimize', () => min(id)], [W[id].max ? 'Restore size' : 'Maximize', () => { show(id); toggleMax(id); }], ['Close', () => close(id)]]); } else if (e.target === desk) { e.preventDefault(); ctx(e.clientX, e.clientY, Object.keys(SETS).map(k => ['Open ' + SETS[k][0], () => setup(k)]).concat([['Line up icons', () => { P.ico = {}; keep(); icons(); }], ['Change background\u2026', wallPick], ['Settings', () => open('disp')]])); } });
    q('#wk-q').oninput = () => { hi = 0; list(); };
    addEventListener('keydown', e => { const c = e.ctrlKey || e.metaKey, k = e.key.toLowerCase(); if (c && k === 'k') { e.preventDefault(); return start(); }
      if (e.target.id === 'wk-q') { if (k === 'escape') hideStart(); else if (k === 'arrowdown' || k === 'arrowup') { hi = Math.max(0, Math.min(hits.length - 1, hi + (k === 'arrowdown' ? 1 : -1))); list(); e.preventDefault(); } else if (k === 'enter' && hits[hi]) { hideStart(); hits[hi][2](); } return; }
      if (k === 'escape') { const x = q('#wk-ctx'); if (x) x.hidden = true; if (slot && slots[slot]) { e.preventDefault(); closeModal(); } } if (k === 'enter' && e.target.classList && e.target.classList.contains('ico')) { e.preventDefault(); openApp(e.target.dataset.app); } }, true);
    let iT = 0; addEventListener('resize', () => { clearTimeout(iT); iT = setTimeout(() => { if (booted && !P.icoLock) icons(); Object.keys(W).forEach(put); }, 150); });
  }
  init();
  return { render, vis, host, dialog, open, close, show, setup, boot, bar, W, P, FN, SETS, SCR, GRP, frameLook, setStyle, setTone, toneCss, wallSet, tab, openApp, paint, mref: null, start: () => boot(), esc: E, say, get cur() { return cur; }, get launching() { return launching; }, addBar };
})();
