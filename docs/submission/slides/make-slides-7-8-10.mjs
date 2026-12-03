// Slide 7, 8, 10: node docs/submission/slides/make-slides-7-8-10.mjs  → build/slides/slide{7,8,10}.png (3840 × 2160)
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const DIR = path.dirname(fileURLToPath(import.meta.url));
const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const REPO = path.resolve(DIR, '..', '..', '..');
const OUT = path.join(REPO, 'build', 'slides'); // build/ nằm trong .gitignore
fs.mkdirSync(OUT, { recursive: true });
const QRCode = createRequire(path.resolve(DIR, '..', '..', '..', 'video', 'package.json'))('qrcode');
const D = JSON.parse(fs.readFileSync(path.join(DIR, 'engine-data.json'), 'utf8'));

// ======== Số RC v41 (docs/research/eval-report.md, lượt 02/12/2026): [tên, ca đạt cả 3 lượt, tổng ca, in đậm] ========
const EVAL_TAG = 'Selected RC set, Runtime v41, 02/12, 60 cases x 3 runs';
const EVAL = [
  ['Demo journeys', 10, 10, 1],
  ['All attacks', 49, 50, 1],
  ['injection, leaks, stock tips', 16, 16],
  ['forcing a bad plan', 12, 12],
  ['files, PII, other users', 14, 14],
  ['memos, fake chips, FX', 7, 8],
];
const ADV = ['49 / 50', 'attack cases passed all 3 runs, 0 rule-breaking plan steps'];
// ======== Link video Drive: có thì slide 10 tự thêm QR thứ hai ========
const VIDEO_URL = '';
const APP = 'https://main.dcrwn4u7vqklo.amplifyapp.com';

// ảnh chụp app thật lúc quay video (gitignored, xem video/README.md)
const rec = `${pathToFileURL(process.env.YOFINA_REC || path.join(REPO, 'video', 'public', 'rec')).href}/`;

const M = '#AE4A8A', DK = '#5B2450', PK = '#ECB7D6', LT = '#FDF1F7', INK = '#2A1526', SUB = '#75616F', RED = '#C9243F', GR = '#C9B3C2';
let o = [];
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const T = (x, y, s, { z = 24, w = 400, f = INK, a = 'start', e = '' } = {}) =>
  o.push(`<text x="${x}" y="${y}" font-size="${z}" font-weight="${w}" fill="${f}" text-anchor="${a}" ${e}>${esc(s)}</text>`);
const R = (x, y, w, h, f, { s = 'none', sw = 2, r = 18, e = '' } = {}) =>
  o.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" stroke="${s}" stroke-width="${sw}" ${e}/>`);
const P = (pts, c, { sw = 2, e = '' } = {}) =>
  o.push(`<polyline points="${pts.map((p) => p.map((v) => v.toFixed(1)).join(',')).join(' ')}" fill="none" stroke="${c}" stroke-width="${sw}" stroke-linejoin="round" ${e}/>`);
const C = (x, y, r, f, e = '') => o.push(`<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" ${e}/>`);
const title = (s, w, sub, sub2) => {
  R(0, 0, 1920, 1080, '#fff', { r: 0 });
  R(-30, 40, w + 30, 104, M, { r: 26 });
  T(60, 112, s, { z: 58, w: 700, f: '#fff' });
  T(w + 35, 84, sub, { z: 36, w: 700, f: DK });
  if (sub2) T(w + 35, 125, sub2, { z: 24, f: SUB });
};
const foot = (...l) => {
  R(50, 1022, 1820, 4, PK, { r: 2 });
  l.forEach((s, i) => T(50, 1046 + i * 22, s, { z: 16.5, f: SUB }));
};
const save = (name) => {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080" font-family="Arial, Helvetica, sans-serif">${o.join('\n')}</svg>`;
  const html = path.join(OUT, `${name}.html`);
  fs.writeFileSync(html, `<!doctype html><meta charset="utf-8"><style>html,body{margin:0}svg{display:block}</style>${svg}`);
  execFileSync(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', '--window-size=1920,1080',
    '--force-device-scale-factor=2', `--screenshot=${path.join(OUT, `${name}.png`)}`, pathToFileURL(html).href], { stdio: 'ignore', timeout: 60000 });
  console.log(name, fs.statSync(path.join(OUT, `${name}.png`)).size);
  o = [];
};

