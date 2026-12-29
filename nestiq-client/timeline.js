// segments of the voice (from Whisper) -> the script words shown as captions
const SEGS = [
 [0.00, 2.32, 'Yeh hai hamare ek client ki factory.'], [2.64, 3.60, 'Moti plates.'], [3.88, 4.88, 'Roz ki cutting.'],
 [5.24, 5.96, 'Aur yeh dekho.'], [6.24, 6.84, 'Parts,'], [7.00, 8.52, 'ek doosre se sate hue.'], [8.80, 9.92, 'Jagah barbaad nahi.'],
 [10.28, 11.28, 'Is factory mein,'], [11.40, 12.72, 'har plate ka layout,'], [12.80, 14.32, 'ab NestIQ banata hai.'],
 [14.72, 15.60, 'Same machine.'], [15.72, 16.76, 'Same operator.'], [17.00, 18.48, 'Bas, layout smart.'],
 [18.84, 20.16, 'Aapki factory mein bhi,'], [20.32, 21.44, 'Pehla job free.'], [21.76, 22.40, 'Comment karo,'], [22.60, 23.20, 'NEST.']];
const WORDS = []; SEGS.forEach(([a, b, txt], si) => { const ws = txt.split(' '), L = ws.reduce((s, w) => s + w.length + 1, 0); let t = a;
  ws.forEach(w => { const d = (b - a) * (w.length + 1) / L; WORDS.push({ w, s: t, e: t + d, seg: si }); t += d; }); });
const END = 24.6;
