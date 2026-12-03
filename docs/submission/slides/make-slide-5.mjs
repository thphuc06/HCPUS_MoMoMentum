// Slide 5 "AI at the core": node docs/submission/slides/make-slide-5.mjs  → build/slides/slide5.png (3840 × 2160)
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const DIR = path.dirname(fileURLToPath(import.meta.url));
const D = JSON.parse(fs.readFileSync(path.join(DIR, 'engine-data.json'), 'utf8'));
const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const REPO = path.resolve(DIR, '..', '..', '..');
const OUT = path.join(REPO, 'build', 'slides'); // build/ nằm trong .gitignore
fs.mkdirSync(OUT, { recursive: true });

const M = '#AE4A8A', DK = '#5B2450', PK = '#ECB7D6', LT = '#FDF1F7', INK = '#2A1526', SUB = '#75616F', RED = '#C9243F', VI = '#4B3FA8';
const o = [];
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const T = (x, y, s, { z = 24, w = 400, f = INK, a = 'start', i = '' } = {}) =>
  o.push(`<text x="${x}" y="${y}" font-size="${z}" font-weight="${w}" fill="${f}" text-anchor="${a}"${i ? ` font-style="${i}"` : ''}>${esc(s)}</text>`);
const R = (x, y, w, h, f, { s = 'none', sw = 2, r = 18, e = '' } = {}) =>
  o.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" stroke="${s}" stroke-width="${sw}" ${e}/>`);
const P = (pts, c, { sw = 2, e = '' } = {}) =>
  o.push(`<polyline points="${pts.map((p) => p.map((v) => v.toFixed(1)).join(',')).join(' ')}" fill="none" stroke="${c}" stroke-width="${sw}" stroke-linejoin="round" ${e}/>`);
const arrow = (x1, y1, x2, y2, c, sw = 4) => {
  const a = Math.atan2(y2 - y1, x2 - x1), L = 16;
  P([[x1, y1], [x2 - 10 * Math.cos(a), y2 - 10 * Math.sin(a)]], c, { sw });
  const q = (d) => `${x2 - L * Math.cos(a + d)},${y2 - L * Math.sin(a + d)}`;
  o.push(`<polygon points="${x2},${y2} ${q(0.5)} ${q(-0.5)}" fill="${c}"/>`);
};
const head = (x, y, n, title, tag, right) => {
  o.push(`<circle cx="${x + 18}" cy="${y - 9}" r="20" fill="${M}"/>`);
  T(x + 18, y, n, { z: 25, w: 700, f: '#fff', a: 'middle' });
  T(x + 50, y, title, { z: 30, w: 700 });
  if (tag) T(right, y - 1, tag, { z: 20, f: SUB, a: 'end' });
};

// ---------------------------------------------------------------- nền, tiêu đề
R(0, 0, 1920, 1080, '#fff', { r: 0 });
R(-30, 40, 560, 104, M, { r: 26 });
T(60, 112, 'AI at the core', { z: 58, w: 700, f: '#fff' });
T(575, 84, 'Models forecast. The LLM explains. Code checks.', { z: 36, w: 700, f: DK });
T(575, 125, 'Charts 1 to 3 are real engine output, not illustrations.', { z: 24, f: SUB });

// ---------------------------------------------------------------- 1. quạt Monte Carlo
{
  const X = 50, Y = 172, W = 1080, H = 500;
  R(X, Y, W, H, LT, { s: PK });
  head(X + 26, Y + 48, '1', '10,000 futures for every jar', 'Hurdle model + Monte Carlo', X + W - 26);
  const n = 14; // 21/11 → 05/12 (trước khi lương về)
  const L = X + 96, RR = X + W - 112, TP = Y + 92, BT = Y + H - 56;
  const lo = -2.1e6, hi = 4.6e5;
  const px = (d) => L + ((RR - L) * d) / (n - 1), py = (v) => TP + ((hi - v) / (hi - lo)) * (BT - TP);
  o.push(`<clipPath id="c1"><rect x="${L}" y="${TP - 6}" width="${RR - L}" height="${BT - TP + 6}"/></clipPath><g clip-path="url(#c1)">`);
  R(L, py(0), RR - L, BT - py(0), '#F9DCE6', { r: 0, e: 'opacity="0.55"' });
  for (const p of D.paths) P([[px(0), py(D.bal)], ...p.slice(0, n - 1).map((v, i) => [px(i + 1), py(v)])], M, { sw: 1, e: 'opacity="0.13"' });
  const line = (k) => [[px(0), py(D.bal)], ...D.p.slice(0, n - 1).map((q, i) => [px(i + 1), py(q[k])])];
  P(line(0), DK, { sw: 2.5, e: 'stroke-dasharray="8 6"' });
  P(line(2), DK, { sw: 2.5, e: 'stroke-dasharray="8 6"' });
  P(line(1), DK, { sw: 6 });
  o.push('</g>');
  P([[L, py(0)], [RR, py(0)]], INK, { sw: 2 });
  T(L - 12, py(0) + 8, '0', { z: 22, a: 'end', f: SUB });
  T(L - 12, py(-1e6) + 8, '-1M', { z: 22, a: 'end', f: SUB });
  T(L - 12, py(-2e6) + 8, '-2M', { z: 22, a: 'end', f: SUB });
  for (const [d, s] of [[0, '21 Nov'], [2, '23 Nov'], [7, '28 Nov'], [13, '4 Dec']]) T(px(d), BT + 34, s, { z: 22, a: 'middle', f: d === 2 ? RED : SUB, w: d === 2 ? 700 : 400 });
  // điểm cạn
  P([[px(2), TP + 8], [px(2), BT]], RED, { sw: 2.5, e: 'stroke-dasharray="4 6"' });
  o.push(`<circle cx="${px(2)}" cy="${py(0)}" r="11" fill="${RED}" stroke="#fff" stroke-width="3"/>`);
  const by2311 = Math.round(((D.run[0] + D.run[1]) / D.run.reduce((a, b) => a + b, 0)) * 100);
  T(px(2) + 26, TP + 52, `${by2311}%`, { z: 70, w: 700, f: RED });
  T(px(2) + 190, TP + 24, 'of futures are empty by 23 Nov,', { z: 25, w: 700 });
  T(px(2) + 190, TP + 54, '12 days before payday', { z: 25, w: 700 });
  T(px(2) + 18, BT - 16, "Minh's food jar balance (VND)", { z: 22, f: SUB });
  T(RR + 10, py(D.p[n - 2][2]) + 7, 'P90', { z: 22, f: DK });
  T(RR + 10, py(D.p[n - 2][1]) + 7, 'median', { z: 22, f: DK, w: 700 });
  T(RR + 10, py(D.p[n - 2][0]) + 7, 'P10', { z: 22, f: DK });
}

