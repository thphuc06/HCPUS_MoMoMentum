// Dựng sơ đồ kiến trúc AWS (SVG + PNG) từ dữ liệu trong file này và icon ở docs/architecture/icons/.
//
//   node scripts/make_aws_diagram.mjs
//
// Ra docs/architecture/yofina-aws-architecture.{svg,png}, khổ 16:9 (3200 × 1800) để đặt thẳng vào slide. Chrome headless chụp PNG và kiểm
// chữ: chữ tràn khỏi thẻ, hoặc chữ bị đường nối cắt qua, thì script báo lỗi.
// Đổi hạ tầng (infra-cdk/) hay model (libs/yofina_core/src/yofina_core/llm_defaults.json) thì sửa chữ ở đây rồi chạy lại.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIR = path.join(REPO, 'docs', 'architecture');
const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const W = 3200, H = 1800;

const INK = '#1f2d3d', SUB = '#5b6b7c';
const C = {
  web: ['#eef5fd', '#2f74b8'], agent: ['#f4f0fe', '#7652ba'], tool: ['#fbf1fd', '#9a4fb3'],
  async: ['#fff7fb', '#d0166f'], data: ['#eef2fc', '#3a62b0'], ops: ['#f6f7f9', '#69788a'],
  ai: ['#dff6f1', '#01897a'], ml: ['#ecedfc', '#4b4fc4'],
};
const out = [];
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

function text(x, y, s, { size = 24, w = 400, fill = SUB, anchor = 'start', box = '', halo = '' } = {}) {
  const h = halo ? ` stroke="${halo}" stroke-width="9" paint-order="stroke" stroke-linejoin="round"` : '';
  out.push(`<text x="${x}" y="${y}" font-family="Arial, Helvetica, sans-serif" font-size="${size}" font-weight="${w}" fill="${fill}" text-anchor="${anchor}"${h}${box ? ` data-box="${box}"` : ''}>${esc(s)}</text>`);
}
const rect = (x, y, w, h, fill, stroke, sw = 2, r = 14) =>
  out.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`);

let iconN = 0;
function icon(name, x, y, s) {
  const raw = fs.readFileSync(path.join(DIR, 'icons', `${name}.svg`), 'utf8');
  const vb = Number(raw.match(/viewBox="0 0 (\d+)/)[1]);
  const p = `i${iconN++}-`; // id trong icon trùng nhau giữa các lần dùng: thêm tiền tố
  const body = raw
    .replace(/<\?xml[^>]*\?>/, '').replace(/^[\s\S]*?<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '').replace(/<title>[\s\S]*?<\/title>/g, '')
    .replace(/\bid="([^"]+)"/g, (_, i) => `id="${p}${i}"`).replace(/url\(#([^)]+)\)/g, (_, i) => `url(#${p}${i})`)
    .replace(/href="#([^"]+)"/g, (_, i) => `href="#${p}${i}"`).replace(/\s*\n\s*/g, ' ').trim();
  out.push(`<g transform="translate(${x} ${y}) scale(${(s / vb).toFixed(4)})">${body}</g>`);
}

/** Vùng có tiêu đề bên trái và tên stack CDK bên phải. */
function zone(x, y, w, h, [fill, stroke], title, stack) {
  rect(x, y, w, h, fill, stroke, 2, 18);
  text(x + 22, y + 38, title, { size: 28, w: 700, fill: stroke });
  if (stack) text(x + w - 20, y + 36, stack, { size: 20, fill: stroke, anchor: 'end' });
}
/** Thẻ dịch vụ: icon trái, chữ phải. */
function card(x, y, w, h, ic, title, lines = [], { s = 64, c, sw = 1.6 } = {}) {
  const [fill, stroke] = c ?? ['#ffffff', '#cfd8e3'];
  rect(x, y, w, h, fill, stroke, c ? 3 : sw);
  icon(ic, x + 16, y + (h - s) / 2, s);
  const tx = x + 16 + s + 16, box = `${x},${y},${w},${h}`;
  const total = 28 + lines.length * 27;
  let ty = y + (h - total) / 2 + 23;
  text(tx, ty, title, { size: 26, w: 700, fill: c ? stroke : INK, box });
  for (const l of lines) text(tx, (ty += 27), l, { size: 22, fill: c ? '#24473f' : SUB, box });
}
const ai = (x, y, w, h, title, lines) => card(x, y, w, h, 'bedrock', title, lines, { c: C.ai });

