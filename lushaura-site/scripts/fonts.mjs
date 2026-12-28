// 화면에 실제로 쓰는 글자만 골라 글꼴 파일을 만든다. 문구를 고치면 빌드할 때 자동으로 다시 만들어진다.
import { readFile, writeFile, mkdir, copyFile, readdir } from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';
import subsetFont from 'subset-font';

const require = createRequire(import.meta.url);
const root = path.resolve(import.meta.dirname, '..');
const out = path.join(root, 'src/assets/fonts');
await mkdir(out, { recursive: true });
const pkg = (name) => path.join(path.dirname(require.resolve(`${name}/package.json`)), 'files');

async function walk(dir) {
  const items = await readdir(dir, { withFileTypes: true });
  return (await Promise.all(items.map((d) => {
    const p = path.join(dir, d.name);
    if (d.isDirectory()) return d.name === 'assets' ? [] : walk(p);
    return /\.(ts|astro)$/.test(d.name) ? [p] : [];
  }))).flat();
}
const text = (await Promise.all((await walk(path.join(root, 'src'))).map((f) => readFile(f, 'utf8')))).join('');
const ascii = Array.from({ length: 95 }, (_, i) => String.fromCharCode(32 + i)).join('');
// 한글은 주석에만 있으므로 뺀다
const used = [...new Set(text + ascii + '×・、。「」（）')].filter((c) => c >= ' ' && c > '~' && !/[\u1100-\u11ff\u3130-\u318f\uac00-\ud7af]/.test(c)).join('');

const serif = await readFile(path.join(pkg('@fontsource/noto-serif-jp'), 'noto-serif-jp-japanese-600-normal.woff2'));
const s400 = await readFile(path.join(pkg('@fontsource/noto-sans-jp'), 'noto-sans-jp-japanese-400-normal.woff2'));
const s700 = await readFile(path.join(pkg('@fontsource/noto-sans-jp'), 'noto-sans-jp-japanese-700-normal.woff2'));
const latin = ascii + '×–—’“”·';
const L = async (pkgName, f) => readFile(path.join(pkg(pkgName), f));
const latinSerif = await readFile(path.join(pkg('@fontsource/noto-serif-jp'), 'noto-serif-jp-latin-600-normal.woff2'));

const make = async (name, buf, chars) => {
  const b = await subsetFont(buf, chars, { targetFormat: 'woff2' });
  await writeFile(path.join(out, name), b);
  return `${name} ${(b.length / 1024).toFixed(1)}KB`;
};
const done = await Promise.all([
  make('jp-serif-600.woff2', serif, used),
  make('jp-sans-400.woff2', s400, used),
  make('jp-sans-700.woff2', s700, used),
  make('jp-serif-latin-600.woff2', latinSerif, latin),
  make('jp-sans-latin-400.woff2', await L('@fontsource/noto-sans-jp', 'noto-sans-jp-latin-400-normal.woff2'), latin),
  make('jp-sans-latin-700.woff2', await L('@fontsource/noto-sans-jp', 'noto-sans-jp-latin-700-normal.woff2'), latin),
  make('wordmark.woff2', latinSerif, 'LUSHAURA'),
  copyFile(path.join(pkg('@fontsource/libre-caslon-display'), 'libre-caslon-display-latin-400-normal.woff2'), path.join(out, 'caslon-display.woff2')),
  copyFile(path.join(pkg('@fontsource-variable/hanken-grotesk'), 'hanken-grotesk-latin-wght-normal.woff2'), path.join(out, 'hanken.woff2')),
]);
console.log(`fonts: ${used.length} glyphs |`, done.filter(Boolean).join(' | '));
