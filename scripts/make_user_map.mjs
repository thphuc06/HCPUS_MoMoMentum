// Dựng bản đồ thao tác nằm ngang (SVG + PNG) cho README, cùng kiểu vẽ với scripts/make_aws_diagram.mjs.
//
//   node scripts/make_user_map.mjs
//
// Ra docs/architecture/yofina-user-map.{svg,png}. Chữ tràn khỏi thẻ hoặc chồng nhau thì script báo lỗi.
// Nhãn lấy từ frontend/src/layout/TabBar.tsx và các màn ở frontend/src/pages; đổi điều hướng thì sửa ở đây rồi chạy lại.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIR = path.join(REPO, 'docs', 'architecture');
const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const W = 1600, H = 260;

const INK = '#1f2d3d', SUB = '#5b6b7c';
const WEB = ['#eef5fd', '#2f74b8'], NAV = ['#f4f0fe', '#7652ba'], HOT = ['#fff7fb', '#d0166f'];
const out = [];
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const text = (x, y, s, { size = 18, w = 400, fill = SUB, anchor = 'start', box = '' } = {}) =>
  out.push(`<text x="${x}" y="${y}" font-family="Arial, Helvetica, sans-serif" font-size="${size}" font-weight="${w}" fill="${fill}" text-anchor="${anchor}"${box ? ` data-box="${box}"` : ''}>${esc(s)}</text>`);
const rect = (x, y, w, h, fill, stroke, sw = 1.5, r = 10) =>
  out.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`);

// Icon nét (lucide, giấy phép ISC; hũ lấy từ TabBar.tsx), lưới 24 × 24.
const ICONS = {
  login: '<path d="m10 17 5-5-5-5"/><path d="M15 12H3"/><path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/>',
  setup: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18"/><path d="M8 14h8"/>',
  home: '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-6a2 2 0 0 1 2.582 0l7 6A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  jar: '<rect x="8" y="2.5" width="8" height="3.5" rx="1"/><path d="M7 8.5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2V18a3.5 3.5 0 0 1-3.5 3.5h-3A3.5 3.5 0 0 1 7 18z"/><path d="M7 13h10"/>',
  chat: '<path d="M2.992 16.342a2 2 0 0 1 .094 1.167l-1.065 3.29a1 1 0 0 0 1.236 1.168l3.413-.998a2 2 0 0 1 1.099.092 10 10 0 1 0-4.777-4.719"/>',
  trend: '<path d="M16 7h6v6"/><path d="m22 7-8.5 8.5-5-5L2 17"/>',
  user: '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
};
function icon(name, x, y, color, s = 38) {
  rect(x, y, s, s, color, color, 0, 7);
  out.push(`<g transform="translate(${x + s * 0.19} ${y + s * 0.19}) scale(${((s * 0.62) / 24).toFixed(4)})" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">${ICONS[name]}</g>`);
}
function zone(x, y, w, h, [fill, stroke], title, note) {
  rect(x, y, w, h, fill, stroke, 1.5, 14);
  text(x + 16, y + 29, title, { size: 20, w: 700, fill: stroke });
  if (note) text(x + w - 16, y + 28, note, { size: 16, fill: stroke, anchor: 'end' });
}
function card(x, y, w, h, ic, title, lines, color, hot = false) {
  const box = `${x},${y},${w},${h}`;
  rect(x, y, w, h, hot ? HOT[0] : '#ffffff', hot ? HOT[1] : '#cfd8e3', hot ? 2.5 : 1.5);
  icon(ic, x + 12, y + 12, color);
  text(x + 60, y + 38, title, { size: 20, w: 700, fill: hot ? HOT[1] : INK, box });
  lines.forEach((l, i) => text(x + 14, y + 76 + i * 25, l, { box }));
}
function line(pts, color) {
  const [[x1, y1], [x2, y2]] = pts.slice(-2), a = Math.atan2(y2 - y1, x2 - x1);
  const p = (d) => `${(x2 - 12 * Math.cos(a + d)).toFixed(1)},${(y2 - 12 * Math.sin(a + d)).toFixed(1)}`;
  out.push(`<polyline points="${pts.map((q) => q.join(',')).join(' ')}" fill="none" stroke="${color}" stroke-width="2.4" stroke-linejoin="round"/><polygon points="${x2},${y2} ${p(0.46)} ${p(-0.46)}" fill="${color}"/>`);
}

// ---------------------------------------------------------------- bắt đầu
zone(12, 12, 300, 236, WEB, 'Bắt đầu');
card(26, 54, 272, 62, 'login', 'Đăng nhập', [], WEB[1]);
line([[70, 116], [70, 146]], WEB[1]);
text(84, 137, 'Tài khoản mới', { size: 16, w: 600, fill: WEB[1] });
card(26, 146, 272, 90, 'setup', 'Thiết lập ví', ['Khai lương, xem cách chia hũ'], WEB[1]);

