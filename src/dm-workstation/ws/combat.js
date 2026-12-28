/* ===== COMBAT CONTROL: forward squads, set distances per player, run turns and the gunfight from one window ===== */
function cbBandFor(cid, sq, m) { const C = cbS(), by = (C.by || {})[cid] || {}; return by[m.id] || by[sq.id] || WK.FN.combat.auto(cid, sq) || cbBand(C.mem[m.id]); }
WK.FN.combat = (function () {
  const E = WK.esc, C = () => cbS(), CUT0 = [5, 25, 80, 300], cut = () => S.cbcut || CUT0, ex = {}; let host = null, last = '', open = {}, only = '';
  const squads = () => S.squads.filter(s => s.members && s.members.length), up = s => s.members.filter(m => !isOut(m)), inn = s => s.members.some(m => C().mem[m.id] != null);
  const players = () => (MG.peers || []).slice().sort((a, b) => (mgOnline(b) ? 1 : 0) - (mgOnline(a) ? 1 : 0) || String(a.name || a.cid).localeCompare(String(b.name || b.cid)));
  /* a squad's place on the mission map: the marker picked for it */
  const marks = () => ((S.mission && S.mission.items) || []).filter(i => i.k === 'mk' && i.lat != null), mark = s => { const id = (C().mk || {})[s.id]; return id && marks().find(i => i.id === id); };
  const metres = (cid, s) => { const p = (MG.pp || {})[cid], k = mark(s); return p && k ? Math.round(sqDist([p.lat, p.lon], [k.lat, k.lon])) : null; };
  const auto = (cid, s) => { const d = metres(cid, s); if (d == null) return ''; const i = cut().findIndex(c => d <= c); return CB_BANDS[i < 0 ? 4 : i]; };
  const push = () => { save(); if (C().on) cbPushNow(); }, sbDoc = () => { try { return document.getElementById('sbframe').contentDocument; } catch (e) { return null; } };
  const vol = v => { const d = sbDoc(), r = d && d.getElementById('mv'); if (!r) return 80; if (v != null) { r.value = v; r.dispatchEvent(new Event('input', { bubbles: true })); } return +r.value; };
  const ini = () => inS(), upNow = () => { const O = inOrder(); return O[ini().cur] || O[0]; }, short = x => x.t === 'np' && x.sn ? x.n.slice(x.sn.length + 3) : x.n;
  const opt = (a, v) => a.map(o => '<option value="' + E(o[0]) + '"' + (String(o[0]) === String(v) ? ' selected' : '') + '>' + E(o[1]) + '</option>').join(''), bands = v => opt(CB_BANDS.map(b => [b, b]), v);
  const DEF = () => (S.cbst = S.cbst || { fwd: true, ini: true, snd: true });

  function start() {
    const L = squads().filter(s => inn(s) && up(s).length), st = DEF(); if (!L.length) return WK.say('Tick at least one squad first.'); const c = C(); c.sq = L[0].id;
    if (st.fwd) { players().filter(mgOnline).forEach(p => { if (!(c.no || {})[p.cid]) c.to[p.cid] = 1; }); if (Object.keys(c.to).length) quiet(() => ACT.cbfwd()); else WK.say('No players are connected yet, so nobody was shown the enemies.'); }
    if (st.ini && !ini().on) { inSync(); const I = ini(); I.inc = I.inc || {}; L.forEach(s => { I.inc[s.id] = true; }); I.list.forEach(x => { if (x.i != null || x.out) return; if (x.t === 'pl') mgSendTo(x.id, { id: mgXid(), type: 'inreq', ts: Date.now() }); else if (I.inc[x.sq]) x.i = 1 + Math.floor(Math.random() * 20); }); const O = inOrder(); if (O.length > 1) { I.first = ''; I.on = true; I.round = 1; inSetCur(0); inCast(); } }
    if (st.snd) { const n = L.map(s => [s, Math.min(...players().map(p => { const d = metres(p.cid, s); return d == null ? 9e9 : d; }), 9e9)]).sort((a, b) => a[1] - b[1])[0][0]; ffqStart(n); }
    save(); render(); paint(true);
  }
  function end() { quiet(() => { if (C().on) ACT.cbrecall(); }); if (ini().on) ACT.inendc(); ffqStop(); save(); render(); paint(true); WK.say('Fight ended. Enemies recalled, turn order cleared, gunfight stopped.'); }
  const quiet = f => { try { cbMute = true; f(); } finally { cbMute = false; } };
  const live = () => C().on || ini().on || !!ffqSq;

  function html() {
    const c = C(), st = DEF(), ps = players(), L = squads(), on = live(), u = ini().on ? upNow() : null, fs = S.squads.find(s => s.id === ffqSq); if (!L.length) return '<div class="cc-empty"><p>No enemy squads yet.</p>' + WK.addBar + '</div>';
    let h = '<div class="cc-go">' + (on ? '<button class="btn danger cc-big" data-cc="end">End fight</button>' : '<button class="btn pri cc-big" data-cc="start">Start fight</button>') + '<div class="cc-parts">' +
      [['fwd', 'Show enemies to players', c.on], ['ini', 'Turn order', ini().on], ['snd', 'Gunfight sound', !!ffqSq]].map(x => on ? '<button class="btn sm' + (x[2] ? ' on' : '') + '" data-cc="part" data-k="' + x[0] + '">' + x[1] + ': ' + (x[2] ? 'on' : 'off') + '</button>' : '<label><input type="checkbox" data-cs="' + x[0] + '"' + (st[x[0]] ? ' checked' : '') + '> ' + x[1] + '</label>').join('') + '</div><span style="flex:1"></span><button class="btn" data-cc="app" data-k="gen">+ Generate Squad</button></div>';
    if (u) h += '<div class="cc-turn"><b>Round ' + ini().round + '</b><span>' + E(short(u)) + ' is up</span><button class="btn pri" data-cc="next">End turn</button></div>';
    c.pend.forEach(p => { h += '<div class="cc-pend"><span><b>' + E(p.who) + '</b> ' + (p.nade ? 'threw ' : 'fired ') + E(p.w) + ': ' + p.items.map(i => E(i.tn) + ' ' + i.hits.map(x => E(x.loc || 'blast') + ' ' + x.dmg).join(', ')).join('; ') + '</span><button class="btn sm pri" data-act="cbok" data-id="' + E(p.id) + '">Approve</button><button class="btn sm" data-act="cbno" data-id="' + E(p.id) + '">Reject</button></div>'; });
    if (ffqSq && fs) h += '<div class="cc-snd"><label>Volume <input type="range" min="0" max="100" value="' + vol() + '" data-ccr="vol"></label><label>Sounds like <select data-ccs="env"><option value="">Soundboard setting</option>' + opt(FFQ_ENV.map(e => [e[0], e[1]]), fs.ffp || '') + '</select></label><label>Distance <select data-ccs="dist">' + opt(FFQ_DISTS, ffqDist(fs)) + '</select></label><button class="btn sm" data-cc="app" data-k="sb">Soundboard</button></div>';
    h += '<div class="cc-tw"><table class="cc"><thead><tr><th>Enemies</th>' + ps.map(p => '<th><label title="Send enemies to this player"><input type="checkbox" data-ccto="' + E(p.cid) + '"' + ((c.on ? c.to[p.cid] : !(c.no || {})[p.cid]) ? ' checked' : '') + '> ' + E(p.name || p.cid) + '</label>' + (mgOnline(p) ? '' : '<small>offline</small>') + '</th>').join('') + (ps.length ? '' : '<th>All players</th>') + '</tr></thead><tbody>';
    L.forEach(s => {
      const k = mark(s), cell = (cid, key, man, val, d) => '<td><select data-ccb="' + E(cid) + '|' + E(key) + '" class="' + (man ? 'man' : '') + '">' + bands(val) + '</select>' + (man ? '<button class="linkbtn" data-cc="auto" data-k="' + E(cid) + '|' + E(key) + '">undo</button>' : d != null ? '<small>' + d + ' m</small>' : '') + '</td>', m0 = up(s)[0] || s.members[0];
      h += '<tr class="cc-s' + (inn(s) ? '' : ' cc-off') + '"><td><input type="checkbox" data-ccsq="' + E(s.id) + '"' + (inn(s) ? ' checked' : '') + ' title="In the fight"><button class="linkbtn cc-x" data-cc="exp" data-k="' + E(s.id) + '">' + (ex[s.id] ? '\u2212' : '+') + '</button><button class="linkbtn cc-n" data-act="open" data-id="' + E(s.id) + '" title="Open this squad">' + E(s.name) + '</button><small>' + up(s).length + ' of ' + s.members.length + ' up</small><select data-ccmk="' + E(s.id) + '" title="Marker on the Mission Map. Distances are measured from it."><option value="">No map marker</option>' + opt(marks().map(i => [i.id, i.lb || 'Marker ' + (i.t || '')]), k ? k.id : '') + '<option value="+">Put a new marker on the map</option></select></td>' +
        (ps.length ? ps.map(p => { const b = ((c.by || {})[p.cid] || {})[s.id]; return cell(p.cid, s.id, !!b, b || auto(p.cid, s) || cbBand(c.mem[m0.id]), metres(p.cid, s)); }).join('') : cell('*', s.id, false, cbBand(c.mem[m0.id]), null)) + '</tr>';
      if (ex[s.id]) s.members.slice().sort((a, b) => isOut(a) - isOut(b)).forEach(m => { const f = c.mem[m.id] != null, sm = solStatus(m); h += '<tr class="cc-m"><td><input type="checkbox" data-ccm="' + E(m.id) + '"' + (f ? ' checked' : '') + '> ' + E(cbName(s, m)) + ' <span class="chip ' + sm.cls + '">' + E(sm.text) + '</span></td>' + (ps.length ? ps.map(p => { const by = (c.by || {})[p.cid] || {}; return cell(p.cid, m.id, !!by[m.id], by[m.id] || by[s.id] || auto(p.cid, s) || cbBand(c.mem[m.id]), null); }).join('') : cell('*', m.id, false, cbBand(c.mem[m.id]), null)) + '</tr>'; });
    });
    return h + '</tbody></table></div><div class="cc-foot"><span>Up to, in meters:</span>' + CB_BANDS.slice(0, 4).map((b, i) => '<label>' + b + ' <input type="number" min="1" data-cccut="' + i + '" value="' + cut()[i] + '"></label>').join('') + '<label class="cc-auto"><input type="checkbox" data-ccauto' + (c.auto ? ' checked' : '') + '> Approve attacks for me</label></div>';
  }
  function paint(h) { if (h && h !== true) { host = h; last = ''; } if (!host || !WK.vis('combat')) return; const a = document.activeElement; if (h !== true && a && host.contains(a) && /^(INPUT|SELECT)$/.test(a.tagName) && a.type !== 'checkbox' && last) return; const n = html(); if (n === last) return; const w = host.querySelector('.cc-tw'), sx = w ? w.scrollLeft : 0; last = n; host.innerHTML = n; const w2 = host.querySelector('.cc-tw'); if (w2) w2.scrollLeft = sx; }
  function strip() { const f = document.getElementById('wk-fight'); if (!f || f.contains(document.activeElement) && document.activeElement.type === 'range') return; const on = live(), n = C().pend.length, u = ini().on && upNow(), h = !on && !n ? '' : (u ? '<span>Round ' + ini().round + ': <b>' + E(short(u)) + '</b></span><button class="btn sm pri" data-cc="next">End turn</button>' : '<span><b>Fight on</b></span>') + (ffqSq ? '<label title="Soundboard volume">Vol <input type="range" min="0" max="100" value="' + vol() + '" data-ccr="vol"></label>' : '') + (n ? '<button class="btn sm amber" data-cc="app" data-k="combat">' + n + ' to approve</button>' : ''); if (f._h !== h) { f._h = h; f.innerHTML = h; } }
  let sig = ''; function moved() { const c = C(); if (!c.on) return; const s = Object.keys(c.to).map(p => cbSqs().map(q => auto(p, q)).join()).join('|'); if (s !== sig) { sig = s; cbPushNow(); } }
  function tick() { try { paint(); strip(); moved(); } catch (e) { } }
  setInterval(() => { tick(); if (WK.xoff && !(WK.W.xfer && WK.W.xfer.open)) { WK.xoff(); WK.xoff = null; } }, 1000);

  const A = { start, end, next() { inNext(); paint(true); strip(); }, app: k => WK.open(k), exp: k => { ex[k] = !ex[k]; paint(true); },
    auto: k => { const [p, id] = k.split('|'); delete ((C().by || {})[p] || {})[id]; push(); paint(true); },
    part: k => { if (k === 'fwd') quiet(() => C().on ? ACT.cbrecall() : (players().filter(mgOnline).forEach(p => { if (!(C().no || {})[p.cid]) C().to[p.cid] = 1; }), ACT.cbfwd())); if (k === 'ini') { if (ini().on) ACT.inendc(); else WK.open('ini'); } if (k === 'snd') { if (ffqSq) ffqStop(); else { const s = squads().find(x => inn(x) && up(x).length); if (s) ffqStart(s); } } render(); paint(true); } };
  document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('[data-cc]'); if (b) A[b.dataset.cc](b.dataset.k); });
  document.addEventListener('input', e => { if (e.target.dataset && e.target.dataset.ccr) vol(+e.target.value); });
  document.addEventListener('change', e => {
    const t = e.target, d = t.dataset || {}, c = C(); let hitIt = true;
    if (d.cs) DEF()[d.cs] = t.checked;
    else if (d.ccsq) { const s = S.squads.find(x => x.id === d.ccsq); s.members.forEach(m => { if (t.checked) c.mem[m.id] = c.mem[m.id] || 'Near'; else delete c.mem[m.id]; }); if (t.checked) c.sq = s.id; else if (c.sq === s.id) c.sq = (cbSqs()[0] || {}).id || ''; if (ini().on && t.checked) ACT.inadd({ dataset: { id: s.id, sq: '1' } }); }
    else if (d.ccm) { if (t.checked) c.mem[d.ccm] = c.mem[d.ccm] || 'Near'; else delete c.mem[d.ccm]; }
    else if (d.ccb) { const [p, id] = d.ccb.split('|'); if (p === '*') { const s = S.squads.find(x => x.id === id); (s ? s.members.map(m => m.id) : [id]).forEach(m => { if (c.mem[m] != null || !s) c.mem[m] = t.value; }); } else { c.by = c.by || {}; (c.by[p] = c.by[p] || {})[id] = t.value; } }
    else if (d.ccto) { c.no = c.no || {}; if (t.checked) { delete c.no[d.ccto]; if (c.on) c.to[d.ccto] = 1; } else { c.no[d.ccto] = 1; if (c.to[d.ccto]) { delete c.to[d.ccto]; if (c.on) mgSendTo(d.ccto, { id: mgXid(), type: 'cbclose', ts: Date.now(), gid: c.gid }); if (c.sent) delete c.sent[d.ccto]; } } }
    else if (d.cccut) { const a = [...cut()]; a[d.cccut] = Math.max(1, +t.value || 1); S.cbcut = a.map((v, i) => i ? Math.max(v, a[i - 1] + 1) : v); }
    else if (d.ccauto !== undefined) c.auto = t.checked;
    else if (d.ccmk) { c.mk = c.mk || {}; if (t.value === '+') place(d.ccmk); else if (t.value) c.mk[d.ccmk] = t.value; else delete c.mk[d.ccmk]; }
    else if (d.ccs) { const s = S.squads.find(x => x.id === ffqSq); if (s) { if (d.ccs === 'env') { s.ffp = t.value; sbNpc({ k: 'ffsquad', op: 'env', p: s.ffp }); } else { s.ffd = +t.value; sbNpc({ k: 'ffsquad', op: 'dist', d: s.ffd }); } } }
    else hitIt = false;
    if (hitIt) { t.blur(); push(); paint(true); }
  });
  /* a GM-only hostile marker in the middle of the current map view */
  function place(sid) {
    const s = S.squads.find(x => x.id === sid); if (!S.mission) S.mission = { title: '', notes: '', center: null, ao: null, items: [] }; let ll = null; try { const m = V.ed && V.ed.map; if (m) { const x = m.getCenter(); ll = { lat: x.lat, lon: x.lng }; } } catch (e) { }
    const ao = S.mission.ao; if (!ll && ao) ll = { lat: (ao.n + ao.s) / 2, lon: (ao.e + ao.w) / 2 }; if (!ll && S.mission.center) ll = S.mission.center; if (!ll) return WK.say('Open the Mission Map and set the area first.');
    const it = { id: 'sq' + mgXid(), k: 'mk', aff: 'H', t: 'inf', sz: '', st: '', lb: String(s.name).slice(0, 40), lat: +ll.lat.toFixed(6), lon: +ll.lon.toFixed(6), hid: 1 }; S.mission = Object.assign({}, S.mission, { items: S.mission.items.concat([it]) }); C().mk[sid] = it.id; save(); if (WK.vis('map')) WK.paint('map', true); WK.say(s.name + ' is on the Mission Map. Only you can see it. Drag it into place.');
  }
  return { paint, tick, auto, strip, start, end, cmds: () => live() ? [['End turn', 'Fight', A.next], ['End fight', 'Fight', end]] : [['Start fight', 'Fight', () => { WK.open('combat'); start(); }]] };
})();
/* "Close squad" closes that window and brings the squad list forward */
{ const menu0 = ACT.menu; ACT.menu = function (el) { WK.close('squad'); return menu0.call(ACT, el); }; }
/* buttons anywhere in the Dashboard open the matching app window, the same one its desktop icon opens */
WK.SCR.forEach(s => { if (s[2].slice(0, 2) !== 'a:') return; const a = s[2].slice(2), f = ACT[a]; ACT[a] = function (el) { return WK.launching === s[0] || (el && el.dataset && el.dataset.id) ? f.call(ACT, el) : WK.open(s[0]); }; });