// ---------------------------------------------------------------- 2. hiệu chỉnh conformal
{
  const X = 1152, Y = 172, W = 718, H = 240;
  R(X, Y, W, H, LT, { s: PK });
  head(X + 26, Y + 48, '2', 'An 80% band that means 80%', '', 0);
  const bx = X + 130, bw = W - 160;
  const row = (y, name, a, b, c, strong) => {
    const s = bw / 100;
    T(bx - 14, y + 27, name, { z: 22, a: 'end', w: strong ? 700 : 400, f: strong ? INK : SUB });
    R(bx, y, a * s - 2, 40, strong ? M : '#C9B3C2', { r: 5 });
    R(bx + a * s, y, b * s - 2, 40, strong ? PK : '#EDE4EA', { r: 5 });
    R(bx + (a + b) * s, y, c * s, 40, strong ? M : '#C9B3C2', { r: 5 });
    T(bx + (a * s) / 2, y + 28, a.toFixed(1), { z: 21, w: 700, a: 'middle', f: '#fff' });
    T(bx + (a + b / 2) * s, y + 28, `${b.toFixed(1)}% of outcomes inside the band`, { z: 21, w: strong ? 700 : 400, a: 'middle', f: strong ? DK : SUB });
    T(strong ? bx + bw - (c * s) / 2 : bx + bw - (c * s) / 2, y + 28, c.toFixed(1), { z: c < 6 ? 16 : 21, w: 700, a: 'middle', f: '#fff' });
  };
  row(Y + 74, 'Before', 14.3, 81.0, 4.7, false);
  row(Y + 122, 'After', 9.8, 79.8, 10.4, true);
  T(X + 26, Y + 200, 'Conformal calibration fixes the lopsided tails (ideal 10 / 80 / 10).', { z: 21 });
  T(X + 26, Y + 226, 'Too little history? The app hides the %.', { z: 21, w: 700, f: M });
}

// ---------------------------------------------------------------- 3. đổi hành vi
{
  const X = 1152, Y = 432, W = 718, H = 240;
  R(X, Y, W, H, LT, { s: PK });
  head(X + 26, Y + 48, '3', 'Knows a new habit from a one-off', '', 0);
  const w = D.weekly, L = X + 30, BT = Y + H - 24, TP = Y + 76, bw = 17, gap = 4, mx = Math.max(...w);
  const by = (v) => BT - (v / mx) * (BT - TP);
  w.forEach((v, i) => R(L + i * (bw + gap), by(v), bw, BT - by(v), i >= 15 ? RED : PK, { r: 4 }));
  P([[L - 4, by(842867)], [L + 15 * (bw + gap) - 5, by(842867)]], DK, { sw: 3 });
  P([[L + 15 * (bw + gap) - 2, by(2650526)], [L + 17 * (bw + gap), by(2650526)]], DK, { sw: 3 });
  T(L, by(842867) - 34, '0.84M a week', { z: 21, f: DK, w: 700 });
  T(L + 15 * (bw + gap) - 14, TP + 20, '2.65M', { z: 24, f: RED, w: 700, a: 'end' });
  T(L, TP + 14, 'food, 17 weeks', { z: 20, f: SUB });
  const sx = L + 17 * (bw + gap) + 14;
  [['CUSUM', 'suspects on every event'], ['PELT', 'confirms on the full run'], ['Agent', 'drafts a new plan']].forEach(([a, b], i) => {
    const y = TP + 4 + i * 47;
    R(sx, y, 84, 34, i === 2 ? M : DK, { r: 17 });
    T(sx + 42, y + 24, a, { z: 19, w: 700, f: '#fff', a: 'middle' });
    T(sx + 94, y + 24, b, { z: 18.5 });
    if (i) arrow(sx + 42, y - 13, sx + 42, y - 1, SUB, 2);
  });
}