/** Đường gấp khúc vuông góc, đầu mũi tên ở cuối (và ở đầu khi both). */
function line(pts, color, { both = false, dash = false, sw = 3.2 } = {}) {
  const head = ([x1, y1], [x2, y2]) => {
    const a = Math.atan2(y2 - y1, x2 - x1), L = 15, k = 0.46;
    const p = (d) => `${(x2 - L * Math.cos(a + d)).toFixed(1)},${(y2 - L * Math.sin(a + d)).toFixed(1)}`;
    out.push(`<polygon points="${x2},${y2} ${p(k)} ${p(-k)}" fill="${color}"/>`);
  };
  out.push(`<polyline class="wire" points="${pts.map((p) => p.join(',')).join(' ')}" fill="none" stroke="${color}" stroke-width="${sw}" stroke-linejoin="round"${dash ? ' stroke-dasharray="10 7"' : ''}/>`);
  head(pts.at(-2), pts.at(-1));
  if (both) head(pts[1], pts[0]);
}
const label = (x, y, s, fill, anchor = 'middle') => text(x, y, s, { size: 22, w: 600, fill, anchor });

const REQ = '#2f74b8', AGT = '#7652ba', AIC = '#01897a', EVT = '#d0166f', DAT = '#3a62b0';

// ---------------------------------------------------------------- tiêu đề, chú giải
text(50, 74, 'Yofina Foresight — AWS architecture', { size: 44, w: 700, fill: INK });
let lx = 1400;
for (const [c, s, both] of [[REQ, 'REST / sign-in'], [AGT, 'Chat & tools'], [AIC, 'Bedrock model call', true], [EVT, 'Events & jobs'], [DAT, 'Data']]) {
  line([[lx, 62], [lx + 56, 62]], c, { both });
  text(lx + 68, 70, s, { size: 23, fill: INK });
  lx += 68 + s.length * 11.6 + 44;
}
text(3150, 70, 'ap-southeast-1 · 7 CDK stacks', { size: 23, w: 700, fill: INK, anchor: 'end' });

// ---------------------------------------------------------------- hàng trên: đường tương tác
zone(50, 110, 470, 730, C.web, 'Web & access', 'Frontend, Identity');
card(110, 190, 390, 120, 'cognito', 'Amazon Cognito', ['Access-token JWT', 'for every call']);
card(110, 495, 390, 130, 'amplify', 'AWS Amplify', ['React SPA in browser', 'renders AG-UI blocks']);
card(110, 705, 390, 110, 'api-gateway', 'API Gateway', ['HTTP API · JWT', 'stacks: Tools, Ingest']);
line([[305, 495], [305, 310]], REQ);
label(322, 410, 'Sign in', REQ, 'start');
line([[305, 625], [305, 705]], REQ);
label(322, 672, 'REST', REQ, 'start');

zone(650, 110, 1300, 590, C.agent, 'Agent layer', 'stack: Agent');
ai(680, 175, 510, 170, 'Amazon Bedrock', ['Plan, analyse: Sonnet 4.6 / Kimi K3', 'Route intent: Haiku 4.5', 'Short replies: Nova 2 Lite']);
card(1205, 175, 360, 170, 'guardrails', 'Bedrock Guardrails', ['Checks input + output', 'Prompt attacks,', 'investment advice'], { s: 56, c: C.ai });
card(1580, 175, 340, 170, 'agentcore', 'AgentCore Memory', ['Preferences + facts', 'Extracted by', 'Bedrock Haiku 4.5'], { s: 56, c: C.ai });
for (const [x, s] of [[935, 'Model calls'], [1385, 'Safety check'], [1750, 'Recall + learn']]) {
  line([[x, 345], [x, 460]], AIC, { both: true });
  label(x + 18, 410, s, AIC, 'start');
}
rect(680, 460, 1240, 200, '#ffffff', AGT, 3);
icon('agentcore', 700, 482, 76);
text(796, 512, 'AgentCore Runtime', { size: 30, w: 700, fill: INK, box: '680,460,1240,200' });
text(796, 545, 'Strands agent harness · what-if path below · code fixes the order, models fill the steps', { size: 22, box: '680,460,1240,200' });
['Router', 'Orchestrator', 'Analyst', 'Verifier (code)', 'Composer (code)'].forEach((s, i) => {
  const x = 700 + i * 242, w = 210, code = s.includes('code');
  rect(x, 582, w, 54, code ? '#f1f3f6' : C.ai[0], code ? '#8794a3' : C.ai[1], 2, 27);
  text(x + w / 2, 617, s, { size: 23, w: 700, fill: code ? INK : C.ai[1], anchor: 'middle', box: `${x},582,${w},54` });
  if (i) line([[x - 32, 609], [x - 2, 609]], AGT, { sw: 2.6 });
});
line([[500, 560], [680, 560]], AGT);
label(585, 546, 'Chat', AGT);
label(585, 590, 'AG-UI', AGT);

