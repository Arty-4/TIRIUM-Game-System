/* ===== the Character Sheet skin's mouse pointers, copied from the Dashboard's ws/shell.js ===== */
function pointers(c){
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
  const S=(l,r)=>l.split('|').map(x=>'body.dm'+(x?' '+x:'')).join(',')+r;
  let e=document.getElementById('ptr');if(!e){e=document.createElement('style');e.id='ptr';document.head.append(e)}
  const Z=window.PTR||{s:.75},fit=(t,s)=>t.replace(/cursor:url\([^)]*\) [\d.]+ [\d.]+,[\w-]+(!important)?;/g, '').replace(/ ([12])x(?=[,)])/g, (m, n) => ' ' + (n / s).toFixed(3) + 'x').replace(/x\) ([\d.]+) ([\d.]+),/g, (m, a, b) => 'x) ' + Math.round(a * s) + ' ' + Math.round(b * s) + ',');
  e.textContent=Z.off?'':fit(S('|#c',cur('arrow','default'))+S('button|select|label|summary|input',cur('hand','pointer'))+S('input[type=number]',cur('text','text'))+S('#wrap.pan #c',cur('hold','grabbing',1)),Z.s);
}