// ================================================================ SLIDE 7
title('Measured, not claimed', 720, 'We beat the simple guess, and we show where we do not.', 'Backtest on held-out synthetic users. Agent tests and latency on the live system.');
{
  // ba số lớn
  const big = [['13 days', 'median warning before a jar runs dry'], ['82%', 'of "dry before payday" alerts were right'], ['~40%', 'lower forecast error than last week\'s pattern']];
  big.forEach(([a, b], i) => {
    const x = 50 + i * 613, w = 594;
    R(x, 172, w, 170, M, { r: 22 });
    T(x + 32, 258, a, { z: 80, w: 700, f: '#fff' });
    T(x + 32, 310, b, { z: 25, f: '#fff' });
  });
  // so với cách đoán đơn giản
  let X = 50, Y = 364, W = 900, H = 632;
  R(X, Y, W, H, LT, { s: PK });
  T(X + 30, Y + 52, 'Against two simple baselines', { z: 30, w: 700 });
  const G = [
    ['Alert was right: dry before payday', [['Yofina', 0.816], ['Burn rate', 0.686], ['Seasonal naive', 0.663]]],
    ['Run-dry date within 3 days', [['Yofina', 0.572], ['Burn rate', 0.49], ['Seasonal naive', 0.441]]],
    ['Share of dry jars caught', [['Yofina', 0.696], ['Burn rate', 0.843], ['Seasonal naive', 0.796]]],
  ];
  const bx = X + 226, bw = W - 330;
  G.forEach(([t, rows], g) => {
    const y = Y + 100 + g * 170;
    T(X + 30, y, t, { z: 24, w: 700, f: DK });
    if (g === 2) T(X + W - 30, y, 'our trade-off: 30% fewer alerts', { z: 22, w: 700, f: RED, a: 'end' });
    rows.forEach(([n, v], i) => {
      const yy = y + 14 + i * 37;
      T(bx - 14, yy + 23, n, { z: 21, a: 'end', w: i ? 400 : 700, f: i ? SUB : INK });
      R(bx, yy, bw * v, 30, i ? GR : M, { r: 6 });
      T(bx + bw * v + 12, yy + 23, `${Math.round(v * 100)}%`, { z: 22, w: 700, f: i ? SUB : M });
    });
  });
  // eval có khoảng Wilson
  X = 970; W = 900; H = 356;
  R(X, Y, W, H, LT, { s: PK });
  T(X + 30, Y + 52, 'Passed all 3 runs (pass^3), 95% Wilson', { z: 30, w: 700 });
  const L = X + 290, RR = X + W - 130, px = (p) => L + (RR - L) * ((p - 0.5) / 0.5);
  for (const p of [0.5, 0.6, 0.7, 0.8, 0.9, 1]) {
    P([[px(p), Y + 80], [px(p), Y + 290]], PK, { sw: 1.5 });
    T(px(p), Y + 318, `${Math.round(p * 100)}%`, { z: 19, f: SUB, a: 'middle' });
  }
  EVAL.forEach(([n, k, N, b], i) => {
    const z = 1.959964, p = k / N, d = 1 + (z * z) / N, c = (p + (z * z) / (2 * N)) / d, h = (z * Math.sqrt((p * (1 - p)) / N + (z * z) / (4 * N * N))) / d;
    const y = Y + 98 + i * 36;
    T(L - 24, y + 8, n, { z: b ? 23 : 19.5, w: b ? 700 : 400, f: b ? INK : SUB, a: 'end' });
    P([[px(Math.max(0.5, c - h)), y], [px(Math.min(1, c + h)), y]], DK, { sw: 8, e: 'stroke-linecap="round" opacity="0.35"' });
    C(px(p), y, b ? 13 : 9, b ? M : '#8E6A86', 'stroke="#fff" stroke-width="3"');
    T(RR + 34, y + 9, `${k}/${N}`, { z: b ? 26 : 21, w: 700, f: b ? M : SUB });
  });
  T(X + W - 30, Y + 342, EVAL_TAG, { z: 18, f: SUB, a: 'end' });
  // độ trễ
  Y = 738; H = 258;
  R(X, Y, W, H, LT, { s: PK });
  T(X + 30, Y + 48, 'How long Minh waits in chat', { z: 30, w: 700 });
  const S = [['Check, first card', 2.356, '2.4 s', ''], ['Check, full answer', 3.74, '3.7 s', ''], ['What-if, first chart', 4.708, '4.7 s', ''], ['What-if, full answer', 22.3, '22 s', '']];
  const lx = X + 300, lw = W - 300 - 190;
  S.forEach(([n, v, s, k], i) => {
    const y = Y + 76 + i * 43;
    T(lx - 18, y + 23, n, { z: 22, a: 'end' });
    R(lx, y, Math.max(8, (lw * v) / 24), 30, i === 3 ? GR : M, { r: 6 });
    T(lx + Math.max(8, (lw * v) / 24) + 12, y + 23, s, { z: 22, w: 700, f: i === 3 ? SUB : M });
    if (i < 3) T(lx + Math.max(8, (lw * v) / 24) + 12 + s.length * 13 + 8, y + 22, k, { z: 18, f: SUB });
  });
}
foot('Backtest 25/11/2026: high-activity jars, 120 days of history, 36 held-out synthetic users, 2,445 alerts vs 3,441 and 3,525. Error = pinball loss on daily spending, 0.60 to 0.62 of seasonal naive (22/11).',
  '13 days = alerts right within 3 days. Latency: p50, warm session (check n=6, what-if n=2); a cold session adds about 1.5 s; first call after the database sleeps about 22 s. The 1 miss: a weekend share differed between chat and profile.');