// ---------------------------------------------------------------- năm mục ở thanh dưới
zone(410, 12, 1178, 236, NAV, 'Thanh điều hướng', 'Mở app vào Tổng quan, đổi mục ở thanh dưới');
const CARDS = [
  ['home', 'Tổng quan', ['Số dư, việc cần làm', 'Chuyển tiền và kiểm tra', 'Tiền vào, nạp tệp', 'Chuyển giữa các hũ']],
  ['jar', 'Hũ', ['Số dư từng hũ', 'Dự báo 30 ngày', 'của mỗi hũ', 'Thêm hoặc sửa hũ']],
  ['chat', 'Hỏi Yofina', ['Hỏi "nếu thì"', 'Kiểm tra khoản chi', 'Lập lộ trình', 'Xem "Vì sao"'], true],
  ['trend', 'Nhìn trước', ['Điểm chống chịu', 'Thử cú sốc tài chính', 'Lộ trình thích ứng,', 'So với bản cũ']],
  ['user', 'Hồ sơ', ['Nhận xét hành vi', 'Bộ nhớ của tôi', 'Nạp dữ liệu', 'Đặt lại dữ liệu demo']],
];
CARDS.forEach(([ic, title, lines, hot], i) => card(424 + i * 232, 54, 222, 182, ic, title, lines, hot ? HOT[1] : NAV[1], hot));

// Hai đường cùng vào Tổng quan (vẽ sau cùng để đầu mũi tên không bị che)
line([[298, 85], [424, 85]], NAV[1]);
text(361, 70, 'Đã có ví', { size: 16, w: 600, fill: NAV[1], anchor: 'middle' });
line([[298, 191], [424, 191]], NAV[1]);
text(361, 176, 'Xong', { size: 16, w: 600, fill: NAV[1], anchor: 'middle' });

// ---------------------------------------------------------------- ghi SVG, kiểm chữ, chụp PNG
const svg = `<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="title desc">
<title id="title">Bản đồ thao tác Yofina</title>
<desc id="desc">Đăng nhập; tài khoản mới thiết lập ví trước. Cả hai vào Tổng quan. Thanh điều hướng có Tổng quan, Hũ, Hỏi Yofina, Nhìn trước và Hồ sơ.</desc>
<rect width="${W}" height="${H}" fill="#ffffff"/>
${out.join('\n')}
</svg>
`;
const svgPath = path.join(DIR, 'yofina-user-map.svg'), pngPath = path.join(DIR, 'yofina-user-map.png');
fs.writeFileSync(svgPath, svg);

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'yofina-map-'));
fs.writeFileSync(path.join(tmp, 'check.html'), `<!doctype html><meta charset="utf-8">${svg.replace(/^<\?xml.*\n/, '')}<pre id="r"></pre><script>
const bad=[],T=[...document.querySelectorAll('svg>text')],bb=T.map(t=>t.getBBox());
T.forEach((t,i)=>{const b=bb[i];
  if(t.dataset.box){const [x,y,w,h]=t.dataset.box.split(',').map(Number);if(b.x+b.width>x+w-8||b.y<y||b.y+b.height>y+h)bad.push('tràn thẻ: '+t.textContent);}
  for(let j=0;j<i;j++){const c=bb[j];if(b.x<c.x+c.width&&c.x<b.x+b.width&&b.y+4<c.y+c.height-4&&c.y+4<b.y+b.height-4)bad.push('chồng chữ: '+t.textContent+' | '+T[j].textContent);}});
document.getElementById('r').textContent='KQ['+bad.join('\\n')+']KQ';</script>`);
const chrome = (...a) => execFileSync(CHROME, ['--headless=new', '--disable-gpu', `--user-data-dir=${path.join(tmp, 'profile')}`, ...a], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 1 << 26, timeout: 60000 });
const found = chrome('--dump-dom', pathToFileURL(path.join(tmp, 'check.html')).href).match(/<pre id="r">KQ\[([\s\S]*?)\]KQ/);
chrome(`--screenshot=${pngPath}`, `--window-size=${W},${H}`, '--force-device-scale-factor=2', '--hide-scrollbars', pathToFileURL(svgPath).href);
try { fs.rmSync(tmp, { recursive: true, force: true, maxRetries: 5, retryDelay: 300 }); } catch { /* Chrome còn giữ khóa tệp tạm */ }
console.log(`Đã ghi ${path.relative(REPO, svgPath)} (${(svg.length / 1024).toFixed(0)} KB) và PNG ${(fs.statSync(pngPath).size / 1024).toFixed(0)} KB.`);
if (!found || found[1]) {
  console.error(found ? found[1] : 'Không đọc được kết quả kiểm chữ.');
  process.exit(1);
}
