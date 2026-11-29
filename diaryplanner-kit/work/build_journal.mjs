// Builds static article pages for diaryplanners.com/journal/<slug>/ from the planner's post-content*.json,
// plus functions/journal/_middleware.js that keeps each page hidden (404) until its post date (Bangkok time).
import fs from 'fs'; import path from 'path'; import { execFileSync } from 'child_process';
const S = path.dirname(new URL(import.meta.url).pathname);
const REPO = '/home/user/diary-planner';
const MONTH = process.argv[2] || '2027-01';
const TH_M = ['มกราคม','กุมภาพันธ์','มีนาคม','เมษายน','พฤษภาคม','มิถุนายน','กรกฎาคม','สิงหาคม','กันยายน','ตุลาคม','พฤศจิกายน','ธันวาคม'];

// reuse the planner's own markdown renderer so the article looks exactly like the review tab
const tpl = fs.readFileSync(path.join(S, 'cal-template.html'), 'utf8');
const grab = (name) => { const a = tpl.indexOf(`function ${name}(`); let i = tpl.indexOf('{', a), d = 0; for (; i < tpl.length; i++) { if (tpl[i] === '{') d++; else if (tpl[i] === '}' && --d === 0) break; } return tpl.slice(a, i + 1); };
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const renderMarkdown = new Function('esc', grab('mdInline') + '\n' + grab('renderMarkdown') + '\nreturn renderMarkdown;')(esc);

const C = {};
for (const f of fs.readdirSync(S).filter((f) => /^post-content(-.*)?\.json$/.test(f)).sort()) Object.assign(C, JSON.parse(fs.readFileSync(path.join(S, f), 'utf8')));

