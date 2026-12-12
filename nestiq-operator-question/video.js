// "Ask your operator one question" — Alvish, face talk, NestIQ.
// Times are seconds in the CUT recording (cut-audio.wav). index.html is the engine: never edit it.
// Everything here sits on one full-face beat; overlays live in #ov so they show over the face.

(function () {
  const ORANGE = '#FF6B1A';
  const LIGHT = '#FFF6EE';

  document.head.insertAdjacentHTML('beforeend', `<style>
    :root { --font: "Inter", system-ui, sans-serif; --ink: #000; }
    /* captions: black on a white box, orange keywords. Moved off his mouth (y 962) to his chest. */
    #cap { top: 1440px; }   /* middle of the bottom half, above the Instagram caption area */
    #cap .pill { border-radius: 18px; padding: 16px 30px; font-size: 56px; font-weight: 750; color: #000; }
    #cap em { font-style: normal; color: ${ORANGE}; }
    #hook { top: 200px; }
    #hook .box { font-size: 74px; font-weight: 800; color: #000; }
    #hook .box em { font-style: normal; color: ${ORANGE}; }
    #face { transform-origin: 50% 44%; will-change: transform; }
    #ov { position: absolute; inset: 0; pointer-events: none; z-index: 25; font-family: var(--font); }
    #ov .card { position: absolute; background: #fff; color: #000; border-radius: 26px;
      box-shadow: 0 24px 60px -24px rgba(0,0,0,.45); font-weight: 800; letter-spacing: -0.02em; text-align: center; }
    #q { left: 70px; right: 70px; top: 190px; padding: 34px 40px; font-size: 76px; line-height: 1.12; }
    #q .tag { display: block; font-size: 34px; font-weight: 700; color: ${ORANGE}; letter-spacing: .02em; margin-bottom: 14px; text-transform: uppercase; }
    #clk { position: absolute; left: 22px; top: 360px; width: 280px; display: flex; flex-direction: column; align-items: center; gap: 14px; }
    #clk .row { background: #fff; color: #000; font-size: 40px; font-weight: 800; padding: 9px 20px; border-radius: 14px;
      border-left: 8px solid ${ORANGE}; box-shadow: 0 6px 16px -8px rgba(0,0,0,.3); }
    #cta { left: 80px; right: 80px; top: 300px; padding: 30px 36px; font-size: 70px; line-height: 1.12; }
    #brand { right: 56px; top: 196px; padding: 12px 22px; font-size: 38px; border-radius: 14px; letter-spacing: -0.01em; }
    #brand b { color: ${ORANGE}; }
  </style>`);

  const ov = document.createElement('div');
  ov.id = 'ov';
  ov.innerHTML = `
    <div id="q" class="card"><span class="tag">Ask your operator</span>How long did you spend <span style="color:${ORANGE}">arranging parts</span> today?</div>
    <div id="clk">
      <svg width="190" height="190" viewBox="0 0 170 170" style="background:${LIGHT};border-radius:50%;box-shadow:0 18px 40px -18px rgba(0,0,0,.45)">
        <circle cx="85" cy="85" r="74" fill="#fff" stroke="${ORANGE}" stroke-width="12"/>
        ${[0,1,2,3,4,5,6,7,8,9,10,11].map(i => { const a = i * Math.PI / 6; return `<line x1="${85 + 56 * Math.sin(a)}" y1="${85 - 56 * Math.cos(a)}" x2="${85 + 62 * Math.sin(a)}" y2="${85 - 62 * Math.cos(a)}" stroke="#000" stroke-width="${i % 3 ? 3 : 6}" stroke-linecap="round"/>`; }).join('')}
        <line id="hh" x1="85" y1="85" x2="85" y2="50" stroke="#000" stroke-width="9" stroke-linecap="round"/>
        <line id="mh" x1="85" y1="85" x2="85" y2="30" stroke="${ORANGE}" stroke-width="6" stroke-linecap="round"/>
        <circle cx="85" cy="85" r="8" fill="#000"/>
      </svg>
      <div class="row">Every day</div><div class="row">Every day</div><div class="row">Every day</div>
    </div>
    <div id="cta" class="card">What did your operator say? 👇</div>
    <div id="brand" class="card">Nest<b>IQ</b></div>`;
  document.getElementById('video').appendChild(ov);
})();

// key moments (cut timeline), from words.js and the audio envelope
const T = {
  hookEnd: 2.25,
  qIn: 3.90, qOut: 7.00,          // "How long..." 3.96 → "sheet?" 6.44, held until "Most"
  hoursIn: 11.20, hoursOut: 11.86, // the one punch-in: "Hours." 11.22–11.58
  clkIn: 12.38,                    // "time"
  rows: [14.48, 14.84, 15.14],     // "every" "single" "day"
  clkOut: 18.40,                   // after "perfect." 18.30
  ctaIn: 18.85,                    // "Ask him tomorrow"
  end: 22.40,
};

