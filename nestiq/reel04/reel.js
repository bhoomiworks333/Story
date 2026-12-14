// NestIQ reel 04. Every frame is a pure function of t (seconds): renderAt(t).
// Visual system copied from reel 03: blueprint grid, black line art, stamp labels, word-by-word Roman captions.
const INK = '#0b1220', ORANGE = '#f05a28', GREEN = '#12b886', BLUE = '#2563eb', RED = '#e03131', YEL = '#f5b70a';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const p = (t, a, b) => clamp((t - a) / (b - a));
const eo = x => 1 - Math.pow(1 - x, 3);
const eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const back = x => { const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const lerp = (a, b, x) => a + (b - a) * x;

// ---------- timing ----------
const T = {}; TIMING.lines.forEach((l, i) => { T[l.id] = { ...l, i }; });
const DUR = TIMING.duration;
// word start times inside each line, weighted by word length
const WORDS = LINES.map((ln, i) => {
  const { start, end } = TIMING.lines[i];
  const w = ln.cap.map(c => c[0].replace(/\.+$/, '').length + 2);
  const tot = w.reduce((a, b) => a + b, 0);
  let acc = 0;
  return ln.cap.map((c, j) => { const s = start + (end - start) * acc / tot; acc += w[j]; return { txt: c[0], k: c[1] || '', t: s }; });
});
// time of the first word in line `id` whose text starts with `w`
function W(id, w) { const ws = WORDS[T[id].i]; const x = ws.find(o => o.txt.toUpperCase().startsWith(w.toUpperCase())); return x ? x.t : T[id].start; }

// scenes: [name, start]
const SCENES = [
  ['hook', 0], ['cost', T.cost.start - .12], ['turn', T.turn.start - .12], ['offcut', T.offcut.start - .12],
  ['ai', T.ai.start - .12], ['plates', W('proof', 'AAKHRI') - .25], ['outcome', T.outcome.start - .12], ['cta', T.cta.start - .12],
];
function sceneAt(t) { let s = SCENES[0], n = null; for (let i = 0; i < SCENES.length; i++) if (t >= SCENES[i][1]) { s = SCENES[i]; n = SCENES[i + 1]; } return { name: s[0], t0: s[1], t1: n ? n[1] : DUR }; }

// ---------- sound events (read by audio.py) ----------
const SFX = [];
function sfx(type, t) { SFX.push({ type, t: +t.toFixed(3) }); }

// ---------- primitives ----------
function stamp(t, at, html, { x, y, rot = 0, size = 120, color = INK, fill = 'transparent', txt, bw = 8, pad = '18px 30px', shadow = false, id }) {
  if (t < at) return '';
  const k = p(t, at, at + .16), s = lerp(1.45, 1, eo(k)), o = clamp(k * 3);
  return `<div class="stamp" style="left:${x}px;top:${y}px;font-size:${size}px;color:${txt || color};background:${fill};border:${bw}px solid ${color};padding:${pad};
    transform:rotate(${rot}deg) scale(${s});opacity:${o};${shadow ? `box-shadow:10px 10px 0 ${INK};` : ''}">${html}</div>`;
}
function numStamp(t, at, n, label, color, x = 70, y = 120) {
  if (t < at) return '';
  const k = p(t, at, at + .2), dx = lerp(-60, 0, eo(k));
  return `<div class="abs num" style="left:${x + dx}px;top:${y}px;opacity:${clamp(k * 3)}"><b>${n}</b><i style="background:${color}">${label}</i></div>`;
}
function monoHead(t, at, text, y, { size = 64, color = '#4b5563', type = true } = {}) {
  if (t < at) return '';
  const n = type ? Math.floor(clamp((t - at) / .028, 0, text.length)) : text.length;
  return `<div class="abs mono" style="left:0;right:0;top:${y}px;text-align:center;font-size:${size}px;font-weight:500;color:${color};letter-spacing:2px">${text.slice(0, n)}</div>`;
}
function svg(inner, extra = '') { return `<svg class="abs" style="left:0;top:0;${extra}" width="1080" height="1920" viewBox="0 0 1080 1920">${inner}</svg>`; }

function machine(t, { dy = 0, beam = false, beamT = 0, sheetIn = null, light = GREEN } = {}) {
  let s = `<g transform="translate(0,${dy})" stroke="${INK}" stroke-linecap="round" fill="none">
    <rect x="157" y="792" width="765" height="53" fill="${INK}"/>
    <line x1="195" y1="845" x2="195" y2="1128" stroke-width="7"/><line x1="885" y1="845" x2="885" y2="1128" stroke-width="7"/>
    <circle cx="850" cy="887" r="24" fill="${light}" stroke-width="5"/>
    <polygon points="172,1128 908,1128 955,1266 125,1266" stroke-width="7" fill="#fbfcfd"/>
    <line x1="125" y1="1266" x2="125" y2="1360" stroke-width="7"/><line x1="955" y1="1266" x2="955" y2="1360" stroke-width="7"/>
    <line x1="193" y1="1358" x2="887" y2="1358" stroke-width="7"/>`;
  const sx = sheetIn === null ? 0 : lerp(-1000, 0, eo(sheetIn));
  s += `<polygon transform="translate(${sx},0)" points="240,1152 840,1152 873,1244 206,1244" stroke="#6b7280" stroke-width="4" fill="${sheetIn === null ? 'none' : '#e3e9ef'}"/>`;
  s += `<path d="M472,845 L567,845 L567,955 L540,1015 L500,1015 L472,955 Z" fill="#fff" stroke-width="6"/>`;
  if (beam) {
    const a = beamT * 2.2;
    const cx = 520 + 110 * Math.cos(a) * .9, cy = 1198 + 28 * Math.sin(a);
    s += `<line x1="520" y1="1015" x2="${cx}" y2="${cy}" stroke="${ORANGE}" stroke-width="5"/>`;
    // cut path drawn so far
    const n = 40, pts = [];
    for (let i = 0; i <= n; i++) { const b = a * i / n; pts.push(`${520 + 110 * Math.cos(b) * .9},${1198 + 28 * Math.sin(b)}`); }
    s += `<polyline points="${pts.join(' ')}" stroke="${ORANGE}" stroke-width="6" fill="none"/>`;
    for (let i = 0; i < 6; i++) {
      const ang = -Math.PI * (.15 + .7 * ((i * 0.37 + beamT * 7.3) % 1)), L = 40 + 30 * ((i * .61 + beamT * 5.1) % 1);
      s += `<line x1="${cx}" y1="${cy}" x2="${cx + L * Math.cos(ang)}" y2="${cy + L * Math.sin(ang)}" stroke="${i % 2 ? YEL : ORANGE}" stroke-width="5"/>`;
    }
  }
  return s + '</g>';
}
function logo(x, y, sc = 1, k = 1) {
  // black L with a green rounded square (vector redraw of the NestIQ mark as seen in reel 03)
  return `<g transform="translate(${x},${y}) scale(${sc * lerp(.6, 1, back(k))})" opacity="${clamp(k * 2)}">
    <path d="M-100,-100 h70 v130 h130 v70 h-188 a12,12 0 0 1 -12,-12 Z" fill="${INK}"/>
    <rect x="-8" y="-100" width="108" height="108" rx="16" fill="${GREEN}" stroke="${INK}" stroke-width="7"/></g>`;
}

// ---------- scenes ----------
const RACK_ITEMS = [
  // offcut skeletons on the rack shelves
  { d: 'M190,770 h300 v110 h-170 v-55 h-130 Z', shelf: 0 },
  { d: 'M190,1010 h400 v170 h-400 Z M240,1040 v60 h90 v-60 Z M380,1050 v80 h140 v-80 Z', shelf: 1 },
  { d: 'M200,1275 h360 v55 h-360 Z', shelf: 2 },
  { d: 'M470,780 h140 v100 h-140 Z', shelf: 0 },
];
function sceneHook(t) {
  let h = '';
  const k0 = T.hook.start;
  // rack
  let s = `<g stroke="${INK}" stroke-width="7" stroke-linecap="round" fill="none">
    <line x1="160" y1="720" x2="160" y2="1380"/><line x1="660" y1="720" x2="660" y2="1380"/>
    <line x1="140" y1="885" x2="680" y2="885"/><line x1="140" y1="1185" x2="680" y2="1185"/><line x1="140" y1="1335" x2="680" y2="1335"/></g>`;
  const scrapT = W('truth', 'SCRAP');
  RACK_ITEMS.forEach((it, i) => {
    const at = .05 + i * .12, k = p(t, at, at + .3);
    let tx = 0, ty = lerp(-60, 0, eo(k)), rot = 0, op = clamp(k * 3);
    if (i === 1 && t > scrapT - .1) {          // the big skeleton slides off and drops in the scrap bin
      const m = p(t, scrapT - .1, scrapT + .55);
      tx = lerp(0, 460, eio(clamp(m * 1.6))); ty = m < .6 ? 0 : 280 * Math.pow((m - .6) / .4, 2); rot = lerp(0, 24, clamp((m - .4) / .6));
      op = m > .97 ? 0 : 1;
    }
    s += `<path d="${it.d}" fill="#e6ebf0" fill-rule="evenodd" stroke="${INK}" stroke-width="5" opacity="${op}"
      transform="translate(${tx},${ty}) rotate(${rot},390,1095)"/>`;
  });
  // scrap bin
  const binT = W('truth', 'Ya');
  if (t > binT) {
    const k = p(t, binT, binT + .25), bx = lerp(1100, 0, eo(k));
    const fill = t > scrapT + .5 ? 1 : 0;
    s += `<g transform="translate(${bx},0)"><polygon points="720,1180 960,1180 935,1380 745,1380" fill="${fill ? '#ffe3e3' : '#fff'}" stroke="${INK}" stroke-width="7"/>
      ${fill ? `<path d="M745,1180 l30,-30 l40,25 l35,-40 l45,30 l40,-20 l25,35 Z" fill="#e6ebf0" stroke="${INK}" stroke-width="5"/>` : ''}</g>`;
    h += stamp(t, scrapT + .05, 'SCRAP', { x: 742, y: 1250, size: 44, color: RED, fill: RED, txt: '#fff', bw: 0, pad: '8px 14px', rot: -4 });
    if (t > scrapT + .5 && t < scrapT + .55) { }
  }
  h += svg(s);
  h += stamp(t, -0.2, 'OFFCUT?', { x: 80, y: 160, size: 132, rot: -2, fill: '#fff' });
  h += stamp(t, W('hook', 'KAHAN'), 'KAHAN?', { x: 380, y: 360, size: 120, color: ORANGE, fill: '#fff', rot: 0 });
  h += stamp(t, W('truth', 'RACK') - .05, 'RACK?', { x: 640, y: 520, size: 84, color: BLUE, fill: '#fff', rot: 2 });
  return h;
}
function sceneCost(t, t0) {
  let h = monoHead(t, t0 + .05, 'NAYA JOB', 190);
  const inT = W('cost', 'NAYI') - .35, k = p(t, inT, inT + .35);
  h += svg(machine(t, { dy: -40, sheetIn: t > inT ? k : null, beam: t > inT + .45, beamT: t - inT - .45, light: t > inT + .45 ? GREEN : '#9aa4b2' }));
  h += stamp(t, W('cost', 'NAYI'), 'NAYI SHEET', { x: 150, y: 400, size: 110, color: RED, fill: RED, txt: '#fff', bw: 0, rot: -3, shadow: true });
  if (t > W('cost', 'kaat')) {
    const k2 = p(t, W('cost', 'kaat'), W('cost', 'kaat') + .2);
    h += `<div class="abs" style="left:760px;top:1050px;transform:rotate(8deg) scale(${lerp(1.4, 1, eo(k2))});opacity:${clamp(k2 * 3)};
      background:${YEL};border:6px solid ${INK};font-weight:900;font-size:64px;padding:6px 22px;border-radius:10px">₹ ₹ ₹</div>`;
  }
  return h;
}
function sceneTurn(t, t0) {
  let h = monoHead(t, t0 + .05, 'Ab yeh dekho.', 300, { size: 70 });
  const lk = p(t, W('turn', 'NESTIQ') - .15, W('turn', 'NESTIQ') + .3);
  h += svg(logo(540, 820, 1.55, lk));
  if (lk > 0) {
    h += `<div class="abs" style="left:0;right:0;top:1060px;text-align:center;font-weight:900;font-size:200px;letter-spacing:-6px;opacity:${clamp(lk * 2)};
      transform:translateY(${lerp(40, 0, eo(lk))}px)">NestIQ</div>`;
    const u = p(t, W('turn', 'NESTIQ') + .2, W('turn', 'NESTIQ') + .6);
    h += `<div class="abs" style="left:${540 - 300 * u}px;width:${600 * u}px;top:1300px;height:12px;background:${GREEN}"></div>`;
  }
  return h;
}
function card(t, at, src, { x, y, w, rot = -1 }, overlay = '') {
  if (t < at) return '';
  const k = p(t, at, at + .3), dy = lerp(120, 0, eo(k)), drift = (t - at) * 4;
  return `<div class="card" style="left:${x}px;top:${y}px;width:${w}px;opacity:${clamp(k * 2)};transform:translateY(${dy - drift}px) rotate(${rot}deg) scale(${1 + (t - at) * .006})">
    <img src="${src}">${overlay}</div>`;
}
function bracket(x, y, w, h, color, k) {
  // highlight box with heavy corners, the reel-03 way
  const o = clamp(k * 2), c = 34, s = 8;
  const pad = lerp(30, 0, eo(k));
  x -= pad; y -= pad; w += pad * 2; h += pad * 2;
  return `<div class="abs" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;opacity:${o};background:${color}18">
    <div class="abs" style="left:0;top:0;width:${c}px;height:${c}px;border-left:${s}px solid ${color};border-top:${s}px solid ${color}"></div>
    <div class="abs" style="right:0;top:0;width:${c}px;height:${c}px;border-right:${s}px solid ${color};border-top:${s}px solid ${color}"></div>
    <div class="abs" style="left:0;bottom:0;width:${c}px;height:${c}px;border-left:${s}px solid ${color};border-bottom:${s}px solid ${color}"></div>
    <div class="abs" style="right:0;bottom:0;width:${c}px;height:${c}px;border-right:${s}px solid ${color};border-bottom:${s}px solid ${color}"></div></div>`;
}
// offcut line art for scene 01
const OFF_L = 'M110,960 h470 v200 h-240 v300 h-230 Z';
const OFF_R = 'M640,960 h330 v500 h-330 Z M700,1020 v180 h210 v-180 Z';   // skeleton with the hole of an old part
const OFF_PARTS = [[130, 980, 190, 160], [340, 980, 220, 160], [130, 1180, 190, 120], [130, 1320, 190, 120],
                   [660, 1225, 290, 100], [660, 1345, 135, 95], [815, 1345, 135, 95]];
function sceneOffcut(t, t0) {
  let h = numStamp(t, t0 + .05, '01', 'OFFCUT PEHLE', ORANGE);
  const ck = p(t, t0 + .25, t0 + .55);
  // real Remnants panel, "Fill first: Remnants" is already boxed in the app screen
  h += card(t, t0 + .2, 'assets/ui_remnants_panel.png', { x: 70, y: 300, w: 930, rot: -1 });
  const st = W('offcut', 'Stock') - .1, pt = W('offcut', 'parts');
  let s = '';
  if (t > st) {
    const k = p(t, st, st + .3);
    s += `<g opacity="${clamp(k * 2)}" transform="translate(0,${lerp(60, 0, eo(k))})">
      <path d="${OFF_L}" fill="#e6ebf0" stroke="${INK}" stroke-width="6"/>
      <path d="${OFF_R}" fill="#e6ebf0" fill-rule="evenodd" stroke="${INK}" stroke-width="6"/>
      <rect x="700" y="1020" width="210" height="180" fill="none" stroke="#9aa4b2" stroke-width="4" stroke-dasharray="14 10"/></g>`;
    h += stamp(t, st + .15, 'STOCK SE', { x: 120, y: 880, size: 34, color: INK, fill: INK, txt: '#fff', bw: 0, pad: '8px 14px', rot: 0 });
  }
  OFF_PARTS.forEach((r, i) => {
    const at = pt + i * .11; if (t < at) return;
    const k = p(t, at, at + .22), dy = lerp(-260, 0, back(k));
    s += `<rect x="${r[0]}" y="${r[1] + dy}" width="${r[2]}" height="${r[3]}" rx="6" fill="${ORANGE}" stroke="#9a3412" stroke-width="4" opacity="${clamp(k * 3)}"/>`;
  });
  return svg(s) + h;
}
function sceneAI(t, t0) {
  let h = numStamp(t, t0 + .05, '02', 'AI REVIEW', BLUE);
  const W0 = 930, sc = W0 / 760;
  const ov = bracket(103 * sc, 418 * sc, 610 * sc, 190 * sc, BLUE, p(t, t0 + .7, t0 + 1.0));
  h += card(t, t0 + .15, 'assets/ui_ai_panel.png', { x: 75, y: 290, w: W0, rot: 1 }, ov);
  h += stamp(t, W('proof', 'demo'), '* demo job', { x: 700, y: 1400, size: 34, color: '#4b5563', fill: '#fff', bw: 3, pad: '6px 12px' });
  return h;
}
// plates: 6 shown (#21..#26), each a 4x3 grid of part cells
const PL = [];
for (let i = 0; i < 6; i++) PL.push({ x: 90 + (i % 3) * 310, y: 640 + Math.floor(i / 3) * 300, n: 21 + i });
const GAPS = [5, 2, 10, 7, 1];          // the empty cell on plates #21..#25
const LAST = [0, 4, 8, 1, 5];           // filled cells on plate #26 (5 of 12, about 40%)
const cell = (pl, c) => [pl.x + 14 + (c % 4) * 66, pl.y + 14 + Math.floor(c / 4) * 62, 58, 54];
function scenePlates(t, t0) {
  let h = '';
  const rp = T.repack.start, saveT = W('repack', 'POORI');
  const flipped = t > saveT;
  h += monoHead(t, t0, 'DEMO JOB · 16 MM', 180, { size: 46, type: false });
  h += `<div class="abs" style="left:0;right:0;top:250px;text-align:center;font-weight:900;font-size:150px;letter-spacing:-4px">
    <span style="color:${flipped ? GREEN : INK}">${flipped ? 25 : 26}</span> PLATES</div>`;
  let s = '';
  PL.forEach((pl, i) => {
    const intro = p(t, t0 + i * .05, t0 + i * .05 + .25);
    let ty = lerp(40, 0, eo(intro)), op = clamp(intro * 2);
    if (i === 5 && t > saveT) { const m = p(t, saveT, saveT + .5); ty -= 300 * eio(m); op *= 1 - m; }
    const isLast = i === 5;
    const lastFocus = isLast && t > W('proof', 'AAKHRI') && t < rp;
    s += `<g transform="translate(0,${ty})" opacity="${op}">
      <rect x="${pl.x}" y="${pl.y}" width="290" height="208" fill="#fff" stroke="${lastFocus ? RED : INK}" stroke-width="${lastFocus ? 9 : 6}"/>
      <text x="${pl.x}" y="${pl.y + 250}" font-family="JetBrains Mono" font-size="28" fill="#4b5563">#${pl.n}</text>`;
    for (let c = 0; c < 12; c++) {
      const r = cell(pl, c);
      if (!isLast && c === GAPS[i]) {
        // gap: filled when the matching part from #26 arrives
        const at = rp + .15 + i * .18;
        if (t > at + .35) s += `<rect x="${r[0]}" y="${r[1]}" width="${r[2]}" height="${r[3]}" rx="4" fill="${ORANGE}" stroke="#9a3412" stroke-width="3"/>`;
        else s += `<rect x="${r[0]}" y="${r[1]}" width="${r[2]}" height="${r[3]}" fill="none" stroke="#c3cad3" stroke-width="3" stroke-dasharray="8 6"/>`;
      } else if (!isLast) s += `<rect x="${r[0]}" y="${r[1]}" width="${r[2]}" height="${r[3]}" rx="4" fill="${ORANGE}" stroke="#9a3412" stroke-width="3"/>`;
    }
    s += '</g>';
  });
  // parts on #26, flying to the gaps during "re-pack"
  LAST.forEach((c, j) => {
    const from = cell(PL[5], c), to = cell(PL[j], GAPS[j]);
    const at = rp + .15 + j * .18, m = p(t, at, at + .35);
    if (m >= 1) return;
    const x = lerp(from[0], to[0], eio(m)), y = lerp(from[1], to[1], eio(m)) - Math.sin(m * Math.PI) * 120;
    s += `<rect x="${x}" y="${y}" width="58" height="54" rx="4" fill="${ORANGE}" stroke="#9a3412" stroke-width="3"/>`;
  });
  h = svg(s) + h;
  const pc = W('proof', '37'), pk = p(t, pc - .5, pc + .1);
  if (t > pc - .5 && t < rp + .1) h += `<div class="abs" style="left:${PL[5].x + 110}px;top:${PL[5].y + 222}px;font-weight:900;font-size:76px;color:${RED}">${Math.round(37 * eo(pk))}%</div>`;
  h += stamp(t, saveT, '−1 PLATE', { x: 470, y: 1230, size: 96, color: GREEN, fill: GREEN, txt: '#fff', bw: 0, rot: -4, shadow: true });
  h += `<div class="abs mono" style="left:90px;top:1420px;font-size:26px;color:#6b7280">* AI review on a demo job: "one full plate can be saved"</div>`;
  return h;
}
function sceneOutcome(t, t0) {
  let h = monoHead(t, t0, 'RESULT', 230, { size: 56 });
  const k1 = W('outcome', 'KAM'), k2 = WORDS[T.outcome.i][3].t;
  let s = '';
  // sheet stack: 3 -> 2
  const m1 = p(t, k1, k1 + .4);
  for (let i = 0; i < 3; i++) {
    const off = i === 2 ? lerp(0, -500, eio(m1)) : 0, op = i === 2 ? 1 - m1 : 1;
    s += `<polygon transform="translate(${off},${-i * 26})" opacity="${op}" points="140,700 440,700 480,790 100,790" fill="#e3e9ef" stroke="${INK}" stroke-width="6"/>`;
  }
  // scrap bin emptying
  const m2 = p(t, k2, k2 + .4);
  s += `<polygon points="160,960 420,960 395,1180 185,1180" fill="#fff" stroke="${INK}" stroke-width="7"/>`;
  s += `<g transform="translate(0,${lerp(0, 120, eio(m2))})" opacity="${1 - m2}"><path d="M185,960 l35,-45 l45,30 l40,-55 l50,40 l40,-25 l25,55 Z" fill="#ffd7d7" stroke="${INK}" stroke-width="5"/></g>`;
  // arrows
  [[k1, 740], [k2, 1050]].forEach(([at, y]) => { if (t > at) { const k = p(t, at, at + .25);
    s += `<g opacity="${k}" transform="translate(0,${lerp(-30, 0, eo(k))})"><line x1="530" y1="${y - 70}" x2="530" y2="${y + 40}" stroke="${GREEN}" stroke-width="18"/>
      <polygon points="490,${y + 25} 570,${y + 25} 530,${y + 85}" fill="${GREEN}"/></g>`; } });
  h += svg(s);
  h += stamp(t, k1, 'NAYI SHEET', { x: 600, y: 690, size: 64, color: INK, fill: '#fff', bw: 6, pad: '12px 20px' });
  h += stamp(t, k2, 'SCRAP', { x: 600, y: 1010, size: 64, color: RED, fill: '#fff', bw: 6, pad: '12px 20px' });
  return h;
}
function sceneCTA(t, t0) {
  let h = svg(logo(540, 300, 1.25, p(t, t0, t0 + .35)));
  const wk = p(t, t0 + .1, t0 + .4);
  h += `<div class="abs" style="left:0;right:0;top:450px;text-align:center;font-weight:900;font-size:170px;letter-spacing:-5px;opacity:${wk}">NestIQ</div>`;
  const bt = W('cta', '15') - .1;
  if (t > bt) {
    const k = p(t, bt, bt + .2);
    h += `<div class="abs" style="left:265px;top:690px;display:flex;transform:rotate(-2deg) scale(${lerp(1.4, 1, eo(k))});opacity:${clamp(k * 3)};box-shadow:12px 12px 0 ${INK}">
      <div style="background:${YEL};border:6px solid ${INK};font-weight:900;font-size:110px;padding:0 24px;line-height:150px">15</div>
      <div class="mono" style="background:${INK};color:#fff;font-weight:700;font-size:40px;padding:26px 28px;line-height:1.2">NESTS / MONTH<br>FREE</div></div>`;
  }
  const ut = W('cta', 'NESTIQ.SI') - .2;
  if (t > ut) {
    const url = 'nestiq.si', n = Math.floor(clamp((t - ut) / .07, 0, url.length));
    const cur = Math.floor(t * 2.5) % 2 === 0 || n < url.length;
    h += `<div class="abs mono" style="left:0;right:0;top:960px;text-align:center;font-size:110px;font-weight:600">${url.slice(0, n)}<span style="display:inline-block;width:18px;height:110px;vertical-align:-14px;background:${cur ? ORANGE : 'transparent'}"></span></div>`;
  }
  const tt = W('cta', 'TRY') - .1;
  if (t > tt) {
    const k = p(t, tt, tt + .2), s = lerp(1.3, 1, eo(k));
    h += `<div class="abs" style="left:0;right:0;top:1140px;display:flex;justify-content:center;gap:28px;opacity:${clamp(k * 3)};transform:scale(${s})">
      <div style="background:${GREEN};color:#fff;font-weight:800;font-size:58px;padding:16px 34px;border:5px solid ${INK};box-shadow:8px 8px 0 ${INK}">Try free</div>
      <div style="background:#fff;font-weight:800;font-size:58px;padding:16px 34px;border:5px solid ${INK};box-shadow:8px 8px 0 ${INK}">Book demo</div></div>`;
  }
  h += `<div class="abs mono" style="left:0;right:0;top:1760px;text-align:center;font-size:26px;color:#6b7280">*Example figures. Results vary by job.</div>`;
  return h;
}

// ---------- captions ----------
const KC = { '': ['#0b1220', '#dbe6fb'], o: ['#c2410c', '#ffd5c2'], y: ['#8a5a00', '#ffe58a'], g: ['#0f7a52', '#b9f3d8'], r: ['#c62828', '#ffcdd2'], b: ['#1d4ed8', '#cfe0ff'] };
function chunks(ws) {
  // reel-03 style: short phrases, break after a sentence end or at 5 words
  const out = []; let cur = [];
  ws.forEach((w, i) => { cur.push(w); const left = ws.length - i - 1;
    if (left !== 1 && ((/[.?]$/.test(w.txt) && cur.length >= 2) || cur.length >= 5)) { out.push(cur); cur = []; } });
  if (cur.length) out.push(cur);
  return out;
}
const CH = WORDS.map(chunks);
function captions(t) {
  let li = -1; TIMING.lines.forEach((l, i) => { if (t >= l.start - .05) li = i; });
  if (li < 0) li = 0;
  const cs = CH[li]; let ci = 0; cs.forEach((c, i) => { if (t >= c[0].t - .02) ci = i; });
  return `<div class="cap">` + cs[ci].map(w => {
    if (t < w.t) return `<span style="color:#b8c0cc">${w.txt}</span>`;
    const [c, m] = KC[w.k], k = p(t, w.t, w.t + .14), s = lerp(1.18, 1, eo(k));
    const big = w.k ? 'font-size:84px;' : '';
    return `<span style="${big}color:${c};background:linear-gradient(transparent 42%, ${m} 42%, ${m} 92%, transparent 92%);transform:scale(${s})">${w.txt}</span>`;
  }).join('') + `</div>`;
}
// orange scratch wipe between scenes (the reel-03 transition)
function wipe(t) {
  let h = '';
  SCENES.slice(1).forEach(([, b]) => {
    const k = p(t, b - .2, b + .2); if (k <= 0 || k >= 1) return;
    const x = lerp(-300, 1500, eio(k));
    let ticks = '';
    for (let i = 0; i < 14; i++) { const yy = i * 150 + 40, xx = x - yy * .27; ticks += `<line x1="${xx}" y1="${yy}" x2="${xx - 28}" y2="${yy + 10}" stroke="${ORANGE}" stroke-width="5"/><line x1="${xx}" y1="${yy}" x2="${xx + 26}" y2="${yy - 8}" stroke="${YEL}" stroke-width="4"/>`; }
    h += svg(`<line x1="${x}" y1="-40" x2="${x - 1960 * .27}" y2="1960" stroke="#ffd0a8" stroke-width="26"/>
      <line x1="${x}" y1="-40" x2="${x - 1960 * .27}" y2="1960" stroke="${ORANGE}" stroke-width="7"/>${ticks}`);
  });
  return h;
}
function chrome() {
  return `<div class="abs" style="left:26px;top:26px;right:26px;bottom:26px;border:3px solid #2b3340"></div>
  <div class="abs mono" style="right:28px;bottom:28px;display:flex;font-size:22px;background:#fff;border:3px solid #2b3340">
    <div style="padding:10px 14px;border-right:3px solid #2b3340">NESTIQ</div><div style="padding:10px 14px;border-right:3px solid #2b3340">DWG: REEL-04</div><div style="padding:10px 14px">SCALE 1:1</div></div>`;
}
const RENDER = { hook: sceneHook, cost: sceneCost, turn: sceneTurn, offcut: sceneOffcut, ai: sceneAI, plates: scenePlates, outcome: sceneOutcome, cta: sceneCTA };
window.renderAt = function (t) {
  const sc = sceneAt(t);
  const drift = 1 + (t - sc.t0) * .008;     // nothing sits perfectly still
  document.getElementById('stage').innerHTML =
    `<div class="abs" style="left:0;top:0;width:1080px;height:1500px;transform:scale(${drift});transform-origin:540px 800px">${RENDER[sc.name](t, sc.t0)}</div>`
    + captions(t) + chrome() + wipe(t);
};
// sound events, computed once from the same timeline
(function () {
  SCENES.slice(1).forEach(([, b]) => sfx('whoosh', b - .2));
  sfx('stamp', 0.02); sfx('stamp', W('hook', 'KAHAN')); sfx('stamp', W('truth', 'RACK') - .05);
  sfx('slide', W('truth', 'Ya')); sfx('clang', W('truth', 'SCRAP') + .45);
  sfx('slide', W('cost', 'NAYI') - .35); sfx('stamp', W('cost', 'NAYI')); sfx('laser', W('cost', 'NAYI') + .1);
  sfx('stamp', W('cost', 'kaat'));
  sfx('pop', W('turn', 'NESTIQ') - .15);
  sfx('stamp', T.offcut.start - .07); OFF_PARTS.forEach((_, i) => sfx('tap', W('offcut', 'parts') + i * .11 + .16));
  sfx('stamp', T.ai.start - .07);
  sfx('tick', W('proof', '37'));
  LAST.forEach((_, j) => sfx('tap', T.repack.start + .15 + j * .18 + .35));
  sfx('thud', W('repack', 'POORI'));
  sfx('swoosh', W('outcome', 'KAM')); sfx('swoosh', WORDS[T.outcome.i][3].t);
  sfx('stamp', W('cta', '15') - .1); sfx('type', W('cta', 'NESTIQ.SI') - .2); sfx('pop', W('cta', 'TRY') - .1);
  window.SFX = SFX; window.DUR = DUR;
})();
