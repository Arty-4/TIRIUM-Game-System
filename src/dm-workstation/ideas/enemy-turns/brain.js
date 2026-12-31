/* ===== BRAIN: what an enemy does on his turn, from his training, his faction and his job. =====
   Combat is narrative: there is no battle map. Everything is said with what the handbook and the sheets already have:
   a list of positions with limited room (scene.js), the range that follows from them, stance (standing, crouched, prone), exposure (exposed, concealed, partial, full, hidden) and what the cover is made of.
   One turn = movement + 2 quick actions or 1 full action. Grenades, launchers and rockets always come back with ask:true. */
const BRAIN = (function (SC) {
  'use strict';
  const cl = (v, a, b) => Math.max(a, Math.min(b, v)), rnd = () => Math.random(), pick = a => a[Math.floor(rnd() * a.length)], SK = ['green', 'regular', 'veteran', 'elite', 'legendary'], BAND = ['Contact', 'Close', 'Near', 'Far', 'Extreme'];
  /* how a kind of force fights. nerve: holds together under losses. team: covers each other. aggr: pushes forward. care: looks after the wounded (0 never, 1 always)
     led: how much they depend on the leader. brk: what they do when they break. spray: wastes ammo */
  const DOC = {
    sof:      { n: 'Special forces', nerve: .12, team: .2, aggr: .75, care: 1, led: .1, brk: 'withdraw', spray: 0 },
    west:     { n: 'Western army', nerve: .05, team: .12, aggr: .6, care: 1, led: .3, brk: 'withdraw', spray: .1 },
    east:     { n: 'Eastern army', nerve: .04, team: 0, aggr: .65, care: .65, led: .6, brk: 'withdraw', spray: .35 },
    conscript:{ n: 'Conscript army', nerve: -.08, team: -.12, aggr: .4, care: .4, led: .8, brk: 'surrender', spray: .5 },
    pmc:      { n: 'Contractors', nerve: -.02, team: .08, aggr: .45, care: .85, led: .25, brk: 'withdraw', spray: .15, paid: 1 },
    insurgent:{ n: 'Insurgents', nerve: .06, team: -.05, aggr: .5, care: .4, led: .4, brk: 'scatter', spray: .5, hitrun: 1 },
    zealot:   { n: 'Fanatics', nerve: .4, team: -.08, aggr: .85, care: .2, led: .3, brk: 'laststand', spray: .55 },
    gang:     { n: 'Criminals', nerve: -.14, team: -.2, aggr: .55, care: .1, led: .5, brk: 'scatter', spray: .7, bully: 1 },
    police:   { n: 'Police', nerve: .04, team: .1, aggr: .3, care: .95, led: .4, brk: 'withdraw', spray: 0, contain: 1 },
    guard:    { n: 'Security guards', nerve: -.08, team: -.04, aggr: .15, care: .6, led: .5, brk: 'withdraw', spray: .25, paid: 1, post: 1 },
    ghost:    { n: 'Black operations', nerve: .22, team: .2, aggr: .85, care: .55, led: .05, brk: 'withdraw', spray: 0 }
  };
  const BY = { ussof: 'sof', sas: 'sof', rm: 'west', usmc: 'west', sable: 'ghost', helix: 'pmc', the_directorate: 'sof', punished_wolves: 'pmc', halvorsen_logistics: 'pmc', corp: 'guard', is: 'zealot', aq: 'zealot', bh: 'zealot', as: 'zealot', tb: 'insurgent', hu: 'insurgent', fa: 'insurgent', mi: 'insurgent', us: 'west', uk: 'west', ca: 'west', de: 'west', fr: 'west', br: 'west', ru: 'east', cn: 'east', ir: 'east', by: 'east', kp: 'conscript', ve: 'conscript', sy: 'conscript', cu: 'conscript', mm: 'conscript',
    pu_hound: 'sof', pu_raider: 'sof', pu_comanche: 'sof', pu_yaeger: 'sof', pu_janus: 'ghost', pu_romeo: 'pmc', pu_konni: 'east', pu_vod13: 'east', pu_sphinx78: 'east', pu_morskaya: 'east', pu_zmey: 'pmc', pu_pmc_elite: 'pmc', pu_defy: 'pmc', pu_ursus: 'insurgent', pu_renegades: 'gang', pu_balkan_dragons: 'gang', pu_cherepa: 'gang', pu_black_movement: 'insurgent', pu_moi_crisis: 'police', pu_ekolog: 'guard', pu_rhine: 'guard', pu_blackfly: 'pmc' };
  const GRP = { military: 'west', insurgent: 'insurgent', pmc: 'pmc', criminal: 'gang', police: 'police', other: 'guard', 'helix group': 'pmc', 'player units': 'pmc', legacy: 'pmc', custom: 'pmc' };
  const docOf = (fac, over) => DOC[over] ? over : BY[fac && fac.id] || GRP[String((fac && fac.group) || '').toLowerCase()] || 'pmc';
  function traits(sq, m) { const t = Math.max(0, SK.indexOf(m.skill || sq.skill)), d = DOC[sq.ai.doc]; return { t, d, sense: cl(.16 + .2 * t, .1, .97), team: cl(.1 + .2 * t + d.team, 0, 1), nerve: cl(.3 + .13 * t + d.nerve, .1, 1.1) }; }


  const up = (W, H, side) => W.units.filter(u => u.side === side && !u.gone && !u.gaveUp && !H.st(u.m).dead && !H.st(u.m).out), rng = (W, u, p) => SC.band(SC.meters(W.sc, u, p));
  const inPos = (W, id, not) => W.units.filter(x => x !== not && x.pos === id && !x.gone).length, free = (W, u) => W.sc.pos.filter(p => p.cap > inPos(W, p.id, u) && !W.units.some(x => x.side !== u.side && x.pos === p.id && !x.gone));
  /* he has got around somebody's side: on the left or right, level with him or next to it, and the other man is not on that same side */
  const angle = (W, u, p) => u.side2 !== 'c' && u.side2 !== p.side2 && Math.abs(u.z - p.z) <= 1 && W.sc.n > 2;
  /* a hidden player is only known about if he just fired */
  const spotted = (W, p) => p.expo !== 'hidden' || p.shot >= W.round - 1;
  const PROT = { exposed: 1, concealed: .8, partial: .5, full: .12, hidden: .15 }, MATW = { none: 1, light: 1.3, cover: 1, hard: .85 }, STW = { standing: 1, crouched: .85, prone: .7 };
  const risk = u => PROT[u.expo || 'exposed'] * (u.expo === 'partial' || u.expo === 'full' ? MATW[u.cover || 'none'] : 1) * STW[u.stance || 'standing'];

  function morale(W, H, sq) {
    const all = W.units.filter(u => u.sq === sq), ok = all.filter(u => !u.gone && !u.gaveUp && !H.st(u.m).dead && !H.st(u.m).out), d = DOC[sq.ai.doc], t = Math.max(0, SK.indexOf(sq.skill)), foe = up(W, H, 'pc').length, lead = all.find(u => u.m.role === 'leader');
    let v = .52 + .1 * t + d.nerve - 1.05 * (1 - ok.length / Math.max(1, sq.ai.n0)) - ok.reduce((a, u) => a + (u.supp || 0), 0) / Math.max(1, ok.length) * .025 + (sq.ai.wins || 0) * .1;
    if (lead && !ok.includes(lead)) v -= .22 * d.led; if (foe > ok.length * 1.5) v -= .1; if (d.bully) v += ok.length >= foe * 2 ? .15 : -.08; if (d.paid && ok.length <= sq.ai.n0 / 2) v -= .08;
    return { v, s: v > .42 ? 'steady' : v > .24 ? 'shaken' : v > .06 ? 'breaking' : 'broken', up: ok, all, lead };
  }
  function plan(W, H, sq) {
    const A = sq.ai, M = morale(W, H, sq), d = DOC[A.doc], t = Math.max(0, SK.indexOf(sq.skill)), ok = M.up, foe = up(W, H, 'pc'), seen = foe.filter(p => spotted(W, p)); A.round = (A.round || 0) + 1; A.mor = M;
    if (!ok.length) return A.plan = { k: 'none', t: '' }; const leadUp = M.lead && ok.includes(M.lead); if (leadUp) A.lost = 0; else A.lost = (A.lost || 0) + 1; const led = leadUp || t >= 2 && A.lost > 1 || rnd() > d.led, P = (k, tx) => A.plan = { k, t: tx, led };
    if (M.s === 'broken') { if (d.brk === 'laststand') return P('laststand', 'Nobody is leaving. They fight where they are.'); if (d.brk === 'surrender' || d.brk === 'withdraw' && t <= 1 && ok.length <= 2) return P('surrender', 'They have had enough and give up.'); if (d.brk === 'scatter' || t < 1) return P('scatter', 'They break and run, each on his own.'); return P('withdraw', 'Too many losses. They pull out and cover each other.'); }
    if (M.s === 'breaking' && d.brk !== 'laststand') return d.brk === 'scatter' || t < 1 ? P(t < 1 ? 'pinned' : 'scatter', t < 1 ? 'Nobody wants to move. They stay down.' : 'They start slipping away.') : P('withdraw', 'The fight is going badly. They pull back in good order.');
    if (!foe.length) return P('watch', 'They watch and wait.'); if (!seen.length) return P('search', 'They have lost sight of you.');
    const ratio = ok.length * (1 + .28 * t) / (foe.length * 1.5);
    if (!led) return P('alone', 'Nobody is giving orders. Each man looks after himself.');
    if (A.type === 'sniper') return P('standoff', 'The sniper team stays far away and shoots from hiding.');
    if (A.type === 'recon' && ratio < 1.6) return P('withdraw', 'Scouts do not fight fair fights. They slip away.');
    if (d.hitrun && t >= 1 && A.round >= 5 && ratio < 1.6) return P('withdraw', 'Hit and run. They fade away before help arrives.');
    if (d.contain) return ratio > 2.2 && t >= 2 ? P('assault', 'They go in, flashbangs first.') : P('hold', 'They contain you and wait for you to give up.');
    if (A.type === 'guard' || A.type === 'checkpoint' || d.post) return P('hold', 'They hold their position and make you come to them.');
    if (M.s === 'shaken' || d.aggr * ratio < .62) return P('hold', 'They stay in cover and trade shots.');
    if (traits(sq, ok[0]).team >= .44 && ok.length >= 4) { const heavy = u => /gunner|marksman|sniper|spotter|medic/.test(u.m.role), base = ok.filter(heavy), rest = ok.filter(u => !heavy(u)); while (base.length < Math.floor(ok.length / 2) && rest.length > 2) base.push(rest.pop()); const q = P('flank', 'Half of them keep you busy while the rest work around your side.'); q.base = base.map(u => u.id); q.move = rest.map(u => u.id); return q; }
    return P('attack', d.spray > .4 ? 'They push at you, shooting a lot.' : 'They move up on you.');
  }

  const the = s => String(s || 'his cover').replace(/^(an?|some|one more) /, 'the '), be = s => /ditch|\bdip\b|brush|ferns|grass|steam|\bdark\b|alcove|passage|entrance|doorway|\bdoor\b|booth|crack|lobby|steps down|landing|smoke|stall/.test(s || '') ? 'in ' : 'behind ';
  /* ---------- one soldier's turn ---------- */
  const nm = u => (u.m.infected ? (u.m.label || 'It') + ' ' : '') + String(u.m.name || 'He').split(' ').pop(), STEP = [1, 1, 1, 2, 3];
  function turn(W, H, u) {
    const sq = u.sq, m = u.m, s0 = H.st(m); if (u.gone || s0.dead || s0.out) return null; if (u.gaveUp) return { u, acts: [], say: nm(u) + ' keeps his hands up.', why: '' };
    if (m.infected) return beast(W, H, u); if (sq.ai.civ) return civilian(W, H, u); if (!sq.ai.plan || sq.ai.planned !== W.round) { sq.ai.planned = W.round; plan(W, H, sq); }
    const A = sq.ai, P = A.plan, tr = traits(sq, m), d = tr.d, t = tr.t, S = W.sc, L = { con: 0 }, g = H.gun(m), mates = W.units.filter(x => x.sq === sq && x !== u && !x.gone && !x.gaveUp && !H.st(x.m).dead), okM = mates.filter(x => !H.st(x.m).out), foe = up(W, H, 'pc'), seen = foe.filter(p => spotted(W, p)), supp = u.supp || 0, pinned = supp >= 3.5 + tr.nerve * 7, near = foe.length ? Math.min(...foe.map(p => rng(W, u, p))) : 4, firing = okM.some(x => x.fired >= W.round - 1), lo = g ? H.band(g) : [0, 1]; let mover = false, note = '';
    const R = { u, acts: [], plan: P, st: { stance: u.stance || 'standing', expo: u.expo || 'exposed', cover: u.cover || 'none', spot: u.spot || '' }, z: u.z, pos: u.pos || null, side: u.side2 || 'c' }; let q = 2, mv = 1, did = [];
    const act = (k, o, c) => { R.acts.push(Object.assign({ k }, o)); q -= c == null ? 1 : c; }, set = (e, c, spot) => { R.st.expo = e; R.st.cover = c || 'none'; R.st.spot = spot || ''; }, haveCov = () => /partial|full/.test(R.st.expo) && !!R.pos, moves = () => mv + Math.max(0, q), stance = s => { R.st.stance = s; };
    const fin = (say, why) => { R.say = nm(u) + ' ' + say; R.why = why || ''; return R; }, join = () => did.length > 1 ? did.slice(0, -1).join(', ') + ' and ' + did[did.length - 1] : did[0] || '';
    /* spend movement first, then quick actions (each one is a Dash) */
    const pay = n => { while (n-- > 0) { if (mv) mv = 0; else { q--; R.dash = 1; } } };
    const MV = { hard: 3, cover: 2.2, light: 1.2, none: .8 }, settle = (p, down) => { R.pos = p.id; R.z = p.z; R.side = p.side; if (p.con) { set('concealed', 'none', p.name); stance(near >= 2 ? 'prone' : 'crouched'); } else { set(down && p.full ? 'full' : 'partial', p.mat, p.name); stance('crouched'); } };
    /* get behind something on this stretch of ground, if there is room. Trained men look for what stops bullets; green ones take the closest thing */
    function cover(down) {
      if (!mv && q < 1) return false; const o = free(W, u).filter(p => p.z === R.z && p.id !== R.pos).map(p => [p, MV[p.mat] * tr.sense + (p.full ? .5 : 0) * (down ? 2 : 1) * tr.sense + (p.side === R.side ? .3 : 0) + (p.side === A.side && P.k === 'flank' ? .4 : 0) + rnd() * 3 * (1.1 - tr.sense)]).sort((a, b) => b[1] - a[1]);
      if (!o.length || t < 1 && rnd() < .3) { if (t >= 1 || rnd() < .35) { if (R.st.stance !== 'prone') { stance('prone'); did.push(t >= 1 && !o.length && !haveCov() ? 'finds no room behind anything and drops flat' : 'drops flat on the ground'); mv = 0; } } return false; }
      const p = o[0][0], run = !mv; pay(1); settle(p, down); const lie = !p.con && !down && t >= 1 && near >= 2 && rnd() < (m.role === 'gunner' ? .6 : near >= 3 ? .4 : .08); if (lie) stance('prone');
      did.push(p.con ? (run ? 'runs into ' : 'slips into ') + p.name : lie ? 'lies down ' + be(p.name) + p.name : (run ? pick(['sprints to ', 'runs for ']) : supp > 3 ? 'scrambles to ' : pick(['gets to ', 'moves to '])) + p.name); return true;
    }
    const hide = () => { if (haveCov() && (SC.at(S, R.pos) || {}).full) { if (R.st.expo !== 'full') { set('full', R.st.cover, R.st.spot); did.push('ducks all the way down ' + be(R.st.spot) + the(R.st.spot)); } return true; } return cover(true) || haveCov(); };
    /* go one stretch forward (-1) or back (+1). Far apart, that takes more than one turn. A covered way keeps him protected; open ground does not */
    function shift(dir, side) {
      const z2 = R.z + dir; if (z2 < 0 || z2 > S.n - 1) return 'edge'; const go = side || R.side, wy = SC.way(S, Math.min(R.z, z2), go), need = S.moves - (u.pdir === dir ? u.prog || 0 : 0), can = Math.min(need, t < 1 || dir > 0 || P.k === 'laststand' ? 3 : wy.cov ? 3 : 2, moves()); R.way = wy; pay(can);
      if (R.st.stance === 'prone') stance('crouched'); if (can < need) { u.prog = (u.pdir === dir ? u.prog || 0 : 0) + can; u.pdir = dir; R.pos = null; R.side = go; set(wy.cov ? 'partial' : 'exposed', wy.cov ? 'cover' : 'none', wy.cov ? wy.t : ''); return 'part'; }
      u.prog = 0; u.pdir = 0; R.z = z2; R.side = go; R.pos = null; const o = free(W, u).filter(p => p.z === z2).map(p => [p, MV[p.mat] * tr.sense + (p.side === go ? 1.6 : 0) + (side && p.side !== go ? -1.5 : 0) + rnd() * 2.5 * (1.1 - tr.sense)]).sort((a, b) => b[1] - a[1])[0];
      if (o && (t >= 1 || rnd() < .6)) settle(o[0]); else { set('exposed'); if (t >= 1) stance('prone'); } return 'there';
    }
    const to = () => R.pos ? R.st.spot : 'open ground', along = () => R.way.cov ? 'using ' + R.way.t + ' for cover' : 'across ' + R.way.t;
    const bandAfter = p => SC.band(SC.meters(S, { z: R.z, pos: R.pos }, p)), flanks = p => angle(W, { z: R.z, side2: R.side }, p);

    /* --- giving up, running, pulling out --- */
    if (P.k === 'surrender' || P.k === 'scatter' && d.bully && near <= 1 && rnd() < .6) { u.gaveUp = 1; R.acts.push({ k: 'surrender' }); set('exposed'); stance('standing'); return fin('throws down his weapon and raises his hands.', P.t); }
    if (P.k === 'scatter' || P.k === 'withdraw') {
      const hurt = mates.find(x => H.st(x.m).out && !(x.moved >= W.round) && x.behind !== u.id); if (hurt && P.k === 'withdraw' && d.care * tr.team > .4 && !mates.some(x => x.drag === hurt.id)) { hurt.moved = W.round; act('drag', { t: hurt.id }, 2); u.drag = hurt.id; const got = shift(1); if (got !== 'edge') { hurt.z = R.z; hurt.pos = null; hurt.side2 = R.side; } if (got === 'edge') { u.gone = hurt.gone = 1; R.acts.push({ k: 'leave' }); return fin('disappears, carrying ' + nm(hurt) + '.', 'They do not leave their wounded behind.'); } return fin('grabs ' + nm(hurt) + ' by the vest and drags him back.', 'They do not leave their wounded behind.'); }
      if (P.k === 'withdraw' && tr.team > .4 && okM.length && (W.round + A.order.indexOf(u.id)) % 2 === 0 && !pinned && seen.length) { if (!haveCov()) cover(false); const r = shoot(did.length ? join() + ' and covers the others with ' : 'covers the others with ', 'They take turns: one half shoots, the other half moves.', 1, 'cover'); if (r) return r; did = []; }
      const sm = H.nades(m).find(x => x.kind === 'smoke'); if (sm && t >= 2 && P.k === 'withdraw' && near <= 3 && !(A.smoke >= W.round - 2)) { A.smoke = W.round; act('nade', { g: sm.name, kind: 'smoke', ask: true }); shift(1); set('concealed', 'none', 'the smoke'); return fin('throws smoke and falls back through it.', 'Smoke hides the retreat.'); }
      const got = shift(1); if (got === 'edge') { u.gone = 1; R.acts.push({ k: 'leave' }); return fin(P.k === 'scatter' ? 'is gone.' : 'slips out of sight and is gone.', P.t); } if (P.k === 'scatter') { set('exposed'); R.pos = null; stance('standing'); }
      return fin(P.k === 'scatter' ? pick(['turns and runs.', 'runs without looking back.']) : got === 'there' ? 'falls back to ' + to() + '.' : 'falls back, ' + along() + '.', P.t);
    }

    /* --- bleeding --- */
    if (s0.bleed && H.canAid(m, m) && (t >= 1 || rnd() < .4)) { if (risk(u) > .3) hide(); if (q > 0) { act('aid', { t: u.id }); did.push('treats his own wound'); } return fin(join() + '.', 'He is bleeding, and he cannot fight if he passes out.'); }

    /* --- somebody else is down --- */
    const down = mates.filter(x => { const s = H.st(x.m); return (s.out || s.bleed && (s.crit || m.med)) && !(x.helper && x.helper !== u.id && x.helpAt >= W.round - 1); })[0], medic = okM.some(x => x.m.med);
    if (down && !pinned && H.canAid(m, down.m) && (m.med || tr.team > .4 && !medic && A.order.indexOf(u.id) % 2 === 0) && rnd() < d.care + (m.med ? .25 : 0)) {
      down.helper = u.id; down.helpAt = W.round; const open = !(down.pos && /partial|full/.test(down.expo)) && seen.length > 0, awayZ = down.z - u.z, sm = H.nades(m).find(x => x.kind === 'smoke'), him = nm(down); const reach = () => { if (!awayZ) { pay(1); return true; } const r = shift(Math.sign(awayZ)); return r === 'there' && R.z === down.z; };
      if (open && t >= 2 && !firing) { if (sm) { act('nade', { g: sm.name, kind: 'smoke', ask: true }); down.smoked = 1; if (!haveCov()) cover(true); return fin('throws smoke in front of ' + him + (did.length ? ' and ' + join() : '') + '.', him + ' is lying in the open. ' + (m.med ? 'The medic' : 'He') + ' will not run into gunfire to reach him.'); }
        if (!(u.waited >= W.round - 1)) { u.waited = W.round; okM.forEach(x => x.askCover = W.round); if (!haveCov()) cover(true); return fin((did.length ? join() + ' and shouts' : 'shouts') + ' for covering fire.', him + ' is lying in the open. He waits for the others to shoot before he runs.'); } }
      const two = free(W, u).filter(p => p.z === down.z && !p.con && p.cap - inPos(W, p.id, u) >= 2).sort((a, b) => MV[b.mat] - MV[a.mat])[0]; if (awayZ && !reach()) return fin('makes his way toward ' + him + ', ' + along() + '.', m.med ? 'He is the medic, and somebody is down.' : 'Somebody is down and the medic cannot get there.');
      if (open && t >= 1 && two && q > 1) { const sp = two.name; mv = 0; act('drag', { t: down.id }, 2); settle(two); down.pos = two.id; down.side2 = two.side; down.expo = two.full ? 'full' : 'partial'; down.cover = two.mat; down.spot = sp; return fin('runs out, grabs ' + him + ' and drags him to ' + sp + '.', 'First out of the line of fire, then he treats him.'); }
      if (!open || t < 1 || !two || q <= 1) { if (q < 1) return fin('runs to ' + him + '.', 'He will treat him next.'); mv = 0; act('aid', { t: down.id }); { const pp = SC.at(S, down.pos); if (pp && pp.cap > inPos(W, pp.id, u)) settle(pp, true); else { R.side = down.side2; R.pos = null; set('exposed'); } } stance('crouched'); const again = u.lastAid === down.id; u.lastAid = down.id; return fin((again ? 'keeps working on ' + him : 'kneels next to ' + him + ' and starts treating him') + '.', m.med ? open ? 'That is his job, even out here in the open.' : 'That is his job, and they are behind cover.' : 'The medic cannot do it, and he has been taught first aid.'); }
    }

    /* --- too much fire coming in --- */
    if (pinned) { hide(); if (!haveCov()) stance('prone'); if (g && g.loaded < g.mag * .5 && g.spare > 0 && t >= 1 && q > 0) { act('reload', {}); did.push('reloads'); } else if (t >= 2 && seen.length && q > 0) { const p = pick(seen); act('fire', { t: p.id, burst: H.burst(g, 'short', near), blind: 1 }); did.push('fires over the top without looking'); } return fin(t < 1 ? (did.length ? join() + ' and ' : '') + pick(['covers his head.', 'will not come out.', 'freezes.']) : did.length ? join() + '.' : 'stays down.', 'Too many rounds are landing around him.'); }

    /* --- empty magazine --- */
    if (g && g.loaded <= (t >= 2 ? g.mag * .2 : 0) && g.spare > 0) { const open = risk(u) > .45; if (t >= 1 && open) hide(); act('reload', {}); did.push(t < 1 && open ? 'reloads standing in the open' : 'reloads'); if (q > 0 && t >= 1 && seen.length) { if (R.st.expo === 'full') R.st.expo = 'partial'; g.fresh = 1; const r = shoot(join() + ', then ', '', 1); g.fresh = 0; if (r) { r.why = 'He changes magazines ' + (t >= 2 ? 'before he runs dry, and only' : 'when he can,') + ' behind cover.'; return r; } } return fin(join() + '.', t >= 2 ? 'He changes magazines before he runs dry, and only behind cover.' : 'His magazine is empty.'); }
    if (!g || g.loaded <= 0) { hide(); return fin((join() || 'stays out of sight') + '.', 'He is out of ammunition.'); }
    if (!seen.length) { if (P.k === 'search' && t >= 1 && near > 1 && rnd() < d.aggr) { const got = shift(-1); return fin(got === 'there' ? 'creeps up to ' + to() + ', looking for you.' : 'moves up slowly, ' + along() + '.', P.t); } if (!haveCov()) cover(false); act('watch', {}, 2); return fin((did.length ? join() + ' and watches' : 'watches') + ' the last place he saw you.', 'If you show yourself, he shoots first.'); }

    /* --- fighting --- */
    const want = P.k === 'laststand' ? 0 : P.k === 'standoff' ? 4 : P.k === 'attack' || P.k === 'assault' ? (d.aggr > .7 || P.k === 'assault' ? 1 : 2) : P.k === 'flank' ? 2 : near; mover = P.k === 'flank' && P.move.includes(u.id);
    if (P.k === 'standoff' && (u.same || 0) >= 2) { const o = free(W, u).filter(p => p.z === R.z && p.id !== R.pos).sort((a, b) => b.con - a.con || rnd() - .5)[0]; if (o) { u.same = 0; pay(1); settle(o); if (o.con) R.st.expo = 'hidden'; stance('prone'); did.push('crawls to ' + o.name); note = 'A good sniper never shoots three times from the same place.'; } }
    else if (mover && !seen.some(flanks)) {
      if (!A.side) { const v = s => S.ways.filter(w => w.side === s && w.cov).length + rnd() * .5; A.side = v('l') >= v('r') ? 'l' : 'r'; } const goal = Math.min(...foe.map(p => p.z)) + 1;
      if (firing || t >= 3) { if (R.z > goal) { const got = shift(-1, A.side), sd = A.side === 'l' ? 'left' : 'right'; if (seen.some(flanks)) { did.push('reaches ' + to() + ' on your ' + sd); note = 'From there your cover does not help you as much.'; } else { did.push(got === 'there' ? ((SC.at(S, R.pos) || {}).side === A.side ? 'works around the ' + sd + ' to ' : 'moves up to ') + to() : 'moves up on the ' + sd + ', ' + along()); if (got !== 'there' || q < 1) return fin(join() + '.', 'The others keep you busy while he does it.'); note = 'The others keep you busy while he does it.'; } }
        else { const o = free(W, u).filter(p => p.z === R.z && p.side === A.side)[0]; if (o) { pay(1); settle(o); did.push('slips around to ' + o.name); note = 'He is looking for a clear shot past your cover.'; } } } else note = 'He waits for the others to start shooting before he moves.'; }
    else if (mover) note = 'From there your cover does not help you as much.';
    else if ((near > want || lo[1] < near) && !/hold|alone|pinned|flank|standoff/.test(P.k)) { const got = shift(-1), rush = P.k === 'laststand' || t < 1; if (got !== 'edge') did.push(got === 'there' ? (rush ? 'runs up to ' : 'moves up to ') + to() : (rush ? 'charges ' : 'moves up, ') + along()); note = P.t; if (got === 'part' && q < 1) return fin(join() + '.', note); }
    else if (P.k === 'attack' || P.k === 'assault') note = 'He is as close as he wants to be.'; else if (P.k === 'alone') note = P.t; else if (P.k === 'hold') note = 'He holds his position.'; else if (P.k === 'flank') note = 'He keeps you busy so the others can move.';
    if (!haveCov() && !(R.st.expo === 'hidden') && !(R.st.expo === 'concealed' && rnd() < .6) && !(R.way && !R.pos) && mv && (t >= 1 || rnd() < .55)) cover(false); else if (R.st.expo === 'full') { R.st.expo = 'partial'; if (rnd() < .5) did.push('leans out'); }
    if (R.st.expo === 'exposed' && mv && t >= 1 && near >= 2 && R.st.stance !== 'prone') { stance('prone'); did.push('goes prone'); mv = 0; } if (P.k === 'standoff' && R.st.stance !== 'prone') { stance('prone'); }
    /* explosives: only when they make sense, and always the GM's call */
    if (q > 0 && t >= 1 && !A.lastNade && rnd() < .2 + tr.sense * .4) { const N = H.nades(m), dug = seen.filter(p => /partial|full/.test(p.expo) && bandAfter(p) >= 1 && bandAfter(p) <= 2 && !okM.some(x => rng(W, x, p) === 0))[0], fr = N.find(x => x.kind === 'frag'), fl = N.find(x => x.kind === 'flash'), x = fl && (P.k === 'assault' || seen.some(flanks)) && dug ? [fl, 'to blind you before they go in'] : fr && dug ? [fr, 'because bullets are not getting through your cover'] : null;
      if (x) { A.lastNade = W.round; act('nade', { g: x[0].name, kind: x[0].kind, t: dug.id, ask: true }); return fin((did.length ? join() + ' and ' : '') + 'wants to throw a ' + x[0].name.replace(/ Grenade$/, ' grenade') + ' at ' + dug.name + '.', 'He uses it ' + x[1] + '.'); }
      const rk = H.rocket(m); if (rk && near >= 2 && foe.length > 1) { const p = seen.find(z => H.isVehicle(z)) || seen.find(z => /partial|full/.test(z.expo) && z.cover === 'hard'); if (p) { A.lastNade = W.round; act('rocket', { t: p.id, slot: rk.slot, ask: true }, 2); return fin('wants to fire his ' + rk.name + ' at ' + p.name + '.', H.isVehicle(p) ? 'It is made for vehicles.' : 'Nothing else gets through cover like that.'); } } }
    if (A.lastNade && W.round - A.lastNade > 2) A.lastNade = 0;
    const r = q > 0 && shoot(did.length ? join() + ' and ' : '', note); if (r) return r;
    if (g.loaded < g.mag * .6 && g.spare > 0 && q > 0) { act('reload', {}); did.push('changes magazines'); return fin(join() + '.', note || 'He uses the quiet moment.'); }
    return fin((join() || 'stays where he is') + '.', note || P.t);

    function shoot(lead, why, max, how) {
      const v = seen.filter(p => bandAfter(p) - lo[1] < 2).map(p => ({ p, r: bandAfter(p) })); if (!v.length || g.loaded <= 0 && !g.fresh) return null;
      const eff = p => { const i = ['full', 'partial', 'exposed'].indexOf(p.expo); return flanks(p) && i >= 0 ? ['partial', 'exposed', 'exposed'][i] : p.expo; };
      v.forEach(x => { x.v = t < 1 ? -x.r + rnd() : PROT[eff(x.p)] * 2.2 * STW[x.p.stance || 'standing'] + (x.p.shot >= W.round - 1 ? .7 : 0) + (H.st(x.p.m).hp < .6 ? .6 * tr.sense : 0) - Math.max(0, x.r - lo[1], lo[0] - x.r) * .6 + (A.focus === x.p.id ? .5 * tr.team : 0) + (rnd() - .5) * 2 * (1 - tr.sense); }); v.sort((a, b) => b.v - a.v); const x = v[0], who = x.p.name; if (tr.team > .5) A.focus = x.p.id;
      const keep = m.role === 'gunner' && g.auto || how === 'cover' || m.role !== 'medic' && ((P.k === 'flank' && !mover || u.askCover >= W.round - 1) && g.auto && tr.team > .4 && x.r <= 3), wild = !keep && g.auto && rnd() < d.spray * (1.1 - tr.sense), mode = keep ? 'suppress' : wild ? 'spray' : t >= 1 && x.r >= 3 || t >= 2 ? 'aimed' : 'short', semi = H.maxRof(g) <= 3 && !g.auto;
      let n = Math.min(q, max || 2), k = 0, used = 0; while (n-- > 0 && (g.fresh ? g.mag : g.loaded) - used > 0) { const b = Math.min(H.burst(g, mode, x.r), (g.fresh ? g.mag : g.loaded) - used); used += b; act('fire', { t: x.p.id, burst: b, mode, band: BAND[cl(x.r, 0, 4)], flank: flanks(x.p) }); k++; }
      /* the best shoot and drop back out of sight if they still have movement left */
      if (t >= 3 && mv && R.st.expo === 'partial' && P.k !== 'laststand' && rnd() < .55) { mv = 0; R.after = { expo: 'full' }; }
      const s2 = how === 'cover' ? 'long bursts at ' + who : mode === 'suppress' ? 'hammers ' + who + ' with long bursts' : mode === 'spray' ? 'sprays at ' + who : /sniper|marksman/.test(m.role) || semi ? (k > 1 ? 'takes ' + k + ' aimed shots at ' : 'takes an aimed shot at ') + who : mode === 'aimed' ? pick(['fires short, controlled bursts at ', 'fires controlled bursts at ']) + who : 'fires at ' + who;
      const w2 = t >= 2 && eff(x.p) === 'exposed' && v.length > 1 && how !== 'cover' ? (flanks(x.p) && x.p.expo !== 'exposed' ? '' : who + ' is in the open, so he is the target.') : ''; return fin(lead + s2 + (R.after ? ', then drops back out of sight' : '') + '.', [why || note, w2].filter(Boolean).join(' '));
    }
  }

  /* ---------- infected, zombies and mutants ---------- */
  function beast(W, H, u) {
    const m = u.m, k = String(m.role || ''), st = H.st(m), foe = up(W, H, 'pc'), R = { u, acts: [], st: { stance: 'standing', expo: 'exposed', cover: 'none', spot: '' }, z: u.z, pos: null, side: u.side2 || 'c', why: '' }, fast = /runner|frenzied|chimera|wendigo|stalker/.test(k), sly = /stalker|wendigo/.test(k), S = W.sc; if (!foe.length) return Object.assign(R, { say: nm(u) + ' wanders.' });
    const f = foe.map(p => [p, rng(W, u, p) - (p.shot >= W.round - 1 ? 1 : 0) - (sly && foe.every(z => z === p || Math.abs(rng(W, u, z) - rng(W, u, p)) > 1) ? 1 : 0) + rnd() * .5]).sort((a, b) => a[1] - b[1])[0][0], r = rng(W, u, f);
    if (sly && (st.hp < .5 && !(u.back >= W.round - 2) || r > 0 && u.expo !== 'hidden' && rnd() < .5)) { u.back = W.round; R.st.expo = 'hidden'; const o = free(W, u).filter(p => p.z === R.z).sort(() => rnd() - .5)[0]; R.st.spot = o ? o.name : 'the dark'; if (o) { R.pos = o.id; R.side = o.side; } if (st.hp < .5) R.z = Math.min(S.n - 1, R.z + 1); return Object.assign(R, { say: nm(u) + ' disappears ' + be(R.st.spot) + R.st.spot + ' and you lose sight of it.', why: st.hp < .5 ? 'It is hurt. It will come back.' : 'It waits for one of you to be alone.' }); }
    if (/channeler/.test(k) && r <= 2) { R.z = Math.min(S.n - 1, R.z + 1); return Object.assign(R, { say: nm(u) + ' backs away behind the others.', why: 'It keeps its distance.' }); }
    const dz = f.z - u.z; let on = dz === 0; if (dz) { u.prog = (u.prog || 0) + (fast ? 4 : 1.5); while (u.prog >= S.moves && R.z !== f.z) { u.prog -= S.moves; R.z += Math.sign(dz); } on = R.z === f.z && fast; R.side = f.side2; }
    if (on) { const b = /bloat|carrier/.test(k); u.prog = 0; R.acts.push(b ? { k: 'burst', t: f.id, ask: true } : { k: 'claw', t: f.id }); return Object.assign(R, { say: nm(u) + (b ? ' staggers right up to ' + f.name + ' and is about to burst.' : (dz ? ' leaps at ' : ' tears at ') + f.name + '.'), why: fast ? 'It is fast, and it goes for whoever is alone or loud.' : 'It goes for the closest noise.' }); }
    return Object.assign(R, { say: nm(u) + (fast ? ' runs at ' : ' shuffles toward ') + f.name + '.', why: f.shot >= W.round - 1 ? 'Gunfire draws it in.' : 'It heard or smelled ' + f.name + '.' });
  }
  /* ---------- civilians ---------- */
  function civilian(W, H, u) {
    const foe = up(W, H, 'pc'), R = { u, acts: [], st: { stance: 'standing', expo: 'exposed', cover: 'none', spot: '' }, z: u.z, pos: null, side: u.side2 || 'c' }, g = H.gun(u.m), S = W.sc; if (!foe.length) return Object.assign(R, { say: nm(u) + ' looks around.', why: '' }); const p = foe.sort((a, b) => rng(W, u, a) - rng(W, u, b))[0], r = rng(W, u, p);
    if (g && r <= 1 && rnd() < .35) { R.acts.push({ k: 'fire', t: p.id, burst: 1, mode: 'short', band: BAND[r] }); return Object.assign(R, { say: nm(u) + ' pulls out a hidden ' + g.name + ' and fires at ' + p.name + '.', why: 'Cornered, and armed.' }); }
    const x = rnd(); if (r <= 1 && x < .45) { u.gaveUp = 1; R.acts.push({ k: 'surrender' }); return Object.assign(R, { say: nm(u) + ' puts both hands up and begs.', why: 'You are too close to run from.' }); } if (x < .16) { R.st.stance = 'crouched'; return Object.assign(R, { say: nm(u) + ' freezes.', why: 'Panic.' }); }
    if (u.z >= S.n - 1 && r >= 2 && x < .6) { u.gone = 1; R.acts.push({ k: 'leave' }); return Object.assign(R, { say: nm(u) + ' gets away.', why: '' }); } const o = free(W, u).filter(p => p.z === u.z)[0]; if (x < .55 && o) { R.pos = o.id; R.side = o.side; R.st.expo = 'hidden'; R.st.stance = 'crouched'; R.st.spot = o.name; return Object.assign(R, { say: nm(u) + ' hides ' + be(R.st.spot) + R.st.spot + '.', why: 'Unarmed people do not fight soldiers.' }); }
    R.z = Math.min(S.n - 1, u.z + 1); return Object.assign(R, { say: nm(u) + ' runs away from you.', why: 'Unarmed people do not fight soldiers.' });
  }
  function ready(sq, fac, over) { sq.ai = { doc: docOf(fac, over), civ: fac && (fac.typeset === 'civ' || fac.id === 'civ') || false, type: sq.type, n0: sq.members.length, order: sq.members.map(m => m.id), wins: 0 }; return sq; }
  return { turn, plan, morale, ready, docOf, DOC, SK, BAND, traits, rng, spotted, up, risk, angle, free, inPos };
})(typeof SCENE !== 'undefined' ? SCENE : require('./scene.js'));
if (typeof module !== 'undefined') module.exports = BRAIN;
