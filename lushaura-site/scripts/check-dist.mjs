// 공개 전에 dist 폴더를 검사한다. 하나라도 틀리면 실패로 끝난다.
import { readFile, readdir, stat } from 'node:fs/promises';
import path from 'node:path';
const root = path.resolve(import.meta.dirname, '../dist');
const SITE = 'https://lushaura-najeon.pages.dev';
const EXPECT = { // 의뢰서 4장의 표를 그대로 옮긴 기준값. products.ts 와 따로 관리한다.
  'LSA-MIRROR-UME': 'B0HPJD59NT', 'LSA-MIRROR-HANACHO': 'B0HPHZ93D6', 'LSA-MIRROR-SOCHU': 'B0HPJ6SXRK', 'LSA-MIRROR-SHIROCHO': 'B0HPJ9YXCT', 'LSA-MIRROR-BOTAN': 'B0HPJ3HDV7',
  'LSA-PEN-RYU': 'B0HPJD8WV3', 'LSA-PEN-TSURU': 'B0HPJ85HDT', 'LSA-PEN-HAKUBAI': 'B0HPJD59WQ', 'LSA-PEN-KOUBAI': 'B0HPHZ8BP3',
  'LSA-SSANGHAP-CHO': 'B0HPJYZKRZ', 'LSA-JBOX-TSURU10': 'B0HPJJ7FSD', 'LSA-JBOX-SHOKAKU11': 'B0HPK1DDG9', 'LSA-JBOX-BOTAN13': 'B0HPJTC6VN',
  'LSA-MEISHI-JUCHO': 'B0HPNPB28M', 'LSA-MEISHI-SHOKAKU': 'B0HPNTQ4J7', 'LSA-MEISHI-UNKAKU': 'B0HPNP1Y3R',
  'LSA-CC-RYU': 'B0HPNRTKCG', 'LSA-CC-SHOKAKU': 'B0HPNM4JYP', 'LSA-CC-KARAKUSA': 'B0HPNWSV91',
};
const BANNED = [/lacquer/i, /漆/, /made in korea/i, /韓国製/, /hand[- ]?inlaid/i, /not printed/i, /100% shell/i, /プリントではない/, /本物の貝だけ/, /IC ?カード/i, /交通系/, /定期入れ/, /transit card/i, /water ?proof/i, /scratch ?proof/i, /防水/, /our workshop/i, /\bwe make\b/i, /自社工房/, /handmade|handcrafted/i, /手作り|手づくり/, /[¥￥$€]\s?\d/, /\d+\s?円/, /discount|% off|割引/i, /★|☆|\bstars?\b|レビュー|\breviews?\b/i, /in stock|在庫/i, /best[- ]sell|world'?s (best|finest)|世界一|日本一|最高級/i, /\b\d+ ?(g|grams?|oz)\b/i];
const bad = []; const fail = (m) => bad.push(m);
const walk = async (d) => (await Promise.all((await readdir(d, { withFileTypes: true })).map((e) => (e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)])))).flat();
const files = await walk(root); const have = new Set(files.map((f) => '/' + path.relative(root, f)));
const pages = files.filter((f) => f.endsWith('.html'));
const html = new Map(await Promise.all(pages.map(async (f) => ['/' + path.relative(root, f), await readFile(f, 'utf8')])));
const decode = (s) => s.replace(/&amp;/g, '&').replace(/&#39;|&apos;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>');
const visible = (h) => { // 보이는 글자 + alt/aria-label/title/content + JSON-LD
  const attrs = [...h.matchAll(/\s(?:alt|aria-label|title|content|data-name|data-label)="([^"]*)"/g)].map((m) => m[1]);
  const ld = [...h.matchAll(/<script[^>]*ld\+json[^>]*>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
  return decode([h.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, ' ').replace(/<[^>]+>/g, ' '), ...attrs, ...ld].join('\n'));
};
const JP = /[\u3040-\u30ff\u4e00-\u9fff]/; const KO = /[\u1100-\u11ff\u3130-\u318f\uac00-\ud7af]/;
const titles = new Map(), descs = new Map();
const urlOf = (f) => f.replace(/index\.html$/, '');
const src = await readFile(path.resolve(root, '../src/data/products.ts'), 'utf8');

for (const [f, h] of html) {
  const text = visible(h); const isJa = f.startsWith('/ja/'); const is404 = f === '/404.html';
  if (KO.test(text)) fail(`${f}: 한글이 보임 → ${text.match(new RegExp(`.{0,15}${KO.source}.{0,15}`))[0]}`);
  for (const b of BANNED) if (b.test(text)) fail(`${f}: 금지 표현 ${b} → ${text.match(new RegExp(`.{0,20}(?:${b.source}).{0,20}`, b.flags))?.[0].trim()}`);
  if (/images\/.*amazon|amazon[^"]*\.(png|svg|gif)/i.test(h)) fail(`${f}: 아마존 이미지 사용`);
  if (!isJa && !is404) { // 언어 전환 링크와 일본어 안내 줄은 예외
    const rest = h.replace(/<div class="hint"[\s\S]*?<\/div>/g, '').replace(/<a[^>]*\slang="ja"[^>]*>[\s\S]*?<\/a>/g, '');
    if (JP.test(visible(rest))) fail(`${f}: 영어 페이지에 일본어 → ${visible(rest).match(/.{0,15}[\u3040-\u30ff\u4e00-\u9fff].{0,15}/)[0]}`);
  }
  if (!h.includes(`<html lang="${isJa ? 'ja' : 'en'}"`)) fail(`${f}: html lang`);
  if ((h.match(/<h1[\s>]/g) ?? []).length !== 1) fail(`${f}: h1 이 하나가 아님`);
  for (const m of h.matchAll(/<img\b[^>]*>/g)) if (!/\salt(=|\s|>)/.test(m[0])) fail(`${f}: alt 없는 이미지`);
  if (!is404) {
    const url = urlOf(f); const pair = isJa ? f.replace('/ja/', '/') : `/ja${f}`;
    if (!html.has(pair)) fail(`${f}: 언어 짝이 없음`);
    const en = isJa ? urlOf(pair) : url, ja = isJa ? url : urlOf(pair);
    if (!h.includes(`rel="canonical" href="${SITE}${url}"`)) fail(`${f}: canonical`);
    for (const [l, u] of [['en', en], ['ja', ja], ['x-default', en]]) if (!h.includes(`hreflang="${l}" href="${SITE}${u}"`)) fail(`${f}: hreflang ${l}`);
    const other = isJa ? en : ja; if (!new RegExp(`<a[^>]*class="lang[^"]*"[^>]*href="${other}"`).test(h)) fail(`${f}: 언어 전환이 짝 페이지로 가지 않음`);
    const title = h.match(/<title>(.*?)<\/title>/)[1], d = h.match(/name="description" content="(.*?)"/)[1];
    if (titles.has(title)) fail(`${f}: title 중복 (${titles.get(title)})`); titles.set(title, f);
    if (descs.has(d)) fail(`${f}: description 중복 (${descs.get(d)})`); descs.set(d, f);
  }
  // 내부 링크, 이미지, 앵커
  const refs = [...h.matchAll(/\s(?:href|src|data-video)="([^"]+)"/g)].map((m) => m[1]);
  for (const m of h.matchAll(/\s(?:srcset|imagesrcset)="([^"]+)"/g)) refs.push(...m[1].split(',').map((s) => s.trim().split(/\s+/)[0]));
  for (const m of h.matchAll(/property="og:image" content="([^"]+)"/g)) refs.push(m[1]);
  for (let r of refs) {
    if (r.startsWith(SITE)) r = r.slice(SITE.length) || '/';
    if (/^(https?:|mailto:|data:)/.test(r)) continue;
    const [p, hash] = r.split('#'); const target = p === '' ? f : p.endsWith('/') ? `${p}index.html` : p;
    if (!have.has(target)) { fail(`${f}: 깨진 주소 ${r}`); continue; }
    if (hash && html.has(target) && !new RegExp(`\\sid="${hash}"`).test(html.get(target))) fail(`${f}: 없는 위치 ${r}`);
  }
  for (const m of h.matchAll(/<a\b[^>]*href="https?:[^>]*>/g)) if (!m[0].includes(SITE) && !(/target="_blank"/.test(m[0]) && /rel="noopener"/.test(m[0]))) fail(`${f}: 외부 링크 속성 ${m[0]}`);
  const ext = new Set([...h.matchAll(/(?:src|srcset)="(https?:\/\/[^"]+)"/g)].map((m) => m[1]).filter((u) => !u.startsWith(SITE))); if (ext.size) fail(`${f}: 외부 자원 ${[...ext]}`);
}
// 제품과 ASIN
const inData = Object.fromEntries([...src.matchAll(/sku: '([^']+)'[\s\S]*?jp: jp\('([^']+)'\)/g)].map((m) => [m[1], m[2]]));
const skus = Object.keys(EXPECT);
if (Object.keys(inData).length !== 19) fail(`products.ts 제품 수 ${Object.keys(inData).length}`);
for (const s of skus) if (inData[s] !== EXPECT[s]) fail(`${s}: ASIN ${inData[s]} ≠ ${EXPECT[s]}`);
for (const [label, pre] of [['영어', (f) => !f.startsWith('/ja/')], ['일본어', (f) => f.startsWith('/ja/')]]) {
  const links = [...html].filter(([f]) => pre(f)).flatMap(([, h]) => [...h.matchAll(/https:\/\/www\.amazon\.co\.jp\/dp\/([A-Z0-9]+)"/g)].map((m) => m[1]));
  if (links.length !== 19 || new Set(links).size !== 19 || !Object.values(EXPECT).every((a) => links.includes(a))) fail(`${label}: amazon.co.jp 링크 ${links.length}개 / 고유 ${new Set(links).size}개`);
}
const usLive = new Set([...src.matchAll(/us: \{ asin: '([A-Z0-9]{10})', status: 'live' \}/g)].map((m) => m[1]));
for (const [f, h] of html) for (const m of h.matchAll(/amazon\.com\/dp\/([A-Z0-9]*)/g)) if (!usLive.has(m[1])) fail(`${f}: 등록되지 않은 amazon.com 링크 ${m[1]}`);
// 용량
const js = files.filter((f) => f.endsWith('.js')); const { gzipSync } = await import('node:zlib');
const inline = Math.max(...[...html.values()].map((h) => [...h.matchAll(/<script(?![^>]*ld\+json)[^>]*>([\s\S]*?)<\/script>/g)].reduce((n, m) => n + gzipSync(m[1]).length, 0)));
const jsKB = ((await Promise.all(js.map(async (f) => gzipSync(await readFile(f)).length))).reduce((a, b) => a + b, 0) + inline) / 1024;
if (jsKB > 30) fail(`JS ${jsKB.toFixed(1)}KB > 30KB`);
const sizes = await Promise.all(files.map(async (f) => (await stat(f)).size)); if (files.length > 20000 || Math.max(...sizes) > 25 * 2 ** 20) fail('Cloudflare 무료 한도 초과');
for (const f of files.filter((f) => f.endsWith('.mp4'))) if ((await stat(f)).size > 4e6) fail(`${f}: 4MB 초과`);
console.log(`페이지 ${html.size} | 파일 ${files.length} | 전체 ${(sizes.reduce((a, b) => a + b, 0) / 2 ** 20).toFixed(1)}MB | JS ${jsKB.toFixed(1)}KB(gzip) | 제품 ${Object.keys(inData).length} | ASIN 고유 ${new Set(Object.values(inData)).size} | 미국 링크 ${usLive.size}`);
if (bad.length) { console.error(`\n실패 ${bad.length}건`); [...new Set(bad)].slice(0, 40).forEach((b) => console.error(' -', b)); process.exit(1); }
console.log('모든 검사를 통과했습니다.');