zone(2030, 110, 1120, 285, C.ops, 'Operations', 'stacks: Foundation, Tools');
card(2050, 165, 530, 98, 'cloudwatch', 'Amazon CloudWatch', ['Logs, yofina-ops dashboard, alarms'], { s: 60 });
card(2600, 165, 530, 98, 'sns', 'Amazon SNS', ['Alarm and budget alerts'], { s: 60 });
card(2050, 280, 530, 98, 'parameter-store', 'SSM Parameter Store', ['Model roles, caps, feature switches'], { s: 60 });
card(2600, 280, 530, 98, 'budgets', 'AWS Budgets', ['Monthly cost limit'], { s: 60 });

zone(2030, 440, 1120, 210, C.tool, 'Tool access', 'stack: Agent');
card(2050, 500, 365, 120, 'agentcore', 'AgentCore Gateway', ['MCP · checks JWT', '6 tool groups'], { s: 60 });
card(2460, 500, 325, 120, 'lambda', 'Interceptor', ['Lambda: overwrites', 'user_id from JWT'], { s: 60 });
card(2830, 500, 300, 120, 'cedar-policy', 'Cedar Policy', ['ENFORCE mode', 'own data only'], { s: 60 });
line([[1920, 560], [2050, 560]], AGT);
label(1990, 546, 'MCP', AGT);
line([[2415, 560], [2460, 560]], AGT);
line([[2785, 560], [2830, 560]], AGT);
line([[2980, 620], [2980, 680]], AGT);

zone(2030, 680, 1120, 160, C.tool, 'Tool Lambdas', '');
text(2290, 717, 'stacks: Tools, Ingest', { size: 20, fill: C.tool[1] });
card(2050, 732, 345, 96, 'lambda', 'Ledger', ['Wallet, planner,', 'roadmap, audit'], { s: 60 });
card(2417, 732, 345, 96, 'lambda', 'Forecast', ['What-if, resilience', '(ML engine)'], { s: 60 });
card(2784, 732, 346, 96, 'lambda', 'Ingest API', ['Upload permit,', 'review + commit'], { s: 60 });
line([[500, 760], [2030, 760]], REQ);
label(1265, 746, 'REST: wallet, forecasts, affordability, resilience, roadmap, memory, imports', REQ);

// ---------------------------------------------------------------- hàng dưới: luồng nền, mỗi cột một luồng
const CW = 591, X = [0, 1, 2, 3, 4].map((i) => 50 + i * 627);
card(X[1], 880, 1800, 84, 'eventbridge', 'Amazon EventBridge · yofina-bus', ['transaction.recorded · salary.confirmed · obligation.changed · profile.updated · behavior.changed · roadmap.regeneration_requested'], { s: 60 });
line([[2222, 840], [2222, 880]], EVT);
label(2240, 868, 'Ledger events', EVT, 'start');

