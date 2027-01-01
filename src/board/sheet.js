/* ===== COMBAT BOARD, the player's side: shows the DM's fight on the sheet, hands over this character, and takes back what happened to him ===== */
const CBX = (function () {
    let src1 = '', fr = null, box = null, ready = false, wait = [], open = false, live = false, T = 0, last = '';
    /* standing Move as the sheet counts it, without wounds and skills: the board takes care of those itself */
    const moveBase = () => { try { return Math.max(1, (Number(state.baseMovementSpaces) || 8) + statSp(state.str, state.dex) - encOver() - wetSpPenalty() - roughSpPenalty() - (window.__tp ? window.__tp.survSp() : 0)); } catch (e) { return 0; } };
    const LN = { 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 10: 1, 11: 1 }, up = m => mgFetch('/reply?cid=' + encodeURIComponent(mgCid()) + '&name=' + encodeURIComponent(mgName()), { method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: JSON.stringify({ type: 'cbx', m }), ms: 8000 });
    /* messages leave one after the other, so an order never overtakes another */
    let chain = Promise.resolve(); const send = m => { chain = chain.then(() => up(m)).catch(() => { }); };
    /* every container on the body, by the numbers the sheet's own grids use */
    const at = i => i >= 3100 ? ((state.front || {}).grids || [])[i - 3100] : i >= 3000 ? (state.pockets || [])[i - 3000] : (state.gearSlots || [])[i];
    const all = () => [].concat(state.gearSlots || [], (state.front || {}).grids || [], state.pockets || [], state.packMain || []).filter(Boolean);
    const where = c => { let i = (state.gearSlots || []).indexOf(c); if (i >= 0) return i; i = ((state.front || {}).grids || []).indexOf(c); if (i >= 0) return 3100 + i; i = (state.pockets || []).indexOf(c); return i >= 0 ? 3000 + i : 'pack'; };
    const J = v => { if (typeof v !== 'string') return v || {}; try { return JSON.parse(v); } catch (e) { return {}; } };
    const src = h => (/src="([^"]+)"/.exec(h || '') || [])[1] || '';
    async function small(u, w, h, port) { if (!/^data:|^blob:/.test(u || '')) return ''; if (!port && u.length < 24000) return u; try { const i = new Image(); i.src = u; await i.decode(); const c = document.createElement('canvas'); if (port) { c.width = c.height = 256; const s = Math.min(i.width, i.height); c.getContext('2d').drawImage(i, (i.width - s) / 2, 0, s, s, 0, 0, 256, 256); } else { const k = Math.min(1, w / i.width, h / i.height); c.width = Math.max(1, Math.round(i.width * k)); c.height = Math.max(1, Math.round(i.height * k)); c.getContext('2d').drawImage(i, 0, 0, c.width, c.height); } return c.toDataURL('image/webp', .84); } catch (e) { return ''; } }
    /* what the fire window says for every range: the attack bonus, and how many rounds he can fire. Opened and closed in one go, so nobody sees it */
    function fireInfo(pri) { const o = { bon: [0, 0, 0, 0, 0], ref: 0 }; window.__cbInfo = 1; try { window.tiriumApp.openFireModal(pri); ['Contact', 'Close', 'Near', 'Far', 'Extreme'].forEach((b, i) => { const q = document.querySelector('#fire-modal-range-btns [data-range=' + b + ']'); if (q) q.click(); const m = /^1d20(?: ([+-]) (\d+))?/.exec(document.getElementById('fire-modal-formula-preview').textContent); o.bon[i] = m && m[2] ? (m[1] === '-' ? -1 : 1) * Number(m[2]) : 0; }); o.ref = fireModalState.ref || 0; } catch (e) { console.error(e); } try { window.tiriumApp.closeFireModal(); } catch (e) { } window.__cbInfo = 0; return o; }
    const ubOf = p => { const a = window.__ubgl && __ubgl.mounted(p), u = a && __ubgl.ub(p) || {}; return a ? { id: a.id, name: a.name, cur: Number(u.cur) || 0, ammo: String(u.ammo || 'High Explosive Grenade').split('\n')[0].replace(/^[^A-Za-z]*/, '') } : null; };
    async function char() {
        try { if (__ubgl.off('pri')) saveAndRender(); } catch (e) { }
        const N = v => Number(v) || 0, S = state, sk = (Array.isArray(S.skills) ? S.skills : J(S.skills)) || [], L = Array.isArray(sk) ? sk : [], A = {}; L.forEach(x => { if (x.kind !== 'special') A[x.type] = (A[x.type] || 0) + N(x.bonus); });
        const guns = []; for (const p of ['pri', 'sec']) { if (!S[p + 'Name'] || /^(n\/a|none|no )/i.test(S[p + 'Name']) || !N(S[p + 'AmmoMax'])) continue; const m = J(S[p + 'Mods']), f = fireInfo(p === 'pri'), im = document.getElementById(p + '-tic'); guns.push({ slot: p, name: S[p + 'Name'], dmg: S[p + 'Damage'], range: S[p + 'Range'], rate: S[p + 'Firerate'], ammo: String(S[p + 'AmmoType'] || 'FMJ').split('\n')[0].replace(/^[^A-Za-z.\d]*/, ''), cur: N(S[p + 'AmmoCur']), max: N(S[p + 'AmmoMax']), cal: S[p + 'Caliber'], ref: f.ref, bon: f.bon, src: await small(im && im.src, 220, 110), sup: !!S[p + 'Suppressed'], lite: !!S[p + 'Light'], mods: m, ub: ubOf(p) }); }
        const m0 = J(S.priMods), rl = m0.rail || '', laser = !S.priLaser ? '' : /^x_ir|irlaser/.test(rl) ? 'ir' : /^x_co/.test(rl) ? 'red' : 'green', rig = [];
        for (const t of document.querySelectorAll('#gear-slots-tbody .pouch-tile')) {
            const n = ((t.querySelector('.pt-name') || {}).textContent || '').trim(), P = { name: n, front: !!t.dataset.frontZone, src: await small((t.querySelector('.pt-top img') || {}).src, 90, 90), grids: [] }; if (n[0] === '+') continue; if (n === 'POCKETS') P.pocket = true;
            for (const q of t.querySelectorAll('.gt-grid')) { const G = { cols: N(q.style.getPropertyValue('--cols')) || 1, rows: N(q.style.getPropertyValue('--rows')) || 1, items: [] }; for (const e of q.querySelectorAll('.gt')) { if (/gt-cut/.test(e.className)) continue; const sp = v => { const m = /(\d+)\s*\/\s*span\s*(\d+)/.exec(v) || [0, 1, 1]; return [+m[1], +m[2]]; }, x = sp(e.style.gridColumn), y = sp(e.style.gridRow), c = at(N(e.dataset.gtSlot)), it = c && ((e.dataset.gtT === 'm' ? c.mags : c.supplies) || [])[N(e.dataset.gtI)]; if (!it || it.kind === 'wallet') continue; const o = item(it, e.dataset.gtT === 'm'); Object.assign(o, { x: x[0], w: x[1], y: y[0], h: y[1], c: (e.className.split(' ').find(k => /^gt-/.test(k))) || 'gt-g', src: await small((e.querySelector('.tir-ic') || {}).src, 90, 90), bsrc: await small((e.querySelector('.tir-badge') || {}).src, 40, 40) }); G.items.push(o); } P.grids.push(G); }
            if (P.grids.some(q => q.items.length)) rig.push(P);
        }
        const pk = S.packMain; if (pk && ((pk.mags || []).length || (pk.supplies || []).length)) { const G = { cols: 6, rows: 1, items: [] }; let i = 0; for (const [L2, mg] of [[pk.mags || [], 1], [pk.supplies || [], 0]]) for (const it of L2) { if (it.kind === 'wallet') continue; const o = item(it, mg); let s = ''; try { s = mg ? tirMagUrl(it) : src(tirImg(it.name, 'tir-ic', null, it)); } catch (e) { } Object.assign(o, { x: i % 6 + 1, y: Math.floor(i / 6) + 1, w: 1, h: 1, c: mg ? 'gt-m' : 'gt-g', src: await small(s, 90, 90), bsrc: '' }); G.items.push(o); i++; } G.rows = Math.max(1, Math.ceil(i / 6)); rig.push({ name: S.packName && S.packName !== 'N/A' ? S.packName : 'Backpack', pack: true, src: await small((() => { try { return tirUrl(S.packName) || ''; } catch (e) { return ''; } })(), 90, 90), grids: [G] }); }
        const st = { limbs: JSON.parse(JSON.stringify(S.limbs)) }; ['e13_pain', 'e14_mental', 'g13_airway', 'g14_breathing', 'g15_circulation', 'g16_temperature', 'z15_circulationProgress', 'z5_totalDamage', 'z1_movePenalty', 'h5_debuffs', 'h6_debuffs', 'h7_debuffs', 'z2_armorDurability', 'carrierArmorVal'].forEach(k => { if (S[k] !== undefined) st[k] = S[k]; });
        const hm = J(S.helmetMods), skip = /^(all_atk|atk_|cqb_atk|long_atk|recoil_mit|semi_rof)/, title = String(S.callsignTitle || S.name || 'Operator');
        return { real: 1, call: title === title.toUpperCase() ? title.replace(/\b(\w)(\w*)/g, (m, a, b) => a + b.toLowerCase()) : title, tag: String(S.callsignTag || title.slice(0, 2)).slice(0, 4), name: S.name || title, theme: S.theme || 'chimera', role: S.subHeaderTitle || 'Operator', lvl: N(S.level) || 1, vit: N(S.totalVitality) || 8, eva: (N(S.evasion) || 8) + (A.evasion || 0), mvb: moveBase(), body: N(S.baseArmor), helm: N(S.helmetArmor), str: N(S.str), dex: N(S.dex), con: N(S.con), int: N(S.int), wis: N(S.wis), cha: N(S.cha), laser, nv: hm.nvg || (/^(apex|zenith)_mask$/.test(hm.face || '') ? 'nvg_ecoti' : ''), nvOn: !!S.nvgOn, stance: S.posture, guns, rig, st, port: await small(S.portraitDataUrl, 160, 160, true), sa: L.filter(x => x.kind === 'special').map(x => x.name), tr: L.filter(x => x.kind !== 'special' && x.type !== 'evasion' && !skip.test(x.type || '')).map(x => [x.type, N(x.bonus), x.name]), pr: J(S.profRanks), sk: J(S.skillRanks), medic: /medic|corpsman|doctor|surgeon|nurse/i.test(S.subHeaderTitle || '') ? 1 : 0, clock: true };
    }
    const item = (it, mg) => mg ? { ref: it.id, k: 'm', cal: it.caliber, cur: Number(it.current) || 0, max: Number(it.max) || 1, ammo: it.ammoType || 'FMJ', name: (it.caliber || '') + ' magazine' } : { ref: it.id, k: 's', name: it.name || 'Item', n: Number(it.current != null ? it.current : 1) || 0, max: Number(it.max) || 1 };
    /* what happened on the board: wounds, armor, rounds and everything that was used up */
    function self(d) { sent = 0; healing = 0; 
        if (!live || !d || d.cid !== mgCid()) return; const S = state; if (d.st) { for (const r in LN) { const a = S.limbs[r], b = d.st.limbs[r]; if (a && b) { a.cur = b.cur; a.inj = b.inj; a.stages = b.stages || {}; } } ['e13_pain', 'e14_mental', 'g13_airway', 'g14_breathing', 'g15_circulation', 'g16_temperature', 'z15_circulationProgress', 'z5_totalDamage', 'z1_movePenalty', 'h5_debuffs', 'h6_debuffs', 'h7_debuffs', 'z2_armorDurability'].forEach(k => { if (d.st[k] !== undefined) S[k] = d.st[k]; }); }
        (d.guns || []).forEach(g => { if (!g.slot) return; if (window.__ubgl) { const u = __ubgl.ub(g.slot); if (u && u.on) __ubgl.off(g.slot); } if (g.ub) S[g.slot + 'Ub'] = Object.assign({}, S[g.slot + 'Ub'] || {}, { cur: g.ub.cur, ammo: g.ub.ammo }); S[g.slot + 'AmmoCur'] = g.am; const o = String(S[g.slot + 'AmmoType'] || '').split('\n')[0].replace(/^[^A-Za-z.\d]*/, ''); if (g.ammo && o !== g.ammo) S[g.slot + 'AmmoType'] = g.ammo; });
        const M = new Map((d.items || []).map(x => [x.ref, x])); all().forEach(c => { (c.mags || []).forEach(m => { const x = M.get(m.id); if (x) { m.current = x.n; if (x.ammo) m.ammoType = x.ammo; } }); if (c.supplies) c.supplies = c.supplies.filter(s => { const x = M.get(s.id); if (!x) return true; s.current = x.n; if (x.n > 0) return true; (S.cbGone = S.cbGone || {})[s.id] = { it: s, at: where(c) }; return false; }); });
        /* used up, but the DM starts the fight again: it goes back where it was */
        for (const id in S.cbGone || {}) { const x = M.get(id), g = S.cbGone[id]; if (!x || !(x.n > 0)) continue; const c = g.at === 'pack' ? S.packMain : at(g.at); if (c) { g.it.current = x.n; (c.supplies = c.supplies || []).push(g.it); delete S.cbGone[id]; } }
        if (d.stance) S.posture = d.stance; S.cbAwake = d.awake ? 1 : 0; try { saveAndRender(); } catch (e) { console.error(e); }
    }
    /* ---- the board is a tab of the sheet, next to Home Page. The header stays, every other tab stays open ---- */
    const nav = () => document.getElementById('sheet-tabs-nav'); let wired = false, tab = null, y0 = 0, back = 'home';
    function css() {
        const st = document.createElement('style'); st.textContent = `#cbx{display:none;flex:1 1 0;min-height:0;position:relative;background:#0b0f12}
html.cbx-on{height:100%;overflow:hidden!important}html.cbx-on body{height:calc(100% - var(--bar-h,0px))!important;min-height:0!important;overflow:hidden!important}html.cbx-on body>main,html.cbx-on body>footer{display:none!important}html.cbx-on #cbx{display:flex}
html.cbx-on body>header,html.cbx-on body>header.sticky{flex:none;position:relative!important;top:0!important}html.cbx-on #btn-undo{display:none!important}#cbx iframe{flex:1;border:0;width:100%;height:auto;min-height:0;display:block}
html.cbx-look #mag-modal-body button[onclick*="('act')"],html.cbx-look #tir-pop button[onclick*="('act')"]{display:none!important}
#cbx-act{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:2147482000;display:flex;gap:12px;align-items:center;max-width:min(620px,calc(100vw - 24px));background:#12161a;border:1px solid #47545f;border-left:4px solid var(--theme-primary,#10b981);padding:10px 14px;color:#e2e8f0;font:13px/1.4 Inter,sans-serif;box-shadow:0 8px 30px rgba(0,0,0,.7)}#cbx-act button{flex:none}
#cbx-over{position:fixed;inset:var(--bar-h,0px) 0 0 0;z-index:9700;background:rgba(6,8,10,.72);display:flex;align-items:center;justify-content:center;padding:18px}#cbx-over>div{width:min(440px,100%);padding:0 0 18px;text-align:center}#cbx-over h3{margin:0 0 14px;padding:12px;font:700 20px 'Chakra Petch',sans-serif;letter-spacing:.06em;border-bottom:1px solid #2e3740;color:#fff}#cbx-over p{margin:0 20px 18px;font-size:15px;color:#cbd5e1}`; document.head.appendChild(st);
    }
    function build() {
        if (box) return; if (!wired) css(); box = document.createElement('div'); box.id = 'cbx'; const hd = document.querySelector('body>header'); hd.parentNode.insertBefore(box, hd.nextSibling);
        const h = document.getElementById('cb-src').textContent.replace(/<~\/script/g, '</script'); fr = document.createElement('iframe'); fr.allow = 'autoplay'; fr.src = src1 = URL.createObjectURL(new Blob([h], { type: 'text/html' })); box.appendChild(fr);
        if (wired) return; wired = true;
        nav().addEventListener('click', e => { const t = e.target.closest('.sheet-tab'); if (!t) return; if (t === tab) show(true); else if (open && !/^(backpack|inventory)$/.test(t.dataset.tab || '')) show(false, 1); }, true);
        addEventListener('message', e => { const d = e.data; if (!d || d.cb !== 1 || !fr || e.source !== fr.contentWindow) return; if (d.op === 'ready') { ready = true; if (!open) post({ op: 'hid', v: 1 }); let snd = null; try { snd = JSON.parse(localStorage.getItem('tirium_cb_sound') || 'null'); } catch (e) { } post({ op: 'client', id: mgCid(), snd }); wait.splice(0).forEach(m => post(m)); } else if (d.op === 'out') send(d.m); else if (d.op === 'self') self(d.d); else if (d.op === 'inspect') inspect(d); else if (d.op === 'attn') { if (live && !open) { shut(); show(true); } } else if (d.op === 'turn') turn = d; else if (d.op === 'snd') { try { localStorage.setItem('tirium_cb_sound', JSON.stringify(d.d)); } catch (e) { } } });
        /* Enter, Escape and the camera keys belong to the board while it is in front, also when he last clicked in the header */
        const keys = e => { if (!open || !fr || e.ctrlKey || e.metaKey || e.altKey || !(/^(Enter|Escape|Arrow\w+)$/.test(e.key) || /^Key[WASD]$/.test(e.code))) return; const up = e.type === 'keyup'; if (up) { post({ op: 'key', k: e.key, c: e.code, up: 1 }); return; } if (/INPUT|SELECT|TEXTAREA/.test(e.target.tagName) || e.target.isContentEditable) return; const r = fr.getBoundingClientRect(); if (document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2) !== fr) return; e.preventDefault(); e.stopImmediatePropagation(); if (!e.repeat) post({ op: 'key', k: e.key, c: e.code }); try { fr.focus(); } catch (x) { } };
        addEventListener('keydown', keys, true); addEventListener('keyup', keys, true);
        guard();
    }
    const post = m => { try { fr.contentWindow.postMessage(Object.assign({ cb: 1 }, m), '*'); } catch (e) { } };
    /* the tab comes with the fight and goes when he leaves it */
    function tabOn(v) { if (v && !tab) { tab = document.createElement('button'); tab.type = 'button'; tab.className = 'sheet-tab'; tab.id = 'cbx-tab'; tab.innerHTML = '<span>⚔️</span> Combat'; const h = nav().querySelector('[data-tab=home]'); nav().insertBefore(tab, h ? h.nextSibling : nav().firstChild); } else if (!v && tab) { tab.remove(); tab = null; } }
    function show(v, byTab) {
        if (v === open) return; if (live) { post({ op: 'hid', v: v ? 0 : 1 }); fast(true, !v); } const a = nav().querySelector('.sheet-tab.active');
        if (v) { back = (a && a.dataset.tab) || back; y0 = scrollY; open = true; nav().querySelectorAll('.sheet-tab').forEach(t => t.classList.toggle('active', t === tab)); document.documentElement.classList.add('cbx-on'); scrollTo(0, 0); setTimeout(() => { try { fr.focus(); } catch (e) { } }, 50); }
        else { open = false; document.documentElement.classList.remove('cbx-on'); if (tab) tab.classList.remove('active'); if (!byTab) { try { switchTab(back); } catch (e) { } scrollTo(0, y0); } }
    }
    /* the item's own window from the sheet, with what it does in the fight under it */
    let actEl = null; const seen = () => ['modal-mag-manager', 'modal-inspect'].some(i => { const m = document.getElementById(i); return m && !m.classList.contains('hidden'); }) || [...document.querySelectorAll('#tir-pop')].some(m => m.offsetWidth);
    function lookEnd() { if (actEl) actEl.remove(); actEl = null; document.documentElement.classList.remove('cbx-look'); }
    function shut() { ['modal-mag-manager', 'modal-inspect', 'modal-medical-treat'].forEach(i => { const m = document.getElementById(i); if (m) m.classList.add('hidden'); }); try { popClose(); } catch (e) { } lookEnd(); }
    function inspect(d) {
        shut(); let ok = false; try {
            if (d.slot) { openItemPopup('e:' + d.slot); ok = true; }
            else for (const i of carriedContainers()) { const c = slotRef(i); if (!c) continue; const m = (c.mags || []).findIndex(x => x && x.id === d.ref), k = (c.supplies || []).findIndex(x => x && x.id === d.ref); if (m >= 0) { openInspectMagModal(i, m); ok = true; break; } if (k >= 0) { openInspectSupplyModal(i, k); ok = true; break; } }
        } catch (e) { console.error('inspect', e); }
        document.documentElement.classList.add('cbx-look');
        if (d.act) { actEl = document.createElement('div'); actEl.id = 'cbx-act'; actEl.innerHTML = '<span></span><button type="button" class="tactical-btn theme py-2 px-4 font-bold"></button>'; actEl.querySelector('span').textContent = d.txt || ''; const b = actEl.querySelector('button'); b.textContent = d.act.t; b.disabled = !!d.act.off; b.style.opacity = d.act.off ? .4 : 1; b.title = d.act.off ? 'Not possible right now' : ''; b.onclick = () => { shut(); post({ op: 'use', id: d.id }); try { fr.focus(); } catch (e) { } }; document.body.appendChild(actEl); }
        if (!ok && !d.act) { lookEnd(); return; } const t = setInterval(() => { if (!seen() && ok || !open) { clearInterval(t); if (!seen()) lookEnd(); } }, 200);
    }
    /* during a fight the board keeps count: firing, reloading and treating happen there, or the two would disagree */
    function guard() {
        const A = window.tiriumApp, gate = (o, n) => { const g = o && o[n]; if (typeof g !== 'function' || g.__cb) return; const w = function () { if (!live || window.__cbInfo) return g.apply(this, arguments); shut(); show(true); showToast('During a fight you do this here, on the Combat tab.', '⚔️ COMBAT'); }; w.__cb = 1; o[n] = w; };
        ['openFireModal', 'useSupply', 'unloadMag', 'unloadPouchMags', 'reloadMagFromStack', 'fillPouchMags'].forEach(n => gate(A, n)); gate(window, '__openMeleeFire');
        /* grenades: the sheet's own throw knows nothing about the board and the grenade would just be gone. It opens on the board instead, ready to aim. Drones are not on the board yet and keep their own window */
        const th = window.__openThrow; if (typeof th === 'function' && !th.__cb) { const w = function (si, i) { const c = live && slotRef(si), it = c && c.supplies && c.supplies[i]; if (!it || it.kind === 'drone') return th.apply(this, arguments); shut(); try { document.getElementById('modal-inspect').classList.add('hidden'); } catch (e) { } show(true); post({ op: 'take', ref: it.id }); }; w.__cb = 1; window.__openThrow = w; }
/* wounds may be treated on the Vitals tab too: in his own turn, for one action. The board hears about it */
        document.addEventListener('click', e => {
            if (!live) return; const b = e.target.closest && e.target.closest('button,[onclick]'); if (!b) return; const oc = b.getAttribute('onclick') || '', out = b.hasAttribute('data-ms-out'), ex = oc.match(/__exam\('(\w+)'(?:, ?'?(\w+))?/);
            const stop = t => { e.preventDefault(); e.stopImmediatePropagation(); showToast(t, '⚔️ COMBAT'); };
            if (out || ex && ex[1] === 'mode' && ex[2] === 'other') { e.preventDefault(); e.stopImmediatePropagation(); shut(); show(true); post({ op: 'vit' }); return; } /* the same menu, for a teammate, with everything the character has learned */
            if (!(b.hasAttribute('data-ms-item') || ex && !/^(mode|who|limb|add|max)$/.test(ex[1]) || /runMedProc|restoreLimbFullHP|applySystemicTreatment|takePainkillersC2/.test(oc))) return;
            if (!turn.my) return stop('Treating wounds takes an action. Wait for your turn.'); if (turn.act < 1 && !turn.lp) return stop('No actions left this turn.'); if (sent) return stop('One moment.'); healing = Date.now();
        }, true);
        setInterval(watch, 150);
    }
    const MK = ['e13_pain', 'e14_mental', 'g13_airway', 'g14_breathing', 'g15_circulation', 'g16_temperature', 'z15_circulationProgress', 'z5_totalDamage', 'z1_movePenalty', 'h5_debuffs', 'h6_debuffs', 'h7_debuffs'];
    let turn = { my: false, act: 0 }, healing = 0, base = '', prev = '', sent = 0;
    const medNow = () => { const S = state, st = { limbs: {} }; for (const r in LN) { const a = S.limbs[r]; if (a) st.limbs[r] = { cur: a.cur, inj: a.inj, stages: a.stages || {} }; } MK.forEach(k => { st[k] = S[k]; }); return st; }, bag = () => all().flatMap(c => (c.supplies || []).map(x => ({ ref: x.id, n: x.current })));
    function watch() {
        if (!live) { healing = 0; return; } if (sent && Date.now() - sent > 5000) sent = 0; const st = medNow(), j = JSON.stringify([st, bag()]); if (!healing || Date.now() - healing > 90000) { base = prev = j; healing = 0; return; }
        if (j === base) return; if (j !== prev) { prev = j; return; } /* it has settled: that was the treatment */ healing = 0; base = j; sent = Date.now(); turn.act--; post({ op: 'med', d: { st, items: bag() } });
    }
    /* the fight is over: say why, and let him leave. Beaten players wait for the DM */
    let ov = null; function overOff() { if (ov) ov.remove(); ov = null; }
    function overBox(m) {
        overOff(); shut(); const lost = m.w === 0; ov = document.createElement('div'); ov.id = 'cbx-over'; ov.innerHTML = '<div class="sheet-card rounded" role="dialog" aria-modal="true"><h3></h3><p></p>' + (lost ? '' : '<button type="button" class="tactical-btn theme py-2 px-5 font-bold">EXIT COMBAT</button>') + '</div>';
        ov.querySelector('h3').textContent = lost ? 'EVERYONE IS DOWN' : 'COMBAT OVER'; ov.querySelector('p').textContent = lost ? 'Wait for the DM.' : m.t || 'The DM ended the fight.'; const b = ov.querySelector('button'); if (b) b.onclick = leave; document.body.appendChild(ov); if (b) b.focus();
    }
    /* level, traits, special actions and the like go to the board as soon as they change on the sheet */
    const SIG = ['baseMovementSpaces', 'name', 'callsignTitle', 'subHeaderTitle', 'level', 'totalVitality', 'evasion', 'str', 'dex', 'con', 'int', 'wis', 'cha', 'skills', 'profRanks', 'skillRanks', 'android', 'priAttachBonus', 'secAttachBonus', 'priGroup', 'secGroup']; let sg = '', sg1 = '', sgT = 0;
    const sign = () => JSON.stringify(SIG.map(k => state[k])) + Object.values(state.limbs || {}).map(l => l && l.max).join();
    /* between fights the DM always has the newest character: healed wounds, other gear, filled magazines */
    let fs = '', fs1 = ''; const full = () => { const o = {}; for (const k in state) if (/^(pri|sec|melee|carrier|helm|mask|nvg|armor|posture|z2_)/i.test(k)) o[k] = state[k]; return sign() + JSON.stringify([medNow(), all(), o], (k, v) => typeof v === 'string' && v.length > 400 ? v.length : v); };
    const again = () => { fs = fs1 = full(); sg = sg1 = sign(); return char().then(o => send({ k: 'char', o })); };
    /* posture is one thing: what you pick on the sheet happens on the board, by the same rules as there, and the board's answer sets the sheet */
    document.addEventListener('click', e => { const b = live && e.target.closest && e.target.closest('.posture-btn'); if (!b) return; e.preventDefault(); e.stopImmediatePropagation(); if (!turn.my) return showToast('You can change your posture in your own turn.', '⚔️ COMBAT'); post({ op: 'stance', v: b.getAttribute('data-posture') }); }, true);
    /* a full medical reset while the fight is still on counts there as well */
    document.addEventListener('click', e => { if (live && e.target.closest && e.target.closest('#btn-vitals-full-reset')) setTimeout(() => { base = prev = ''; healing = 0; send({ k: 'medreset', st: Object.assign(medNow(), { z2_armorDurability: state.z2_armorDurability }) }); }, 0); });
    function follow() { if (sgT) return; sg = sg1 = sign(); sgT = setInterval(() => { try { if (!live) { const f = full(); if (f !== fs) { if (f === fs1) again().catch(e => console.error('char', e)); else fs1 = f; } return; } if (left) return; const q = sign(); if (q === sg) { sg1 = q; return; } if (q !== sg1) { sg1 = q; return; } sg = q; /* settled for a moment: nobody is typing in it */ char().then(o => { const d = { lm: {} }; ['call', 'role', 'lvl', 'mvb', 'vit', 'eva', 'str', 'dex', 'con', 'int', 'wis', 'cha', 'sa', 'tr', 'pr', 'sk'].forEach(k => d[k] = o[k]); d.guns = (o.guns || []).map(g => ({ name: g.name, slot: g.slot, bon: g.bon })); for (const r in o.st.limbs) d.lm[r] = Number(o.st.limbs[r].max) || 0; send({ k: 'charup', d }); }).catch(e => console.error('charup', e)); } catch (e) { console.error(e); } }, 500); }
    let left = false; function leave() { overOff(); left = true; live = false; fast(false); show(false); tabOn(false); gone(); }
    /* he is out: the board goes away completely, with its sounds and everything it was drawing. The next fight gets a fresh one */
    function gone() { if (!box) return; post({ op: 'mute', v: 1 }); box.style.display = 'none'; const b0 = box; b0.id = ''; setTimeout(() => b0.remove(), 80); box = fr = null; ready = false; wait = []; if (src1) URL.revokeObjectURL(src1); src1 = ''; }
    /* while a fight is on, ask the DM's hub many times a second instead of every three seconds */
    function fast(v, slow) { clearInterval(T); if (v) T = setInterval(() => { try { mgPoll(); } catch (e) { } }, slow ? 400 : 130); }
    function start() { follow(); left = false; live = true; fast(true); tabOn(true); show(true); }
    function recv(m) {
        if (!m) return; if (m.k === 'char?') { left = false; build(); state.cbGone = {}; follow(); again().catch(e => console.error('char', e)); return; }
        if (m.k === 'over') { if (live) overBox(m); if (ready) post({ op: 'msg', m }); return; }
        if (m.k === 'end') { if (live && (!ov || !ov.querySelector('button'))) overBox({ w: 2 }); fast(false); state.cbGone = {}; if (ready) post({ op: 'msg', m }); return; }
        if (left && m.k !== 'full') return; build(); if (m.k === 'full') { overOff(); if (!live) start(); else fast(true, !open); } else if (!live && m.k === 'up') { start(); } if (ready) post({ op: 'msg', m }); else if (m.k !== 'full') wait.push({ op: 'msg', m });
    }
    return { recv, char, show, get live() { return live; }, get frame() { return fr; } };
})();
window.__cbx = CBX;
