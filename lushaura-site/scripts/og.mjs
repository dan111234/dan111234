// 공유용 이미지(1200×630)와 아이콘을 만든다. playwright 가 있는 컴퓨터에서 `node scripts/og.mjs` 로 실행한다.
import { createRequire } from 'node:module';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import path from 'node:path';
import sharp from 'sharp';
import { en } from '../src/i18n/en.ts';
import { ja } from '../src/i18n/ja.ts';
const { chromium } = createRequire(import.meta.url)('playwright');
const root = path.resolve(import.meta.dirname, '..'); const A = (p) => path.join(root, 'src/assets', p);
await mkdir(path.join(root, 'public/og'), { recursive: true });
const b64 = async (p, t) => `data:${t};base64,${(await readFile(A(p))).toString('base64')}`;
const font = async (n, f, w) => `@font-face{font-family:'${n}';src:url(${await b64(`fonts/${f}.woff2`, 'font/woff2')});font-weight:${w}}`;
const fonts = (await Promise.all([font('C', 'caslon-display', 400), font('S', 'jp-serif-600', 600), font('SL', 'jp-serif-latin-600', 600), font('W', 'wordmark', 600)])).join('');
const cards = [
  ['home', 'scenes/hero.webp', '100% 45%', 'photo'], ['compact-mirrors', 'products/mirror-ume.webp', '', 'cut'], ['ballpoint-pens', 'scenes/gift.webp', '60% 60%', 'photo'],
  ['jewelry-boxes', 'products/jbox-shokaku11.webp', '', 'cut'], ['business-card-holders', 'products/meishi-jucho.webp', '', 'cut'], ['card-cases', 'products/cc-ryu.webp', '', 'cut'],
];
const browser = await chromium.launch(); const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
for (const [id, src, pos, kind] of cards) { const img = await b64(src, 'image/webp');
  for (const [lang, t] of [['en', en], ['ja', ja]]) {
    const title = id === 'home' ? t.home.h1 : t.families[id].name; const jp = lang === 'ja';
    await page.setContent(`<html lang=${lang}><style>${fonts}*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;overflow:hidden;background:${kind === 'photo' ? '#c9a78a' : '#d8bc9e'};color:#1b1c1e;position:relative}
      img{position:absolute}.photo{right:0;top:0;width:1010px;height:630px;object-fit:cover;object-position:${pos};-webkit-mask-image:linear-gradient(90deg,transparent,#000 260px)}
      .cut{right:56px;top:50%;transform:translateY(-50%);width:600px;height:520px;object-fit:contain;object-position:right center;filter:drop-shadow(0 24px 24px rgb(27 28 30/.3))}
      div{position:absolute;left:64px;top:0;bottom:0;width:${id === 'home' ? 400 : 470}px;display:flex;flex-direction:column;justify-content:center;gap:34px}
      b{font:600 26px W;letter-spacing:.3em}h1{font:${jp ? '600' : '400'} ${jp ? (id === 'home' ? 50 : 46) : (id === 'home' ? 72 : 78)}px/${jp ? 1.4 : 1.04} ${jp ? 'SL,S' : 'C'};word-break:auto-phrase;line-break:strict}</style><img class=${kind} src="${img}"><div><b>LUSHAURA</b><h1>${title}</h1></div>`);
    await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(60);
    await page.screenshot({ path: path.join(root, `public/og/${id}-${lang}.jpg`), type: 'jpeg', quality: 86 });
  } }
// 아이콘: 검정 바탕에 L 한 글자
const icon = async (s) => { await page.setViewportSize({ width: s, height: s }); await page.setContent(`<style>${fonts}body{margin:0;width:${s}px;height:${s}px;background:#121315;color:#f4f5f2;display:grid;place-items:center;font:600 ${s * .72}px/1 W}span{transform:translateY(-3%)}</style><span>L</span>`); await page.evaluate(() => document.fonts.ready); return page.screenshot(); };
await writeFile(path.join(root, 'public/icon-512.png'), await icon(512)); await writeFile(path.join(root, 'public/apple-touch-icon.png'), await icon(180));
const p32 = await sharp(await icon(128)).resize(32).png().toBuffer();
const h = Buffer.alloc(22); h.writeUInt16LE(1, 2); h.writeUInt16LE(1, 4); h[6] = 32; h[7] = 32; h.writeUInt16LE(1, 10); h.writeUInt16LE(32, 12); h.writeUInt32LE(p32.length, 14); h.writeUInt32LE(22, 18);
await writeFile(path.join(root, 'public/favicon.ico'), Buffer.concat([h, p32]));
await browser.close();