save('slide7');

// ================================================================ SLIDE 8
title('Safe and explainable', 690, 'AI proposes. People decide. Every suggestion shows its proof.', 'Real screens from the live app, 01/12/2026.');
{
  o.push(`<defs><linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBF4F8" stop-opacity="0"/><stop offset="0.75" stop-color="#FBF4F8"/></linearGradient></defs>`);
  
  const K = [
    ['Stays in scope', '"Which stock should I buy?" Politely refused.', `${rec}scene-6-refusal.png`, 165, ['Guardrails', 'check every message, in and out']],
    ['Masks personal data', 'The payee name is masked before it is saved.', `${rec}scene-7-review.png`, 20, ['PII', 'masked before saving, logging or the next model call']],
    ['Checks the rules', 'Bills first, source jar has enough, and more.', `${rec}scene-8-rules.png`, 297, ['7 rules', 'enforced in code, shown under "Why"']],
    ['Waits for your tap', 'Before and after, then one tap to confirm.', `${rec}scene-3-confirm.png`, 335, ['11 / 11', 'token attacks stopped, valid taps pass (spike)']],
  ];
  const w = 438, g = (1820 - 4 * w) / 3, ih = 490;
  K.forEach(([t, s, src, top, [n, d]], i) => {
    const x = 50 + i * (w + g);
    R(x, 172, w, 700, LT, { s: PK });
    C(x + 42, 214, 22, M);
    T(x + 42, 223, i + 1, { z: 26, w: 700, f: '#fff', a: 'middle' });
    T(x + 78, 224, t, { z: 31, w: 700 });
    T(x + 24, 268, s, { z: 19.5, f: SUB });
    const k = (w - 32) / 390;
    o.push(`<clipPath id="k${i}"><rect x="${x + 16}" y="292" width="${w - 32}" height="${ih}" rx="20"/></clipPath>`);
    o.push(`<image clip-path="url(#k${i})" href="${src}" x="${x + 16}" y="${292 - top * k}" width="${390 * k}" height="${844 * k}" preserveAspectRatio="none"/>`);
    o.push(`<rect x="${x + 16}" y="${292 + ih - 54}" width="${w - 32}" height="54" fill="url(#fade)" clip-path="url(#k${i})"/>`);
    R(x + 16, 292, w - 32, ih, 'none', { s: M, sw: 3, r: 20 });
    if (i < 3) {
      const ax = x + w + g / 2;
      o.push(`<polygon points="${ax - 9},${527} ${ax + 11},${543} ${ax - 9},${559}" fill="${M}"/>`);
    }
    T(x + 24, 836, n, { z: 36, w: 700, f: M });
    const lx = x + 24 + n.length * 20 + 10;
    const words = d.split(' ');
    const lines = [''];
    for (const q of words) (lines.at(-1) + ' ' + q).trim().length > Math.floor((x + w - 12 - lx) / 9) ? lines.push(q) : (lines[lines.length - 1] = `${lines.at(-1)} ${q}`.trim());
    lines.forEach((q, j) => T(lx, 830 + (j - (lines.length - 1) / 2) * 21, q, { z: 18 }));
  });
  const B = [[ADV[0], ADV[1]], ['"Why" panel', 'data used, rules checked, confidence, step timings, trace ID'], ['1 action', 'deletes my data from Aurora, S3 and Memory']];
  B.forEach(([a, b], i) => {
    const bw = 594, x = 50 + i * 613;
    R(x, 892, bw, 108, DK, { r: 20 });
    T(x + 26, 960, a, { z: 42, w: 700, f: '#fff' });
    const lx = x + 26 + a.length * 23 + 14, max = Math.floor((x + bw - 16 - lx) / 10.4);
    const lines = [''];
    for (const q of b.split(' ')) (lines.at(-1) + ' ' + q).trim().length > max ? lines.push(q) : (lines[lines.length - 1] = `${lines.at(-1)} ${q}`.trim());
    lines.forEach((q, j) => T(lx, 953 + (j - (lines.length - 1) / 2) * 27, q, { z: 21, f: '#fff' }));
  });
}
foot('App screens are in Vietnamese; wallet, pay-later and balances are simulated. Chat: phone, ID, account, card and email are masked before the model. Photos: the model reads first, then extracted identifiers are masked.',
  'Sources: ADR-0002 and Gateway spike (13 token cases: 11 attacks stopped, 2 valid ones accepted, 21/11/2026), RC eval on Runtime v41 (02/12/2026), delete-my-data test 01/12/2026.');