const outRoot = path.join(REPO, 'public/journal'); fs.mkdirSync(outRoot, { recursive: true });
const pub = {}; const made = [];
const OPEN_EARLY = { '30-day-new-year-habit-challenge': '2026-11-29T14:00:00+07:00' }; // live test post 29 Nov 2026
for (const [day, c] of Object.entries(C)) {
  if (!c.blog_md || c.blog_md.length < 200 || !/^[a-z0-9-]+$/.test(c.slug || '')) continue;
  const d = +day, [y, m] = MONTH.split('-').map(Number);
  const iso = `${MONTH}-${String(d).padStart(2, '0')}`;
  pub[c.slug] = OPEN_EARLY[c.slug] || `${iso}T00:00:00+07:00`;
  const dir = path.join(outRoot, c.slug); fs.mkdirSync(dir, { recursive: true });
  const img = path.join(REPO, `public/plan/post-images/final/day${String(d).padStart(2, '0')}-1.png`);
  let cover = '';
  if (fs.existsSync(img)) { execFileSync('python3', ['-I', '-c', `from PIL import Image;im=Image.open(${JSON.stringify(img)}).convert('RGB');im.thumbnail((1080,1350));im.save(${JSON.stringify(path.join(dir, 'cover.webp'))},'WEBP',quality=82)`]); cover = 'cover.webp'; }
  let md = c.blog_md.replace(/\r/g, ''); const h1 = (md.match(/^#\s+(.+)$/m) || [])[1] || c.seo_title || '';
  md = md.replace(/^#\s+.+\n?/m, ''); // title rendered separately
  const url = `https://diaryplanners.com/journal/${c.slug}/`;
  const shop = `https://diaryplanners.com/?ref=journal-${c.slug}`;
  const html = `<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(c.seo_title || h1)}</title><meta name="description" content="${esc(c.meta_description || '')}">
<link rel="canonical" href="${url}"><meta property="og:type" content="article"><meta property="og:title" content="${esc(c.seo_title || h1)}"><meta property="og:description" content="${esc(c.meta_description || '')}"><meta property="og:url" content="${url}">${cover ? `<meta property="og:image" content="${url}cover.webp">` : ''}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@400;500;600;700&display=swap">
<style>
:root{--ink:#2B2118;--sub:#6E5E50;--line:#EADFCF;--bg:#FFFCF7;--acc:#C9772F;--soft:#F6EFE4}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.85 "IBM Plex Sans Thai",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
header{position:sticky;top:0;z-index:5;background:rgba(255,252,247,.94);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
header div{max-width:720px;margin:0 auto;padding:0 18px;height:54px;display:flex;align-items:center;justify-content:space-between}
header a{color:var(--ink);text-decoration:none;font-weight:700}header a.shop{font-weight:500;font-size:15px;border:1px solid var(--line);border-radius:999px;padding:6px 14px;background:#fff}
main{max-width:720px;margin:0 auto;padding:24px 18px 64px}
.date{font-size:14px;color:var(--sub)}h1{font-size:clamp(26px,5.4vw,36px);line-height:1.35;margin:6px 0 18px;text-wrap:balance}
.cover{display:block;width:100%;max-width:340px;margin:0 auto 26px;border-radius:16px;border:1px solid var(--line)}
article h2{font-size:23px;line-height:1.45;margin:34px 0 10px}article h3{font-size:19px;margin:26px 0 8px}
article p{margin:0 0 16px}article a{color:#9A4F12}article ul,article ol{padding-left:24px;margin:0 0 16px}article li{margin:4px 0}
article blockquote{margin:18px 0;padding:12px 18px;background:var(--soft);border-left:4px solid var(--acc);border-radius:0 12px 12px 0}article blockquote p:last-child{margin:0}
.tbl{overflow-x:auto;margin:0 0 18px}table{border-collapse:collapse;width:100%;font-size:15px}th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}th{background:var(--soft)}
hr{border:0;border-top:1px solid var(--line);margin:28px 0}code{background:var(--soft);padding:1px 5px;border-radius:4px}
.cta{margin-top:40px;padding:22px;border-radius:18px;background:#fff;border:1px solid var(--line);text-align:center}
.cta b{display:block;font-size:19px;margin-bottom:4px}.cta p{margin:0 0 14px;color:var(--sub);font-size:15px}
.cta a{display:inline-flex;align-items:center;min-height:48px;padding:0 26px;border-radius:999px;background:var(--ink);color:#fff;text-decoration:none;font-weight:600}
</style></head><body>
<header><div><a href="https://diaryplanners.com/">Diary Planner</a><a class="shop" href="${shop}">ไปที่ร้าน</a></div></header>
<main><div class="date">${d} ${TH_M[m - 1]} ${y}</div><h1>${esc(h1)}</h1>
${cover ? `<img class="cover" src="cover.webp" alt="${esc(h1)}" width="1080" height="1350">` : ''}
<article>${renderMarkdown(md)}</article>
<div class="cta"><b>อยากเริ่มเขียนแบบมีโครง</b><p>ดูแพลนเนอร์และเทมเพลตที่ช่วยให้เราทำตามเป้าหมายได้ทุกวัน</p><a href="${shop}">ดูสินค้าในร้าน</a></div>
</main></body></html>`;
  fs.writeFileSync(path.join(dir, 'index.html'), html); made.push(`${d} ${c.slug}`);
}

const mw = `// Generated by build_journal.mjs. Each article stays hidden (404) until 00:00 Bangkok time on its post date.
const PUBLISH = ${JSON.stringify(pub, null, 1)};
export async function onRequest({ request, next }) {
  const slug = new URL(request.url).pathname.split('/')[2] || '';
  const at = PUBLISH[slug];
  if (!at) return slug ? new Response('Not found', { status: 404 }) : next();
  if (Date.now() < Date.parse(at)) return new Response('Not found', { status: 404, headers: { 'Cache-Control': 'no-store' } });
  const res = await next();
  const h = new Headers(res.headers); h.set('Cache-Control', 'public, max-age=300');
  return new Response(res.body, { status: res.status, headers: h });
}
`;
fs.mkdirSync(path.join(REPO, 'functions/journal'), { recursive: true });
fs.writeFileSync(path.join(REPO, 'functions/journal/_middleware.js'), mw);
console.log(made.length, 'pages'); console.log(made.join('\n'));
