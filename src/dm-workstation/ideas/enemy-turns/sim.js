/* test table: the handbook's rolls, with simplified wounds. The Dashboard uses its real medical system instead */
const SIM = (function (B, SC) {
  'use strict';
  const d20 = () => 1 + Math.floor(Math.random() * 20), d6 = () => 1 + Math.floor(Math.random() * 6), cl = (v, a, b) => Math.max(a, Math.min(b, v)), BD = B.BAND, real = g => g && g.cls !== 'rocket' && g.cls !== 'gl';
  const bnd = g => { const p = String(g.range || 'Close - Far').split(/\s*-\s*/).map(x => BD.indexOf(x)); return [Math.max(0, p[0]), p[1] == null ? p[0] : p[1]]; }, auto = g => /auto/i.test(g.firerate), rof = g => /bolt|pump|single/i.test(g.firerate) ? 1 : +(/(\d+)/.exec(g.firerate) || [])[1] || (/semi/i.test(g.firerate) ? 3 : 6);
  const roll = s => { let t = 0; String(s || '1d6').replace(/(\d+)d(\d+)/g, (_, n, k) => { for (let i = 0; i < +n; i++) t += 1 + Math.floor(Math.random() * k); }); const m = /[+-]\d+$/.exec(s); return Math.max(1, t + (m ? +m[0] : 0)); };
  const kind = n => /smoke/i.test(n) ? 'smoke' : /flash|stun/i.test(n) ? 'flash' : /CS|gas/i.test(n) ? 'gas' : /sting/i.test(n) ? 'sting' : 'frag', LOC = () => { const l = d20(); return l <= 8 ? 'chest' : l <= 14 ? 'stomach' : l <= 16 ? 'left arm' : l <= 18 ? 'right arm' : l === 19 ? 'left leg' : 'right leg'; };
  const H = {
    st: m => m.S || (m.S = { hp: 1, v: (m.vit = Math.round((m.vit || 10) * 1.9)), dead: false, out: false, bleed: false, crit: false }), gun: m => { const g = [m.pri, m.sec].filter(real), x = g.find(y => y.loaded > 0) || g.find(y => y.spare > 0); return x ? Object.assign(x, { mag: x.magMax, auto: auto(x) }) : null; }, band: bnd, maxRof: rof,
    burst: (g, mode, r) => { const n = rof(g); return !auto(g) ? Math.min(n, r >= 3 ? 1 : 2) : mode === 'suppress' || mode === 'spray' ? n : mode === 'aimed' ? Math.min(n, r >= 3 ? 2 : 3) : Math.min(n, 3); },
    nades: m => (m.nades || []).filter(n => n.n > 0).map(n => ({ name: n.name, kind: kind(n.name) })), rocket: m => m.sling && m.sling.loaded > 0 && m.sling.cls === 'rocket' ? { name: m.sling.name, slot: 'sling' } : null, isVehicle: () => false, canAid: m => (m.aid == null ? (m.aid = m.med ? 8 : 1 + (B.SK.indexOf(m.skill) > 1 ? 1 : 0)) : m.aid) > 0
  };
  const EVS = { standing: 0, crouched: 2, prone: 4 }, ATS = { standing: 0, crouched: 1, prone: 2 }, EVE = { concealed: 2, hidden: 4 }, PEN = { light: 4, cover: 16, hard: 26 };
  const eva = (u, flank) => (u.m.evasion || 12) + EVS[u.stance || 'standing'] + (flank ? 0 : EVE[u.expo] || 0), covOf = (u, flank) => { const e = u.expo; if (!flank) return e; return e === 'full' ? 'partial' : e === 'partial' ? 'exposed' : e; };
  /* one burst, straight from the handbook: d20 + attack + stance - range dice - recoil against Evasion, then the cover check */
  function fire(W, u, t, a) {
    const g = H.gun(u.m); if (!g || g.loaded <= 0) return null; const n = Math.min(a.burst, g.loaded), r = BD.indexOf(a.band), [lo, hi] = bnd(g), off = r < lo ? lo - r : r > hi ? r - hi : 0, ev = eva(t, a.flank), ex = covOf(t, a.flank), hits = []; let stop = 0; g.loaded -= n; u.fired = u.shot = W.round;
    for (let i = 0; i < n; i++) { const d = d20(); let s = d + (u.m.atk || 0) + ATS[u.stance || 'standing'] - Math.round(i * (g.cls === 'lmg' ? .8 : 1.3)) - (a.blind ? 6 : 0); for (let k = 0; k < off; k++) s -= d6(); if (d === 1 || d !== 20 && s < ev) continue; let dm = roll(g.damage); if (d === 20) dm *= 2; else if ((ex === 'full' || ex === 'partial' && d6() <= 3) && PEN[t.cover]) { if (d20() + 1 < PEN[t.cover]) { stop++; continue; } dm = Math.max(1, Math.floor(dm / 2)); } hits.push([dm, LOC()]); }
    t.supp = Math.min(12, (t.supp || 0) + n * .45 * (a.mode === 'suppress' ? 1.2 : 1)); W.units.forEach(x => { if (x !== t && x.side === t.side && Math.random() < .3) x.supp = Math.min(12, (x.supp || 0) + n * .15); }); hits.forEach(h => hurt(W, t, h[0], u)); return { n, hits, stop, ev, ex };
  }
  function hurt(W, t, dmg, by) { const s = H.st(t.m); if (s.dead) return; const arm = t.m.arm || 6, pen = Math.random() < cl(.5 * Math.pow(dmg / arm, 1.4), .02, .95), d = pen ? Math.max(1, dmg * .6) : dmg * .22; s.v -= d; if (pen && Math.random() < .7) s.bleed = true; s.hp = cl(s.v / (t.m.vit || 10), 0, 1); s.crit = s.hp < .3; if (s.v <= 0) { if (s.out || t.m.infected || Math.random() < .35) { s.dead = true; s.out = false; } else s.out = true; if (by && by.sq) by.sq.ai.wins += .5; } }
  function make(place, foeSq, fac, pcs, dist) {
    const W = { sc: SC.roll(place, dist), round: 1, units: [], at: -1 }, A = B.ready(JSON.parse(JSON.stringify(foeSq)), fac); W.A = A; W.pcs = pcs.map(p => Object.assign({ side: 'pc', stance: 'standing', expo: 'exposed', cover: 'none', supp: 0, z: 0, side2: 'c', pos: null }, p));
    A.members.forEach((m, i) => { const u = { id: m.id, side: 'a', sq: A, m, stance: 'standing', expo: 'exposed', cover: 'none', supp: 0, z: W.sc.n - 1, side2: ['c', 'l', 'r'][i % 3], pos: null }; W.units.push(u); }); W.units.push(...W.pcs); W.order = W.units.map(u => [u, d20() + Math.random()]).sort((a, b) => b[1] - a[1]).map(z => z[0]); return W;
  }
  function apply(W, r, yes) {
    const u = r.u, out = []; if (r.st) { u.stance = r.st.stance; u.expo = r.st.expo; u.cover = r.st.cover; u.spot = r.st.spot; } if (r.z != null) { u.z = r.z; u.pos = r.pos; u.side2 = r.side; } u.same = r.acts.some(a => a.k === 'fire') ? (u.same || 0) + 1 : u.same;
    r.acts.forEach(a => { if (a.ask && !yes) return; const t = W.units.find(x => x.id === a.t), m = u.m;
      if (a.k === 'fire' && t) { const f = fire(W, u, t, a); if (f) out.push(Object.assign(f, { k: 'fire', t })); }
      if (a.k === 'reload') { const g = [m.pri, m.sec].filter(real).find(x => x.spare > 0 && x.loaded < x.magMax); if (g) { g.spare--; g.loaded = g.magMax; } }
      if (a.k === 'aid' && t) { m.aid--; const s = H.st(t.m); if (s.bleed) s.bleed = false; else if (s.out) { s.care = (s.care || 0) + 1; if (s.care >= 2) { s.out = false; s.v = 2; s.hp = .2; s.crit = true; } } else { s.v = Math.min(t.m.vit, s.v + 2); s.hp = s.v / t.m.vit; s.crit = s.hp < .3; } }
      if (a.k === 'nade') { const g = (m.nades || []).find(x => x.name === a.g && x.n > 0); if (g) g.n--; if (a.kind === 'frag' && t) { const full = roll('2d6'), h = t.expo === 'full' ? Math.floor(full / 2) : full; hurt(W, t, h, u); out.push({ k: 'boom', t, dmg: h }); } else if (a.kind === 'flash' && t) out.push({ k: 'flash', t }); }
      if (a.k === 'rocket' && t) { m.sling.loaded = 0; const h = roll('4d6'); hurt(W, t, h, u); out.push({ k: 'boom', t, dmg: h }); }
      if (a.k === 'claw' && t) { const s = d20() + (m.atk || 0), ok = s >= eva(t); const h = ok ? roll(m.claw) : 0; if (ok) hurt(W, t, h, u); out.push({ k: 'claw', t, dmg: h }); }
      if (a.k === 'burst' && t) { const h = roll('2d6'); hurt(W, t, h, u); H.st(m).dead = true; out.push({ k: 'boom', t, dmg: h }); } }); if (r.after) u.expo = r.after.expo; return out;
  }
  /* a player's shot at an enemy, by the same rules: this is where the enemy's stance and cover count */
  function pcShoot(W, p, t) { const g = H.gun(p.m); if (!g) return null; if (g.loaded <= 0) { g.loaded = g.magMax; return { reload: 1 }; } const r = B.rng(W, t, p); return fire(W, p, t, { flank: B.angle(W, p, t), burst: H.burst(g, 'short', r), band: BD[r], mode: 'short' }); }
  function next(W) { let g = 0, u; do { W.at++; if (W.at >= W.order.length) { W.at = 0; W.round++; W.units.forEach(x => { const s = H.st(x.m); if (s.bleed && !s.dead) { s.v -= .7; s.hp = cl(s.v / x.m.vit, 0, 1); s.crit = s.hp < .3; if (s.v <= 0) s.out = true; if (s.v < -5) { s.dead = true; s.out = false; } } }); } u = W.order[W.at]; } while (g++ < 60 && (u.gone || H.st(u.m).dead || H.st(u.m).out)); return u; }
  /* a player takes a position, if there is room */
  function take(W, p, id, down) { const q = SC.at(W.sc, id); if (!q) { p.pos = null; p.expo = 'exposed'; p.cover = 'none'; return true; } if (!B.free(W, p).includes(q)) return false; p.pos = q.id; p.z = q.z; p.side2 = q.side; p.cover = q.mat; p.expo = q.con ? 'concealed' : down && q.full ? 'full' : 'partial'; p.spot = q.name; return true; }
  const left = (W, s) => B.up(W, H, s).length;
  return { H, make, apply, fire, pcShoot, next, left, eva, hurt, take };
})(typeof BRAIN !== 'undefined' ? BRAIN : require('./brain.js'), typeof SCENE !== 'undefined' ? SCENE : require('./scene.js'));
if (typeof module !== 'undefined') module.exports = SIM;