function lane(i, { title, stack, first, queue, worker, brain, ml }) {
  const x = X[i], top = first ? 880 : 1004;
  zone(x, top, CW, 1500 - top, C.async, '', stack);
  text(x + (i ? 22 : 70), top + 38, title, { size: 28, w: 700, fill: EVT });
  if (first) {
    card(x + (i ? 20 : 70), 932, CW - (i ? 40 : 90), 88, ...first, { s: 60 });
    line([[x + CW / 2, 1020], [x + CW / 2, 1058]], EVT);
  } else line([[x + CW / 2, 964], [x + CW / 2, 1004]], EVT);
  card(x + 20, 1058, CW - 40, 96, ...queue, { s: 60 });
  line([[x + CW / 2, 1154], [x + CW / 2, 1190]], EVT);
  card(x + 20, 1190, CW - 40, 106, 'lambda', ...worker, { s: 64 });
  const bx = x + 90, bw = CW - 110;
  if (ml) card(bx, 1342, bw, 138, 'ml-engine', ...brain, { c: C.ml });
  else ai(bx, 1342, bw, 138, ...brain);
  line([[bx + bw / 2, 1296], [bx + bw / 2, 1342]], ml ? C.ml[1] : AIC, { both: true });
  line([[x + 45, 1296], [x + 45, 1545]], DAT);
}
lane(0, {
  title: 'Statement import', stack: 'stack: Ingest',
  first: ['s3', 'Amazon S3', ['CSV or photo, deleted after reading']],
  queue: ['sqs', 'SQS + DLQ', ['Object created → ingest jobs']],
  worker: ['Ingest worker', ['Masks PII, removes duplicates', 'Rows wait for user confirmation']],
  brain: ['Amazon Bedrock', ['Read photo: Sonnet 4.6 / Kimi K3', 'Map CSV columns: Nova 2 Lite', 'Match jar: Cohere Embed v3']],
});
lane(1, {
  title: 'Auto-classify', stack: 'stack: Tools',
  queue: ['sqs', 'SQS + DLQ', ['Transactions without a jar']],
  worker: ['Classify worker', ['User rules → pgvector k-NN → LLM', 'Unsure: asks the user']],
  brain: ['Amazon Bedrock', ['Embed text: Cohere Embed v3', 'Pick jar: Nova 2 Lite / Haiku 4.5']],
});
lane(2, {
  title: 'Forecast refresh', stack: 'stack: Tools', ml: true,
  queue: ['sqs', 'SQS + DLQ', ['Wallet, salary, obligation, profile']],
  worker: ['Forecast event worker', ['Updates forecasts', 'Flags spending drift (CUSUM)']],
  brain: ['ML engine in Lambda', ['Hurdle model + Monte Carlo', 'Adaptive conformal bands', 'No LLM on this path']],
});
lane(3, {
  title: 'Adaptive roadmap', stack: 'stack: Tools',
  queue: ['sqs', 'SQS + DLQ', ['Behavior, profile or manual request']],
  worker: ['Roadmap worker', ['Same roadmap agent as chat', 'Calls Ledger + Forecast Lambdas']],
  brain: ['Amazon Bedrock', ['Draft steps + reasoning:', 'Sonnet 4.6 / Kimi K3', 'Code checks every number']],
});
lane(4, {
  title: 'Nightly run', stack: 'stack: Tools',
  first: ['scheduler', 'EventBridge Scheduler', ['02:00 Asia/Ho_Chi_Minh']],
  queue: ['step-functions', 'AWS Step Functions', ['One run per user, with retries']],
  worker: ['Forecast batch', ['ML engine: full forecast + PELT', 'Emits behavior.changed']],
  brain: ['Amazon Bedrock', ['Word behavior insights:', 'Nova 2 Lite / Haiku 4.5']],
});
line([[X[4] + 20, 1243], [2540, 1243], [2540, 922], [X[1] + 1800, 922]], EVT);
line([[110, 560], [85, 560], [85, 976], [120, 976]], EVT);
label(100, 868, 'Upload with presigned POST', EVT, 'start');

// ---------------------------------------------------------------- dữ liệu dùng chung
zone(50, 1545, 3100, 158, C.data, 'Shared data', 'stacks: Data, Foundation, Tools');
card(70, 1596, 1130, 92, 'aurora', 'Aurora PostgreSQL Serverless v2 + pgvector', ['Wallet, forecasts, roadmaps, label vectors · row-level security · isolated VPC, RDS Data API'], { s: 60 });
card(1220, 1596, 800, 92, 'dynamodb', 'Amazon DynamoDB', ['One-time confirm tokens, daily model-call caps, idempotency keys'], { s: 60 });
card(2040, 1596, 470, 92, 's3', 'Amazon S3', ['Agent code builds'], { s: 60 });
card(2530, 1596, 600, 92, 'secrets-manager', 'AWS Secrets Manager', ['Database roles, confirm-token HMAC key'], { s: 60 });
line([[3150, 760], [3176, 760], [3176, 1624], [3150, 1624]], DAT);