function overlay(t) {
  const el = id => document.getElementById(id);
  const fadeIO = (a, b, f = 0.18) => Math.min(prog(t, a, a + f), 1 - prog(t, b - f, b));

  // face: slightly tight for the hook, easing back to normal; one hard punch-in on "Hours"
  let s = 1 + 0.09 * (1 - easeOut(prog(t, 0.6, 3.0)));
  let oy = '44%';
  if (t >= T.hoursIn && t < T.hoursOut) { s = 1.75; oy = '47%'; }
  const face = el('face');
  face.style.transform = `scale(${s})`;
  face.style.transformOrigin = `50% ${oy}`;

  // question card: lands on "How", held for the screenshot; captions hide under it
  const q = el('q'), qp = fadeIO(T.qIn, T.qOut);
  q.style.opacity = qp;
  q.style.transform = `translateY(${(1 - spring(prog(t, T.qIn, T.qIn + 0.45))) * 40}px) scale(${0.94 + 0.06 * spring(prog(t, T.qIn, T.qIn + 0.45))})`;
  el('cap').style.visibility = (t >= T.qIn && t < T.qOut) ? 'hidden' : 'visible';

  // clock beside him, then "Every day" stacks three times
  const c = el('clk'), cp = fadeIO(T.clkIn, T.clkOut, 0.25);
  c.style.opacity = cp;
  c.style.transform = `translateX(${(1 - easeOut(prog(t, T.clkIn, T.clkIn + 0.4))) * -60}px)`;
  const turn = (t - T.clkIn) * 260; // minute hand keeps sweeping: time passing
  el('mh').setAttribute('transform', `rotate(${turn} 85 85)`);
  el('hh').setAttribute('transform', `rotate(${120 + turn / 12} 85 85)`);
  c.querySelectorAll('.row').forEach((r, i) => {
    const p = spring(prog(t, T.rows[i], T.rows[i] + 0.35));
    r.style.opacity = prog(t, T.rows[i], T.rows[i] + 0.12);
    r.style.transform = `translateY(${(1 - p) * -30}px) scale(${0.8 + 0.2 * p})`;
  });

  // CTA box from "Ask him tomorrow"; NestIQ in the corner for the last 2 seconds
  const cta = el('cta');
  cta.style.opacity = prog(t, T.ctaIn, T.ctaIn + 0.2);
  cta.style.transform = `scale(${0.94 + 0.06 * spring(prog(t, T.ctaIn, T.ctaIn + 0.45))})`;
  el('brand').style.opacity = prog(t, T.end - 2, T.end - 1.8);
}


// ---------- manual nesting animation (7.0s to the "Hours" punch-in) ----------
// A cursor drags parts onto a steel sheet one by one, nudging each into place, while a timer runs into hours.
const NEST = (() => {
  const SX = 110, SY = 520;                       // sheet origin (860 x 540)
  const parts = [                                 // path around (0,0), target centre on the sheet, tray start, start rotation
    { d: 'M-150,-90h300v180h-300z',                         cx: 190, cy: 125, sx: 185, sy: 1230, r: -25 },
    { d: 'M-130,-130h260v100h-160v160h-100z',               cx: 510, cy: 165, sx: 327, sy: 1230, r: 40 },
    { d: 'M0,-95a95,95 0 1,0 0.1,0z',                       cx: 745, cy: 150, sx: 469, sy: 1230, r: 0 },
    { d: 'M-110,-70h220v140h-220z',                         cx: 150, cy: 375, sx: 611, sy: 1230, r: 30 },
    { d: 'M-120,80l120,-170l120,170z',                      cx: 400, cy: 395, sx: 753, sy: 1230, r: -35 },
    { d: 'M-90,-100h180v200h-180z',                         cx: 640, cy: 400, sx: 895, sy: 1230, r: 20 },
  ];
  const ORANGE = '#FF6B1A';
  const html = `<div style="position:absolute;inset:0;background:#FFF6EE"></div>
  <svg viewBox="0 0 1080 1920" width="1080" height="1920" style="position:absolute;left:0;top:0;font-family:Inter,sans-serif">
    <defs><pattern id="hatch" width="18" height="18" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="18" height="18" fill="#d9dde2"/><line x1="0" y1="0" x2="0" y2="18" stroke="#c3c8ce" stroke-width="8"/></pattern>
      <filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="14" stdDeviation="14" flood-opacity=".25"/></filter></defs>
    <text x="540" y="262" text-anchor="middle" font-size="46" font-weight="700" fill="#555">Arranging parts by hand</text>
    <g id="tmr" filter="url(#sh)"><rect x="300" y="300" width="480" height="140" rx="70" fill="#fff"/>
      <circle cx="380" cy="370" r="34" fill="none" stroke="${ORANGE}" stroke-width="8"/>
      <line id="tmh" x1="380" y1="370" x2="380" y2="346" stroke="${ORANGE}" stroke-width="7" stroke-linecap="round"/>
      <text id="tmt" x="440" y="396" font-size="78" font-weight="800" fill="#000" style="font-variant-numeric:tabular-nums">0:00:00</text></g>
    <g filter="url(#sh)"><rect x="${SX}" y="${SY}" width="860" height="540" rx="18" fill="url(#hatch)" stroke="#9aa1a9" stroke-width="6"/></g>
    <text x="${SX + 16}" y="${SY + 530}" font-size="30" font-weight="600" fill="#7b828a">STEEL SHEET</text>
    <rect x="110" y="1130" width="860" height="200" rx="24" fill="none" stroke="#e6cdb8" stroke-width="4" stroke-dasharray="14 12"/>
    ${parts.map((p, i) => `<g id="pt${i}"><path d="${p.d}" fill="#fff" stroke="${ORANGE}" stroke-width="7" stroke-linejoin="round"/></g>`).join('')}
    <g id="cur"><path d="M0,0 L0,64 L17,48 L29,76 L41,71 L29,44 L52,44 Z" fill="#000" stroke="#fff" stroke-width="5" stroke-linejoin="round"/></g>
  </svg>`;
  return { parts, html, SX, SY };
})();
const NEST_HTML = NEST.html;