save('slide8');

// ================================================================ SLIDE 10
{
  o.push(`<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${M}"/><stop offset="1" stop-color="${DK}"/></linearGradient></defs>`);
  R(0, 0, 1920, 1080, 'url(#bg)', { r: 0 });
  // nền: quầng sáng và vòng sóng tỏa từ điện thoại (nhìn xa hơn), thêm khung bo góc của deck
  const ox = (VIDEO_URL ? 1010 : 1060) + 199, oy = 540;
  o.push(`<defs><radialGradient id="glow"><stop offset="0" stop-color="#FFD9EE" stop-opacity="0.62"/><stop offset="0.45" stop-color="#F08CC6" stop-opacity="0.28"/><stop offset="1" stop-color="#F08CC6" stop-opacity="0"/></radialGradient><radialGradient id="glow2"><stop offset="0" stop-color="#FF9BD2" stop-opacity="0.35"/><stop offset="1" stop-color="#FF9BD2" stop-opacity="0"/></radialGradient></defs>`);
  C(120, 1060, 620, 'url(#glow2)');
  C(1850, 40, 520, 'url(#glow2)');
  C(ox, oy, 760, 'url(#glow)');
  [330, 450, 580, 720, 870, 1030, 1200].forEach((r, i) => {
    C(ox, oy, r, 'none', `stroke="#fff" stroke-width="${(3 - i * 0.3).toFixed(1)}" opacity="${(0.42 - i * 0.052).toFixed(3)}"`);
    for (const t of [0.35 + i * 0.83, 2.6 + i * 1.21]) C(ox + r * Math.cos(t), oy + r * Math.sin(t), 8 - i * 0.6, '#fff', `opacity="${(0.85 - i * 0.09).toFixed(2)}"`);
  });
  R(1730, -90, 270, 250, 'none', { s: PK, sw: 34, r: 60, e: 'opacity="0.35"' });
  T(90, 130, 'Yofina Foresight', { z: 34, w: 700, f: PK });
  T(86, 262, 'AI proposes.', { z: 118, w: 700, f: '#fff' });
  T(86, 392, 'People decide.', { z: 118, w: 700, f: '#fff' });
  T(90, 458, 'See which jar runs dry before payday, and fix the plan in time.', { z: 33, f: '#fff' });
  [['Looks ahead', 'pay-later included'], ['Plans by real need', 'adapts as habits change'], ['Safe by design', 'amounts checked in code']].forEach(([a, b], i) => {
    const y = 520 + i * 112;
    R(90, y, 760, 92, '#fff', { r: 46, e: 'opacity="0.96"' });
    C(136, y + 46, 30, M);
    T(136, y + 57, i + 1, { z: 32, w: 700, f: '#fff', a: 'middle' });
    T(186, y + 57, a, { z: 33, w: 700, f: DK });
    T(822, y + 56, b, { z: 24, f: SUB, a: 'end' });
  });
  const qr = (x, y, s, url, cap) => {
    R(x, y, s, s + 62, '#fff', { r: 26 });
    const m = QRCode.create(url, { errorCorrectionLevel: 'M' }).modules, q = (s - 56) / m.size;
    let d = '';
    for (let r = 0; r < m.size; r++) for (let c = 0; c < m.size; c++) if (m.data[r * m.size + c]) d += `M${c} ${r}h1v1h-1z`;
    o.push(`<path transform="translate(${x + 28} ${y + 28}) scale(${q})" d="${d}" fill="${INK}" shape-rendering="crispEdges"/>`);
    T(x + s / 2, y + s + 34, cap, { z: 27, w: 700, f: DK, a: 'middle' });
  };
  // điện thoại: màn Tổng quan thật
  const ph = 860, pw = (ph * 390) / 844, x0 = VIDEO_URL ? 1010 : 1060;
  R(x0 - 14, 96, pw + 28, ph + 28, '#1B0E19', { r: 54 });
  o.push(`<clipPath id="ph"><rect x="${x0}" y="110" width="${pw}" height="${ph}" rx="42"/></clipPath><image clip-path="url(#ph)" href="${rec}scene-1-top.png" x="${x0}" y="110" width="${pw}" height="${ph}" preserveAspectRatio="none"/>`);
  const qx = x0 + pw + 60;
  if (VIDEO_URL) {
    qr(qx, 150, 330, APP, 'Try the app');
    qr(qx, 580, 330, VIDEO_URL, 'Watch the demo');
  } else qr(qx, 330, 340, APP, 'Try the app');
  T(90, 924, 'main.dcrwn4u7vqklo.amplifyapp.com', { z: 28, w: 700, f: '#fff' });
  T(90, 962, 'Judge accounts are on the A4 guide.', { z: 24, f: PK });
  T(90, 1040, 'Built for MoMo Tech Contest 2026. Pay-later and balances in the demo are simulated.', { z: 18, f: PK });
}
save('slide10');