// ---------------------------------------------------------------- 4. vòng LLM – verifier
{
  const X = 50, Y = 692, W = 1820, H = 312;
  R(X, Y, W, H, LT, { s: PK });
  head(X + 26, Y + 48, '4', 'The LLM proposes. Code verifies.', '', 0);
  R(X + W - 384, Y + 22, 26, 26, '#fff', { s: M, sw: 3, r: 7 });
  T(X + W - 350, Y + 43, 'LLM', { z: 22 });
  R(X + W - 278, Y + 22, 26, 26, DK, { r: 7 });
  T(X + W - 244, Y + 43, 'code and ML, no LLM', { z: 22 });
  const N = [
    ['Orchestrator', 'question → scenario', 'spec, no maths', 1],
    ['Engine', '5,000 paths per what-if,', 'due dates, fees', 0],
    ['Analyst', '2-3 options with', 'reasons', 1],
    ['Verifier', 'every amount and % must', 'match a tool result', 0],
    ['7 money rules', 'bills first, no borrowing', 'to spend, ...', 0],
    ['You', 'one-time token,', 'one tap to confirm', 2],
  ];
  const nw = 254, g = (W - 52 - N.length * nw) / (N.length - 1), ny = Y + 82, nh = 122;
  const cx = (i) => X + 26 + i * (nw + g);
  N.forEach(([t, a, b, k], i) => {
    const x = cx(i);
    R(x, ny, nw, nh, k === 1 ? '#fff' : k === 0 ? DK : M, { s: k === 1 ? M : 'none', sw: 4, r: 20 });
    T(x + nw / 2, ny + 40, t, { z: 28, w: 700, a: 'middle', f: k === 1 ? M : '#fff' });
    T(x + nw / 2, ny + 74, a, { z: 20, a: 'middle', f: k === 1 ? INK : '#fff' });
    T(x + nw / 2, ny + 99, b, { z: 20, a: 'middle', f: k === 1 ? INK : '#fff' });
    if (i) arrow(x - g + 4, ny + nh / 2, x - 4, ny + nh / 2, DK, 4);
  });
  const yb = ny + nh + 44, x5 = cx(4) + nw / 2, x3 = cx(2) + nw / 2, x4 = cx(3) + nw / 2;
  P([[x5, ny + nh + 2], [x5, yb], [x4, yb]], RED, { sw: 4 });
  P([[x4, ny + nh + 2], [x4, yb], [x3, yb]], RED, { sw: 4 });
  arrow(x3, yb, x3, ny + nh + 4, RED, 4);
  T((x3 + x4) / 2 + 0, yb + 32, 'wrong number or broken rule → structured feedback, retry once', { z: 22, w: 700, f: RED, a: 'middle' });
  T(X + 26, yb + 32, 'Still wrong? The text is dropped, the numbers stay.', { z: 21, f: SUB });
  T(X + W - 26, yb + 32, 'In chat, no tap, no money moved.', { z: 22, w: 700, f: M, a: 'end' });
}

// ---------------------------------------------------------------- chân trang
R(50, 1022, 1820, 4, PK, { r: 2 });
T(50, 1046, 'Methods: Conformalized Quantile Regression (Romano et al., NeurIPS 2019) · Adaptive Conformal Inference (Gibbs & Candès, NeurIPS 2021) · PELT (Killick et al., JASA 2012) · LLM-Modulo (Kambhampati et al., ICML 2024).', { z: 16.5, f: SUB });
T(50, 1068, 'Data: synthetic. (1, 3) engine run on persona Minh, 21/11/2026, 400 of 10,000 paths drawn. (2) high-activity jars, 120 days of history, day 30, 36 held-out personas, backtest 25/11/2026.', { z: 16.5, f: SUB });

const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080" font-family="Arial, Helvetica, sans-serif">${o.join('\n')}</svg>`;
fs.writeFileSync(path.join(OUT, 'slide5.svg'), svg);
const html = path.join(OUT, 'slide5.html');
fs.writeFileSync(html, `<!doctype html><meta charset="utf-8"><style>@page{size:1920px 1080px;margin:0}html,body{margin:0}svg{display:block}</style>${svg}`);
const run = (...a) => execFileSync(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', ...a, pathToFileURL(html).href], { stdio: 'ignore', timeout: 60000 });
run('--window-size=1920,1080', '--force-device-scale-factor=2', `--screenshot=${path.join(OUT, 'slide5.png')}`);
console.log('ok', fs.statSync(path.join(OUT, 'slide5.png')).size);