function nestDraw(lt) {
  const D = T.hoursIn - 7.0;                       // 4.2s
  const step = 0.62, move = 0.42, nudge = 0.2;     // per part: drag, then a small correction
  let cx = 900, cy = 1500;                         // cursor rests bottom-right
  NEST.parts.forEach((p, i) => {
    const a = 0.15 + i * step;
    const m = easeOut(prog(lt, a, a + move));
    const n = spring(prog(lt, a + move, a + move + nudge + 0.15));
    const tx = NEST.SX + p.cx, ty = NEST.SY + p.cy;
    // lands a little off, then gets nudged into place: the fiddly part of manual nesting
    const offX = (i % 2 ? 28 : -24) * (1 - n), offY = 18 * (1 - n), rot = p.r * (1 - m) + (i % 2 ? 8 : -6) * (1 - n);
    const x = p.sx + (tx - p.sx) * m + offX * (m > 0.99 ? 1 : m);
    const y = p.sy + (ty - p.sy) * m + offY * (m > 0.99 ? 1 : m);
    const sc = 0.4 + 0.6 * m + 0.04 * Math.sin(Math.PI * m);
    document.getElementById('pt' + i).setAttribute('transform', `translate(${x} ${y}) rotate(${rot}) scale(${sc})`);
    if (lt >= a - 0.1 && lt < a + step) { cx = x + 20; cy = y + 10; }
  });
  document.getElementById('cur').setAttribute('transform', `translate(${cx} ${cy})`);
  // timer races into hours by the time he says "Hours"
  const secs = Math.floor(7800 * Math.pow(prog(lt, 0.1, D - 0.05), 1.7));
  const hh = Math.floor(secs / 3600), mm = Math.floor(secs / 60) % 60, ss = secs % 60;
  document.getElementById('tmt').textContent = `${hh}:${String(mm).padStart(2, '0')}:${String(ss).padStart(2, '0')}`;
  document.getElementById('tmh').setAttribute('transform', `rotate(${secs / 10} 380 370)`);
  // the whole board eases in from slightly big
  const z = 1.04 - 0.04 * easeOut(prog(lt, 0, 0.35));
  document.getElementById('stage').style.transform = `scale(${z})`;
}

window.VIDEO = {
  fps: 30,
  duration: 22.40,      // cut-audio.wav (21.73s of picture; the last face frame holds under the end card)
  faceFrames: 652,
  capWords: 4,
  hook: ['Factory owners,', 'try this <em>tomorrow</em> 👇'],
  hookEnd: T.hookEnd,
  beats: [
    { start: 0, end: 7.0, layout: 'face', draw(lt, el, t) { overlay(t); } },
    // full-screen animation over "Most owners have never asked this... surprises them."
    { start: 7.0, end: T.hoursIn, layout: 'full', html: NEST_HTML, draw(lt, el, t) { nestDraw(lt); overlay(t); } },
    { start: T.hoursIn, end: 22.41, layout: 'face', draw(lt, el, t) { overlay(t); } },
  ],
};

// Caption phrases by hand (word counts, in order), so a line never runs across a sentence.
// Replaces the engine's 4-word grouping once the page has loaded.
const CAP_GROUPS = [6, 3, 3, 2, 4, 4, 4, 2, 4, 3, 3, 1, 2, 4, 3, 3, 5, 2, 3, 3, 6, 3];
window.addEventListener('load', () => {
  const groups = []; let i = 0;
  CAP_GROUPS.forEach(n => { groups.push(WORDS.slice(i, i + n)); i += n; });
  window.captionAt = t => groups.find((gr, k) => {
    const next = groups[k + 1];
    const end = Math.min(gr[gr.length - 1].e + 0.35, next ? next[0].s - 0.05 : Infinity);
    return t >= gr[0].s + 0.04 && t < end;
  }) || [];
});
