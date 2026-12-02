// Dựng tờ hướng dẫn 1 trang A4 (PDF) của bộ nộp, issue #36, từ docs/submission/huong-dan-a4.html.
//
//   node scripts/make_guide_pdf.mjs --accounts <tệp JSON ngoài repo> --out <tệp PDF ngoài repo>
//
// Tệp tài khoản: [{"name": "giamkhao1", "email": "...", "password": "..."}, ...]. Tạo bằng lệnh đọc secret ở
// docs/submission/README.md (không in gì ra màn hình). Script không in mật khẩu, không ghi tệp nào trong repo: HTML đã điền và PDF đều ghi
// cạnh tệp ra. Mỗi tài khoản có một mã QR tự đăng nhập (`/#/login?demo=<base64url {"e","p"}>`, cùng định dạng với
// frontend/src/auth/demoLink.ts; phần sau `#` không gửi lên máy chủ). In bằng Chrome headless, rồi kiểm PDF đúng 1 trang.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const APP = 'https://main.dcrwn4u7vqklo.amplifyapp.com';
const CHROME = process.env.CHROME_PATH || 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
// thư viện `qrcode` đã có trong video/ (cảnh kết của video dùng cùng nó)
const QRCode = createRequire(path.join(REPO, 'video', 'package.json'))('qrcode');

function arg(name) {
  const i = process.argv.indexOf(name);
  if (i < 0 || !process.argv[i + 1]) throw new Error(`Thiếu ${name}`);
  return path.resolve(process.argv[i + 1]);
}

function outsideRepo(p) {
  const rel = path.relative(REPO, p);
  if (!rel.startsWith('..') && !path.isAbsolute(rel)) throw new Error(`${p} nằm trong repo; repo public, để tệp có mật khẩu ở ngoài.`);
}

const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

function qrSvg(text, mm) {
  const m = QRCode.create(text, { errorCorrectionLevel: 'L' }).modules;
  let d = '';
  for (let r = 0; r < m.size; r++) for (let c = 0; c < m.size; c++) if (m.data[r * m.size + c]) d += `M${c} ${r}h1v1h-1z`;
  const q = 2;
  return `<svg width="${mm}mm" height="${mm}mm" viewBox="${-q} ${-q} ${m.size + 2 * q} ${m.size + 2 * q}" shape-rendering="crispEdges">` +
    `<rect x="${-q}" y="${-q}" width="${m.size + 2 * q}" height="${m.size + 2 * q}" fill="#fff"/><path d="${d}" fill="#1d1424"/></svg>`;
}

const demoLink = (email, password) =>
  `${APP}/#/login?demo=${Buffer.from(JSON.stringify({ e: email, p: password })).toString('base64url')}`;

const accountsPath = arg('--accounts');
const outPath = arg('--out');
outsideRepo(accountsPath);
outsideRepo(outPath);
const accounts = JSON.parse(fs.readFileSync(accountsPath, 'utf8'));
if (!Array.isArray(accounts) || !accounts.length || accounts.some((a) => !a.name || !a.email || !a.password)) {
  throw new Error('Tệp tài khoản phải là danh sách {name, email, password}.');
}

const rows = accounts
  .map((a) => `<tr><td><b>${esc(a.name)}</b></td><td class="mono">${esc(a.email)}</td><td class="mono">${esc(a.password)}</td></tr>`)
  .join('');
// QR tự đăng nhập 28 mm: khoảng 2 pixel mỗi module khi xem PDF ở 100% (96 dpi), đủ để điện thoại quét trên màn hình
const qrs = accounts
  .map((a) => `<figure><div>${qrSvg(demoLink(a.email, a.password), 28)}</div>${esc(a.name)} · quét để tự đăng nhập</figure>`)
  .join('');
const html = fs.readFileSync(path.join(REPO, 'docs', 'submission', 'huong-dan-a4.html'), 'utf8')
  .replaceAll('{{ACCOUNTS}}', rows)
  .replaceAll('{{ACCOUNT_QRS}}', qrs)
  .replaceAll('{{APP_QR}}', qrSvg(APP, 20));
if (html.includes('{{')) throw new Error('Còn chỗ giữ chỗ chưa thay trong mẫu.');

const htmlOut = outPath.replace(/\.pdf$/i, '') + '.html';
fs.writeFileSync(htmlOut, html);
execFileSync(CHROME, [
  '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--virtual-time-budget=8000',
  `--print-to-pdf=${outPath}`, pathToFileURL(htmlOut).href,
], { stdio: 'ignore' });

const pdf = fs.readFileSync(outPath, 'latin1');
const pages = (pdf.match(/\/Type\s*\/Page[^s]/g) || []).length;
console.log(`Đã ghi ${outPath} (${(fs.statSync(outPath).size / 1024).toFixed(0)} KB, ${pages} trang, ${accounts.length} tài khoản).`);
if (pages !== 1) {
  console.error('PDF không đúng 1 trang: rút gọn nội dung huong-dan-a4.html.');
  process.exit(1);
}
