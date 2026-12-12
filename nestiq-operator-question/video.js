// "Ask your operator one question" — Alvish, face talk, NestIQ.
// Times are seconds in the CUT recording (cut-audio.wav). index.html is the engine: never edit it.
// Everything here sits on one full-face beat; overlays live in #ov so they show over the face.

(function () {
  const ORANGE = '#FF6B1A';
  const LIGHT = '#FFF6EE';

  document.head.insertAdjacentHTML('beforeend', `<style>
    :root { --font: "Inter", system-ui, sans-serif; --ink: #000; }
    /* captions: black on a white box, orange keywords. Moved off his mouth (y 962) to his chest. */
    #cap { top: 1330px; }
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
  qIn: 3.90, qOut: 7.02,          // "How long..." 3.96 → "sheet?" 6.44, held until "Most"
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

window.VIDEO = {
  fps: 30,
  duration: 22.40,      // cut-audio.wav (21.73s of picture; the last face frame holds under the end card)
  faceFrames: 652,
  capWords: 4,
  hook: ['Factory owners,', 'try this <em>tomorrow</em> 👇'],
  hookEnd: T.hookEnd,
  beats: [
    { start: 0, end: 22.41, layout: 'face', draw(lt, el, t) { overlay(t); } },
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