text(50, 1750, 'LLMs plan, read and explain; code and the ML engine compute forecasts, limits and plans. Transfers need a user confirmation. "A / B" = primary / fallback model. Green blocks call Amazon Bedrock.', { size: 24, fill: INK });

// ---------------------------------------------------------------- ghi SVG, kiểm chữ, chụp PNG
const svg = `<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="title desc">
<title id="title">Yofina Foresight — AWS architecture</title>
<desc id="desc">Web, agent and tool path on top; five event-driven pipelines with their Amazon Bedrock models below; shared data at the bottom.</desc>
<rect width="${W}" height="${H}" fill="#ffffff"/>
${out.join('\n')}
</svg>
`;
const svgPath = path.join(DIR, 'yofina-aws-architecture.svg'), pngPath = path.join(DIR, 'yofina-aws-architecture.png');
fs.writeFileSync(svgPath, svg);

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'yofina-diagram-'));
const checker = `<!doctype html><meta charset="utf-8">${svg.replace(/^<\?xml.*\n/, '')}<pre id="r"></pre><script>
const bad=[], T=[...document.querySelectorAll('svg>text')], L=[...document.querySelectorAll('polyline.wire')];
const bb=T.map(t=>t.getBBox());
T.forEach((t,i)=>{const b=bb[i];
  if(b.x+b.width>${W - 20}) bad.push('ngoài khổ: '+t.textContent);
  if(t.dataset.box){const [x,y,w,h]=t.dataset.box.split(',').map(Number); if(b.x+b.width>x+w-8||b.y<y||b.y+b.height>y+h) bad.push('tràn thẻ: '+t.textContent+' (dư '+Math.round(b.x+b.width-x-w+8)+')');}
  for(let j=0;j<i;j++){const c=bb[j]; if(b.x<c.x+c.width&&c.x<b.x+b.width&&b.y+4<c.y+c.height-4&&c.y+4<b.y+b.height-4) bad.push('chồng chữ: '+t.textContent+' | '+T[j].textContent);}
  for(const w of L){const p=w.getAttribute('points').split(' ').map(s=>s.split(',').map(Number));
    for(let k=1;k<p.length;k++){const [x1,x2]=[p[k-1][0],p[k][0]].sort((a,b)=>a-b),[y1,y2]=[p[k-1][1],p[k][1]].sort((a,b)=>a-b);
      if(x1<b.x+b.width&&x2>b.x&&y1<b.y+b.height-5&&y2>b.y+5) bad.push('đường cắt chữ: '+t.textContent);}}
});
document.getElementById('r').textContent='KQ['+bad.join('\\n')+']KQ';</script>`;
fs.writeFileSync(path.join(tmp, 'check.html'), checker);
const chrome = (...a) => execFileSync(CHROME, ['--headless=new', '--disable-gpu', `--user-data-dir=${path.join(tmp, 'profile')}`, ...a], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 1 << 26, timeout: 60000 });
const dom = chrome('--dump-dom', pathToFileURL(path.join(tmp, 'check.html')).href);
const found = dom.match(/<pre id="r">KQ\[([\s\S]*?)\]KQ/);
chrome(`--screenshot=${pngPath}`, `--window-size=${W},${H}`, '--hide-scrollbars', pathToFileURL(svgPath).href);
try { fs.rmSync(tmp, { recursive: true, force: true, maxRetries: 5, retryDelay: 300 }); } catch { /* Chrome còn giữ khóa tệp tạm */ }
console.log(`Đã ghi ${path.relative(REPO, svgPath)} (${(svg.length / 1024).toFixed(0)} KB) và PNG ${(fs.statSync(pngPath).size / 1024).toFixed(0)} KB.`);
if (!found || found[1]) {
  console.error(found ? found[1] : 'Không đọc được kết quả kiểm chữ.');
  process.exit(1);
}
