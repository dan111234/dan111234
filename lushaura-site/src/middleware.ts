// 줄이 바뀌면 어색한 낱말을 한 덩어리로 묶는다. 화면 글자(태그 사이 글)에만 적용되고 title, 주소, 검색용 데이터는 건드리지 않는다.
import { defineMiddleware } from 'astro:middleware';
const words = {
  ja: ['ひとつずつ', '一点ずつ', '少しずつ', '名刺入れ', 'ジュエリーボックス', 'コンパクトミラー', 'ボールペン', 'カードケース', '花と鶴', '蝶と唐草', '花と蝶'],
  en: ['long-life', 'mother-of-pearl'],
};
export const onRequest = defineMiddleware(async (ctx, next) => {
  const res = await next();
  if (!res.headers.get('content-type')?.includes('text/html')) return res;
  const html = await res.text();
  const re = new RegExp(words[ctx.url.pathname.startsWith('/ja') ? 'ja' : 'en'].join('|'), 'g');
  const at = html.indexOf('<body');
  const body = html.slice(at).replace(/(<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>)|>([^<]+)</g, (all, skip, text) => (skip ? all : `>${text.replace(re, '<span class="nb">$&</span>')}<`));
  return new Response(html.slice(0, at) + body, { status: res.status, headers: res.headers });
});
