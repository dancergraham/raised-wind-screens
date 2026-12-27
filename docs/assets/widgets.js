(() => {
const $ = id => document.getElementById(id), C = window.RWS_CASES, E = window.RWS_FOIL_EST, F = window.RWS_FIELDS;
const by = Object.fromEntries(C.map(c => [c.case, c]));
const pc = v => { const n = Math.round(100*v); return n === 0 ? '0%' : (n > 0 ? '+' : '−')+Math.abs(n)+'%'; };
const wind = v => { const n = Math.round(100*v); return n === 0 ? 'no change' : Math.abs(n)+'% '+(n > 0 ? 'windier' : 'calmer'); };
const COL = {foil: 'var(--foil)', 'raised porous screen': 'var(--scr)', 'ground fence': 'var(--gnd)'};
const mark = (k, x, y, hollow) => { const a = `fill="${hollow ? 'var(--bg)' : COL[k]}" stroke="${hollow ? COL[k] : 'var(--bg)'}" stroke-width="2"`;
  return k === 'foil' ? `<circle cx="${x}" cy="${y}" r="7" ${a}/>` : k === 'ground fence' ? `<path d="M${x} ${y-9}l9 16h-18z" ${a}/>` : `<rect x="${x-7}" y="${y-7}" width="14" height="14" ${a}/>`; };
const key = (el, items) => { el.innerHTML = items.map(([n, k, h]) => `<span><svg width="20" height="20" aria-hidden="true">${mark(k, 10, 11, h)}</svg>${n}</span>`).join(''); };
function tipper(box) { const t = document.createElement('div'); t.className = 'tip'; t.hidden = true; box.append(t);
  return {show(x, y, h) { t.innerHTML = h; t.hidden = false; const w = box.clientWidth; t.style.left = Math.max(0, Math.min(x+12, w-t.offsetWidth))+'px'; t.style.top = (y-t.offsetHeight-12 < 0 ? y+14 : y-t.offsetHeight-12)+'px'; }, hide() { t.hidden = true; }}; }
const watch = (el, f) => { let w = 0; new ResizeObserver(() => { if (el.clientWidth !== w) { w = el.clientWidth; f(); } }).observe(el); };

// 1. flow fields
const NAMES = {'ground_h2_k2.4': 'Porous fence on the ground, 2 m', 'ground_h1_k2.4': 'Porous fence on the ground, 1 m', 'screen_h2_k2.4': 'Porous screen, 2 m, raised 2.2 m', 'screen_h1_k2.4': 'Porous screen, 1 m, raised 2.2 m', 'scr_g3.7_h2_k2.4': 'Porous screen, 2 m, raised 3.7 m', 'scr_g5.5_h1_k2.4': 'Porous screen, 1 m, raised 5.5 m', 'foil_c2_a-15': 'Foil, 2 m, tilted 15° down', 'rev_g2.2_c2_a-15': 'The same foil when the wind reverses', 'prof_4412_c2_a+0': 'NACA 4412, 2 m, level', 'prof_arc1208_c2_a+0': 'Arched foil, 2 m, level', 'foil_g3.7_c2_a-15': 'Foil, 2 m, 15° down, raised 3.7 m', 'foil_c2_a+60': 'Foil, 2 m, tilted 60° up', 'foil_c1_a+90': 'Foil, 1 m, upright'};
const STOPS = [[0, 12, 44, 130], [.5, 88, 134, 226], [1, 238, 236, 233], [1.35, 240, 140, 80], [2, 150, 40, 0]];
const ramp = v => { let i = 1; while (i < STOPS.length-1 && v > STOPS[i][0]) i++; const a = STOPS[i-1], b = STOPS[i], t = Math.max(0, Math.min(1, (v-a[0])/(b[0]-a[0]))); return [1, 2, 3].map(j => a[j]+t*(b[j]-a[j])); };
$('ramp').style.setProperty('--g', STOPS.map(s => `rgb(${s.slice(1)}) ${s[0]*50}%`).join(','));
const dec = {}; const field = n => dec[n] ||= Uint8Array.from(atob(F.fields[n].v), c => c.charCodeAt(0));
const X1 = F.x0+(F.nx-1)*F.dx, Y1 = F.y0+(F.ny-1)*F.dy;
[0, 1].forEach(i => { const s = $('f'+i); s.innerHTML = Object.entries(NAMES).map(([k, v]) => `<option value="${k}">${v}</option>`).join(''); s.value = ['ground_h2_k2.4', 'screen_h2_k2.4'][i];
  const d = document.createElement('div'); d.className = 'field'; d.innerHTML = '<h3></h3><div class="plot"><canvas role="img"></canvas></div><p class="fieldnums"></p>'; $('fields').append(d);
  const cv = d.querySelector('canvas'), box = d.querySelector('.plot'), tip = tipper(box), src = document.createElement('canvas'); src.width = F.nx; src.height = F.ny;
  const draw = () => { const n = s.value, f = field(n), o = F.fields[n], g = src.getContext('2d'), im = g.createImageData(F.nx, F.ny);
    for (let y = 0; y < F.ny; y++) for (let x = 0; x < F.nx; x++) { const v = f[y*F.nx+x], q = 4*((F.ny-1-y)*F.nx+x), c = ramp(v === 255 ? 1 : v/125); im.data[q] = c[0]; im.data[q+1] = c[1]; im.data[q+2] = c[2]; im.data[q+3] = 255; } g.putImageData(im, 0, 0);
    const w = box.clientWidth, sc = w/(X1-F.x0), h = Math.round(2*sc*Y1), r = devicePixelRatio || 1; cv.width = w*r; cv.height = (h+22)*r; cv.style.height = h+22+'px'; const k = cv.getContext('2d'); k.scale(r, r); k.imageSmoothingEnabled = true; k.imageSmoothingQuality = 'high';
    const X = x => (x-F.x0)*sc, Y = y => h-2*sc*y, ink = getComputedStyle(document.body); k.drawImage(src, 0, 0, w, h); k.strokeStyle = k.fillStyle = '#1c120c'; k.lineWidth = 1; k.setLineDash([5, 5]); k.beginPath(); k.moveTo(0, Y(2)); k.lineTo(w, Y(2)); k.stroke(); k.setLineDash([]);
    k.beginPath(); if (o.shape) o.shape.forEach((p, j) => j ? k.lineTo(X(p[0]), Y(p[1])) : k.moveTo(X(p[0]), Y(p[1]))); else if (o.screen) k.rect(X(0)-Math.max(2, .1*sc), Y(o.screen[1]), Math.max(4, .2*sc), Y(o.screen[0])-Y(o.screen[1])); k.fill(); k.fillRect(0, h-2, w, 2);
    k.fillStyle = ink.color; k.font = '14px '+ink.fontFamily; for (const x of [0, 10, 20, 30]) { k.textAlign = 'center'; k.fillText(x ? x+' m' : '0', X(x), h+17); }
    const c = by['rng_'+n+'_L0']; d.querySelector('h3').textContent = NAMES[n]; const p = (c.speedup_under === undefined ? '' : `Passage: ${wind(c.speedup_under)}. `)+`10 m behind: ${wind(-c.shelter_10m)}. 30 m behind: ${wind(-c.shelter_30m)}.`; d.querySelector('p').textContent = p; cv.setAttribute('aria-label', NAMES[n]+'. '+p); };
  s.addEventListener('change', draw); watch(box, draw);
  const read = e => { const b = cv.getBoundingClientRect(), sc = b.width/(X1-F.x0), h = Math.round(2*sc*Y1), px = e.clientX-b.left, py = e.clientY-b.top, x = F.x0+px/sc, y = (h-py)/(2*sc), i2 = Math.round((x-F.x0)/F.dx), j = Math.round((y-F.y0)/F.dy); if (y < 0 || i2 < 0 || i2 >= F.nx) return tip.hide(); const v = field(s.value)[Math.max(0, Math.min(F.ny-1, j))*F.nx+i2]; tip.show(px, py, `${v === 255 ? 'Inside the foil' : wind(v/125-1)}<br>${x < 0 ? Math.abs(x).toFixed(1)+' m in front' : x.toFixed(1)+' m behind'}, ${y.toFixed(1)} m up`); }; cv.onpointermove = cv.onpointerdown = read; cv.onpointerleave = e => { if (e.pointerType === 'mouse') tip.hide(); }; });
const PRE = [['Ground fence or raised screen', 'ground_h2_k2.4', 'screen_h2_k2.4'], ['Raised screen or foil', 'screen_h2_k2.4', 'foil_c2_a-15'], ['Foil, then wind reversed', 'foil_c2_a-15', 'rev_g2.2_c2_a-15'], ['More headroom', 'screen_h2_k2.4', 'scr_g3.7_h2_k2.4']];
$('pre').innerHTML = PRE.map(p => `<button type="button">${p[0]}</button>`).join('');
const press = () => [...$('pre').children].forEach((b, i) => b.setAttribute('aria-pressed', $('f0').value === PRE[i][1] && $('f1').value === PRE[i][2]));
[...$('pre').children].forEach((b, i) => { b.onclick = () => [0, 1].forEach(j => { $('f'+j).value = PRE[i][j+1]; $('f'+j).dispatchEvent(new Event('change')); }); });
['f0', 'f1'].forEach(i => $(i).addEventListener('change', press)); press();

// shared scatter drawing
function plot(box, tip, pts, o) { const w = box.clientWidth, h = Math.min(460, Math.max(330, w*.46)), m = {l: 54, r: 18, t: 34, b: 50}; let [lo, hi] = o.y; const X = o.X(w, m), Y = v => h-m.b-(v-lo)/(hi-lo)*(h-m.t-m.b); let s = '';
  const st = hi-lo > .9 ? .2 : hi-lo > .35 ? .1 : .05; s += `<text x="${m.l}" y="14">${hi > .001 ? '↑ windier' : ''}${lo < -.001 ? (hi > .001 ? '   ' : '')+'↓ calmer' : ''}</text>`; for (let v = Math.ceil(lo/st-.01)*st; v <= hi+.001; v += st) s += `<line x1="${m.l}" x2="${w-m.r}" y1="${Y(v)}" y2="${Y(v)}" stroke="${Math.abs(v) < .01 ? 'var(--ink)' : 'var(--line)'}"/><text x="${m.l-8}" y="${Y(v)+5}" text-anchor="end">${pc(v)}</text>`;
  s += o.ticks.map(([v, l]) => `<text x="${X(v)}" y="${h-28}" text-anchor="middle">${l}</text>`).join('')+`<text x="${m.l}" y="${h-6}">${o.xl}</text>`;
  s += pts.map((p, i) => `<g data-i="${i}" tabindex="0" role="img" aria-label="${p.tip.replace(/<[^>]+>/g, ', ')}">${mark(p.k, X(p.x)+(p.dx || 0), Y(p.y), p.h)}${p.lab ? `<text x="${X(p.x)+(p.dx || 0)-13}" y="${Y(p.y)+5}" text-anchor="end" fill="var(--ink)">${p.lab}</text>` : ''}</g>`).join('');
  box.querySelector('svg')?.remove(); box.insertAdjacentHTML('afterbegin', `<svg height="${h}" font-size="14" fill="var(--soft)">${s}</svg>`); const sv = box.querySelector('svg'), P = pts.map(p => [X(p.x)+(p.dx || 0), Y(p.y)]);
  sv.onpointermove = sv.onpointerdown = e => { const b = sv.getBoundingClientRect(), x = e.clientX-b.left, y = e.clientY-b.top; let k = -1, d = 26; P.forEach((q, i) => { const r = Math.hypot(q[0]-x, q[1]-y); if (r < d) { d = r; k = i; } }); k < 0 ? tip.hide() : tip.show(...P[k], pts[k].tip); }; sv.onpointerleave = e => { if (e.pointerType === 'mouse') tip.hide(); }; sv.addEventListener('focusin', e => { const i = e.target.dataset.i; if (i) tip.show(...P[i], pts[i].tip); }); sv.addEventListener('focusout', tip.hide); }

// 2. length
const LS = [5, 10, 20, 40, 'endless'], SER = [['Porous, 2 m, raised 2.2 m', 'raised porous screen', 'raised_g2.2_h2'], ['Porous, 2 m, raised 3.7 m', 'raised porous screen', 'raised_g3.7_h2', 1], ['Porous fence on the ground, 2 m', 'ground fence', 'ground_h2'], ['Foil, 2 m, 15° down', 'foil', null]];
key($('lkey'), [...SER.map(s => [s[0], s[1], s[3]]), ['Foil, estimated', 'foil', 1]]); const lt = tipper($('len'));
function len() { lt.hide(); const wh = $('lx').value, pos = $('lp').value, pts = []; $('lp').disabled = wh === 'under';
  SER.forEach(([n, k, b, hol], si) => LS.forEach((L, i) => { let v; const end = L === 'endless';
    if (b) { const c = by[end ? `lid120_${b}_inf` : `${b}_s${L}`]; if (!c) return; if (wh === 'under') v = c.speedup_under; else { const p = c.p[end ? 'endless' : pos].find(q => q[0] === +wh); v = p && -p[1]; } }
    else { const r = E.find(r => r.length_m === L && r.position === (end ? 'endless' : pos) && r.distance_m === (wh === 'under' ? 10 : +wh)); v = r && (wh === 'under' ? r.speedup_under : -r.shelter); }
    if (v !== undefined) pts.push({x: i, y: v, k, h: b ? hol : !end, lab: si === 0 && $('len').clientWidth > 640 && pc(v), dx: (si-1.5)*13, tip: `${n}<br>${end ? 'Endless' : L+' m long'}${b || end ? '' : ' (estimate)'}: ${wind(v)}`}); }));
  const ys = pts.map(p => p.y); plot($('len'), lt, pts, {y: [Math.min(-.1, Math.floor(Math.min(...ys)*10)/10), Math.max(.1, Math.ceil(Math.max(...ys)*10)/10)], X: (w, m) => i => m.l+(i+.5)/5*(w-m.l-m.r), ticks: LS.map((L, i) => [i, L === 'endless' ? L : L+' m']), xl: 'Length of the screen'}); }
$('lx').onchange = $('lp').onchange = len; watch($('len'), len);

// 3. explorer: one comparable set, 2D unsteady, RNG, coarse mesh
const MAIN = C.filter(c => c.dimension === '2D unsteady' && c.turbulence.startsWith('RNG') && c.mesh === 'coarse' && COL[c.family]);
const sec = c => c.section === undefined ? '' : c.section.startsWith('arc') ? (c.section === 'arc0004' ? 'Flat plate' : `Arch, ${+c.section.slice(3, 5)}% rise`) : 'NACA '+c.section;
const nm = c => c.family === 'foil' ? `${sec(c)}, ${c.size_m} m, ${c.tilt_deg ? Math.abs(c.tilt_deg)+'° '+(c.tilt_deg < 0 ? 'down' : 'up') : 'level'}${c.reversed_wind ? ', wind reversed' : ''}` : `${c.family === 'ground fence' ? 'Ground fence' : 'Porous screen'}, ${c.size_m} m tall${c.resistance_kr === 2.4 ? '' : `, resistance ${c.resistance_kr}`}`;
const val = (c, k) => c[k] === undefined ? undefined : k.startsWith('shelter') ? -c[k] : c[k];
key($('ekey'), [['Raised foil', 'foil'], ['Raised porous screen', 'raised porous screen'], ['Porous fence on the ground', 'ground fence']]); const et = tipper($('exp'));
$('eh').insertAdjacentHTML('beforeend', [...new Set(MAIN.filter(c => c.family !== 'ground fence').map(c => c.headroom_m))].sort((a, b) => a-b).map(h => `<option>${h}</option>`).join('')); [...$('eh').options].slice(1).forEach(o => { o.value = o.textContent; o.textContent += ' m'; });
function explore() { et.hide(); const kx = $('ex').value, ky = $('ey').value, L = MAIN.filter(c => (!$('ef').value || c.family === $('ef').value) && (!$('eh').value || c.family === 'ground fence' || c.headroom_m === +$('eh').value)), Q = L.filter(c => val(c, kx) !== undefined && val(c, ky) !== undefined);
  const pts = Q.map(c => ({x: val(c, kx), y: val(c, ky), k: c.family, tip: `${nm(c)}${c.headroom_m ? `, ${c.headroom_m} m headroom` : ''}<br>10 m behind: ${wind(-c.shelter_10m)}${c.speedup_under === undefined ? '' : `<br>Passage: ${wind(c.speedup_under)}`}<br>Drag ${Math.round(c.drag_N_per_m)} N/m, moment ${Math.round(c.moment_Nm_per_m)} Nm/m`}));
  const all = Q.map(c => val(c, kx)).filter(v => v !== undefined), pctx = kx === 'speedup_under', a = pctx ? Math.min(-.05, ...all) : Math.min(0, ...all), b = Math.max(...all)*1.04, st = pctx ? .1 : [10, 20, 50, 100, 200, 500].find(q => b/q < ($('exp').clientWidth < 600 ? 5 : 10)) || 1000, ticks = []; for (let v = Math.ceil(a/st-.01)*st; v <= b; v += st) ticks.push([v, pctx ? pc(v) : Math.round(v)]);
  const ys = Q.map(c => val(c, ky)); plot($('exp'), et, pts, {y: [Math.min(0, Math.floor(Math.min(...ys)*20)/20), Math.max(0, Math.ceil(Math.max(...ys)*20)/20)], X: (w, m) => v => m.l+12+(v-a)/(b-a)*(w-m.l-m.r-12), ticks, xl: {moment_Nm_per_m: 'Overturning moment, Nm per metre', drag_N_per_m: 'Drag, N per metre', speedup_under: 'Change in wind in the passage'}[kx]});
  $('etab').innerHTML = `<table><thead><tr><th>Design</th><th>Headroom</th><th>Passage</th><th>10 m behind</th><th>30 m behind</th><th>Drag, N/m</th><th>Moment, Nm/m</th></tr></thead><tbody>${L.slice().sort((p, q) => q.shelter_10m-p.shelter_10m).map(c => `<tr><td>${nm(c)}</td><td>${c.headroom_m ? c.headroom_m+' m' : 'none'}</td><td>${c.speedup_under === undefined ? 'blocked' : pc(c.speedup_under)}</td><td>${pc(-c.shelter_10m)}</td><td>${pc(-c.shelter_30m)}</td><td>${Math.round(c.drag_N_per_m)}</td><td>${String(Math.round(c.moment_Nm_per_m)).replace('-', '−')}</td></tr>`).join('')}</tbody></table>`; }
['ex', 'ey', 'ef', 'eh'].forEach(i => $(i).onchange = explore); watch($('exp'), explore);
})();
